"""
Shared LLM client and utilities for the TPM Toolkit.

Multi-backend support: local Qwen, Claude (via OpenAI-compatible API), OpenAI.
All notebooks import from here for consistent LLM access.
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")

# ---------------------------------------------------------------------------
# Backend configuration
# ---------------------------------------------------------------------------

BACKENDS = {
    "local": {
        "base_url": "http://192.168.50.196:8080/v1",
        "api_key": "not-needed",
        "model": "qwen3.5-27b",
    },
    "claude": {
        "base_url": "https://api.anthropic.com/v1/",
        "api_key": os.getenv("ANTHROPIC_API_KEY", ""),
        "model": "claude-sonnet-4-6-20250514",
    },
    "openai": {
        "base_url": None,  # uses default
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "model": "gpt-4o",
    },
}

DEFAULT_BACKEND = os.getenv("DEFAULT_BACKEND", "local")

# Data directory for persistence
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Client management
# ---------------------------------------------------------------------------

_clients: dict[str, OpenAI] = {}


def get_client(backend: str | None = None) -> OpenAI:
    """Return an OpenAI client configured for the specified backend."""
    backend = backend or DEFAULT_BACKEND
    if backend not in BACKENDS:
        raise ValueError(f"Unknown backend '{backend}'. Choose from: {list(BACKENDS.keys())}")

    if backend not in _clients:
        cfg = BACKENDS[backend]
        kwargs = {"api_key": cfg["api_key"]}
        if cfg["base_url"]:
            kwargs["base_url"] = cfg["base_url"]
        _clients[backend] = OpenAI(**kwargs)

    return _clients[backend]


def get_model(backend: str | None = None) -> str:
    """Return the default model name for a backend."""
    backend = backend or DEFAULT_BACKEND
    return BACKENDS[backend]["model"]


# ---------------------------------------------------------------------------
# Core LLM helpers
# ---------------------------------------------------------------------------


def ask(
    prompt: str,
    system: str | None = None,
    backend: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    """Send a prompt to an LLM and return the response text."""
    client = get_client(backend)
    model = get_model(backend)

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


def heal_json(raw: str) -> str:
    """Fix common JSON malformations from LLM output.

    Handles: think blocks, markdown fences, trailing commas,
    JS-style comments, control characters, and truncated output.
    """
    text = raw.strip()

    # 1. Strip <think>...</think> blocks (Qwen reasoning/thinking mode)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    # 2. Strip markdown code fences: ```json ... ``` or ``` ... ```
    text = re.sub(r"^```(?:json|JSON)?\s*\n?", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n?```\s*$", "", text, flags=re.MULTILINE)
    text = text.strip()

    # 3. Strip any leading prose before the first { or [
    first_brace = text.find("{")
    first_bracket = text.find("[")
    candidates = [i for i in (first_brace, first_bracket) if i != -1]
    if candidates:
        start = min(candidates)
        if start > 0:
            text = text[start:]

    # 4. Remove single-line JS comments (// ...) that aren't inside strings
    #    Conservative: only remove lines that are ONLY a comment
    text = re.sub(r"(?m)^\s*//.*$", "", text)

    # 5. Remove multi-line JS comments
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)

    # 6. Remove trailing commas before } or ]
    text = re.sub(r",\s*([}\]])", r"\1", text)

    # 7. Fix control characters inside strings (unescaped newlines, tabs)
    #    Replace literal tab/CR that aren't already escaped
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # 8. Try to close truncated JSON
    #    Count unmatched brackets/braces (outside of strings)
    try:
        json.loads(text)
        return text
    except json.JSONDecodeError:
        pass

    # Walk through tracking open/close outside of strings
    in_string = False
    escape_next = False
    stack = []  # track open delimiters
    last_good = 0

    for i, ch in enumerate(text):
        if escape_next:
            escape_next = False
            continue
        if ch == "\\":
            if in_string:
                escape_next = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch in "{[":
            stack.append(ch)
            last_good = i
        elif ch in "}]":
            if stack:
                stack.pop()
            last_good = i

    # If there are unclosed delimiters, try closing them
    if stack:
        # First, if we're mid-string, close the string
        # Detect by counting unescaped quotes
        quote_count = 0
        esc = False
        for ch in text:
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == '"':
                quote_count += 1
        if quote_count % 2 == 1:
            text += '"'

        # Remove any trailing comma after closing the string
        text = re.sub(r",\s*$", "", text)

        # Close remaining delimiters in reverse order
        closers = {"[": "]", "{": "}"}
        for opener in reversed(stack):
            text += closers[opener]

    return text


def _extract_json_block(text: str) -> dict | list | None:
    """Extract the first complete JSON object/array from text using depth tracking."""
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        if start == -1:
            continue
        depth = 0
        in_string = False
        escape_next = False
        for i, ch in enumerate(text[start:], start):
            if escape_next:
                escape_next = False
                continue
            if ch == "\\":
                if in_string:
                    escape_next = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == start_char:
                depth += 1
            elif ch == end_char:
                depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[start : i + 1])
                except json.JSONDecodeError:
                    break
    return None


def ask_structured(
    prompt: str,
    system: str | None = None,
    backend: str | None = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
    retries: int = 1,
) -> dict | list:
    """Send a prompt and parse the response as JSON.

    Uses a system instruction to request JSON output, then applies
    multi-stage healing to handle malformed LLM responses:
      1. Direct parse of raw response
      2. Heal common issues (fences, think blocks, trailing commas, truncation)
      3. Extract first JSON block from healed text
      4. Retry with the LLM (up to `retries` times) with repair instructions

    Args:
        retries: Number of LLM retry attempts if all parsing/healing fails.
                 Each retry sends the broken output back to the LLM for repair.
    """
    json_instruction = "You must respond with valid JSON only. No markdown code fences, no explanation, no text before or after the JSON. Just the raw JSON object."
    if system:
        full_system = f"{system}\n\n{json_instruction}"
    else:
        full_system = json_instruction

    last_raw = ""

    for attempt in range(1 + retries):
        if attempt == 0:
            # First attempt: normal call
            raw = ask(prompt, system=full_system, backend=backend, temperature=temperature, max_tokens=max_tokens)
        else:
            # Retry: send the broken output back for repair
            repair_prompt = (
                f"Your previous response was not valid JSON and could not be parsed.\n\n"
                f"The broken response started with:\n"
                f"```\n{last_raw[:1000]}\n```\n\n"
                f"Please respond to the original request again with ONLY valid JSON. "
                f"No markdown fences, no explanation, no thinking — just the JSON object.\n\n"
                f"Original request:\n{prompt}"
            )
            raw = ask(repair_prompt, system=full_system, backend=backend, temperature=max(0.1, temperature - 0.1), max_tokens=max_tokens)

        last_raw = raw

        # Stage 1: Try direct parse
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass

        # Stage 2: Heal and try again
        healed = heal_json(raw)
        try:
            return json.loads(healed)
        except json.JSONDecodeError:
            pass

        # Stage 3: Extract first JSON block from healed text
        result = _extract_json_block(healed)
        if result is not None:
            return result

        # Stage 4: Extract from raw text (in case healing made it worse)
        result = _extract_json_block(raw)
        if result is not None:
            return result

    raise ValueError(
        f"Could not parse JSON after {1 + retries} attempts.\n"
        f"Last raw response (first 500 chars):\n{last_raw[:500]}"
    )


def compare(
    prompt: str,
    system: str | None = None,
    backends: list[str] | None = None,
) -> dict[str, str]:
    """Run the same prompt against multiple backends and return results keyed by backend name."""
    backends = backends or ["local", "claude"]
    results = {}
    for b in backends:
        try:
            results[b] = ask(prompt, system=system, backend=b)
        except Exception as e:
            results[b] = f"[ERROR: {e}]"
    return results


# ---------------------------------------------------------------------------
# Token estimation
# ---------------------------------------------------------------------------


def estimate_tokens(text: str, model: str = "gpt-4o") -> int:
    """Estimate token count for a string. Uses tiktoken (accurate for OpenAI models, approximate for others)."""
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))


# ---------------------------------------------------------------------------
# Persistence helpers
# ---------------------------------------------------------------------------


def save_result(name: str, data: dict | list) -> Path:
    """Save data as JSON to the data/ directory. Returns the file path."""
    path = DATA_DIR / f"{name}.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)
    return path


def load_result(name: str) -> dict | list:
    """Load a previously saved JSON result."""
    path = DATA_DIR / f"{name}.json"
    with open(path) as f:
        return json.load(f)


def list_results() -> list[str]:
    """List all saved result names."""
    return sorted(p.stem for p in DATA_DIR.glob("*.json"))


# ---------------------------------------------------------------------------
# Display helpers (for notebooks)
# ---------------------------------------------------------------------------


def print_markdown(text: str):
    """Display markdown in a Jupyter notebook, or print as plain text."""
    try:
        from IPython.display import Markdown, display
        display(Markdown(text))
    except ImportError:
        print(text)


def print_comparison(results: dict[str, str]):
    """Display side-by-side comparison of model outputs."""
    for backend, response in results.items():
        print(f"\n{'='*60}")
        print(f"  {backend.upper()} ({get_model(backend)})")
        print(f"{'='*60}")
        print(response)


def timestamp() -> str:
    """Return current timestamp string for filenames."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")
