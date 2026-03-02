# Technical PM Toolkit

A collection of Jupyter notebook workbenches for Technical Product Managers. Each notebook is a self-contained, LLM-powered tool for a specific PM workflow — from writing PRDs and prioritizing features to tracking metrics and rehearsing stakeholder pitches.

Built for PMs working on GenAI compliance automation in customer service, but the workflows generalize to any product domain. All notebooks share a common LLM backend (`scripts/common.py`) that supports local (Qwen), Claude, and OpenAI models.

## Setup

```bash
# Clone and install
git clone https://github.com/jamesmoon2/productmanagement.git
cd productmanagement
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure your LLM backend
cp .env.example .env
# Edit .env to set DEFAULT_BACKEND (local, claude, or openai) and API keys
```

### Backend Configuration

The toolkit supports three LLM backends, configured in `.env`:

| Backend | Model | When to use |
|---------|-------|-------------|
| `local` | Qwen 3.5-27B via llama.cpp | Free, private, no API keys needed |
| `claude` | Claude Sonnet 4.6 | Best quality for structured analysis |
| `openai` | GPT-4o | Alternative cloud option |

Set `DEFAULT_BACKEND=local` (or `claude`/`openai`) in `.env`. Individual notebooks can override this per-call.

## Notebooks

### Discovery & Research

#### [User Research Analyzer](notebooks/user_research.ipynb)
Convert qualitative research into actionable insights. Paste interview transcripts or survey responses and get extracted themes ranked by frequency and severity, synthesized personas, and strategic product recommendations.

**Input:** Interview transcripts, survey responses, NPS verbatims
**Output:** Ranked themes with supporting quotes, user personas, pain point impact scores, product recommendations

#### [Customer Empathy Engine](notebooks/empathy_engine.ipynb)
Synthesize realistic AI customer personas from real feedback and hold multi-turn conversations with them. Test proposed solutions against these personas before building anything.

**Input:** Support tickets, NPS comments, complaints, survey responses
**Output:** 3 distinct customer personas, conversation transcripts, solution reactions, top priorities from the customer perspective

#### [Customer Feedback Digest](notebooks/customer_feedback_digest.ipynb)
Process a continuous stream of customer feedback (support tickets, NPS comments, app reviews, Slack messages) into categorized, trend-tracked digests. Unlike user_research.ipynb which handles deep one-time synthesis, this notebook is designed for repeated batch processing on a weekly cadence. Auto-categorizes by theme and sentiment, tracks theme trends across digests, surfaces novel and growing signals, and generates Slack-ready summaries.

**Input:** Batch of feedback items with source, text, optional date/customer_id; digest period label
**Output:** Categorized DataFrame, theme deep-dive cards, trend charts across digests, early warning signals, Slack-ready digest summary

#### [Competitive & Landscape Analysis](notebooks/landscape_analysis.ipynb)
Systematically evaluate the competitive landscape with structured scoring. Compare solutions across custom dimensions, generate SWOT analysis for the in-house build option, and produce a strategic build-vs-buy recommendation.

**Input:** Market scope, competitor names with notes, evaluation dimensions
**Output:** Color-coded feature comparison matrix, SWOT analysis, strategic recommendation with risks and timeline

---

### Planning & Prioritization

#### [Prioritization Frameworks](notebooks/prioritization.ipynb)
Apply industry-standard frameworks to make objective, defensible feature decisions. Includes RICE scoring, Effort vs. Impact 2x2 matrix, and MoSCoW categorization — all with LLM-assisted scoring and manual override capability.

**Input:** Feature/initiative descriptions, team context
**Output:** RICE-scored rankings, 2x2 scatter plot, MoSCoW categories with rationales

#### [PRD Generator](notebooks/prd_generator.ipynb)
Draft, review, and iterate on Product Requirements Documents. The LLM writes a comprehensive first draft, then performs an automated peer review identifying gaps, vague metrics, and missing edge cases, then revises the draft to address findings.

**Input:** Feature brief (description, target users, context)
**Output:** Full PRD (problem statement, goals, user stories, requirements, risks, timeline), peer review findings, revised final version

#### [Roadmap Visualizer](notebooks/roadmap.ipynb)
Create multiple presentation-ready roadmap views from a single definition. Generates Gantt charts with milestones and dependencies, Now/Next/Later boards, quarterly swim-lane views by team, and dependency graphs with risk analysis.

**Input:** Initiative names, dates, team assignments, dependencies, milestones
**Output:** Gantt chart, Now/Next/Later board, quarterly swim lanes, dependency graph, LLM risk analysis

---

### Decision-Making & Communication

#### [Decision Journal](notebooks/decision_journal.ipynb)
Log product decisions with full context, then stress-test them against a devil's advocate that argues against your decision with the strongest possible counterarguments. Track confidence before and after, and analyze patterns across decisions over time.

**Input:** Decision title, context, reasoning, alternatives considered, confidence level
**Output:** Devil's advocate challenge, updated confidence, searchable decision history, decision quality retrospective

#### [Stakeholder Simulator](notebooks/stakeholder_simulator.ipynb)
Rehearse pitches before high-stakes meetings. Choose from pre-built stakeholder personas (VP Engineering, Legal, Finance, CS Ops) and have multi-turn conversations where they push back with authentic objections. Get a coaching debrief scoring your effectiveness.

**Input:** Proposal description, meeting context, your responses to stakeholder questions
**Output:** Realistic stakeholder dialogue, coaching debrief with scores, group meeting simulation

#### [Meeting Notes Processor](notebooks/meeting_processor.ipynb)
Extract structured information from messy meeting notes. Automatically identifies decisions made, action items with owners and due dates, open questions, risks, and key updates. Generates a polished follow-up message ready for Slack or email.

**Input:** Raw meeting notes, meeting title, date, attendees
**Output:** Extracted decisions, action items table, open questions, follow-up email/Slack message, historical action item tracking

---

### Metrics & Analysis

#### [Metrics Tracker & KPI Dashboard](notebooks/metrics_tracker.ipynb)
Define KPIs with targets, snapshot values weekly, and build trend visualizations automatically over time. LLM analysis identifies what's improving, what's at risk, generates hypotheses for off-track metrics, and suggests leading indicators. Produces exec-ready summaries for weekly updates.

**Input:** KPI names, current values, targets, units, direction (higher/lower is better)
**Output:** RAG-status progress bars, trend charts by category, LLM analysis with hypotheses, executive summary under 300 words

#### [Compliance Document Analyzer](notebooks/compliance_analyzer.ipynb)
Break down compliance policy documents into structured, automatable requirements. Extracts every individual requirement with metadata, generates QA checklists, classifies automation opportunities (fully automatable vs. AI-assisted vs. manual), and performs gap analysis between policy versions.

**Input:** Compliance policy document text, optional updated version for gap analysis
**Output:** Extracted requirements with IDs and types, compliance checklist, automation priority matrix, gap analysis

#### [Codebase-to-PRD Reverse Engineer](notebooks/code_to_prd.ipynb)
Understand what was actually built by reverse-engineering code diffs or PRs into product documentation. Compare against the original spec to identify gaps, and generate questions for engineering organized by category.

**Input:** Git diff, PR description, or code snippet; optional original PRD
**Output:** Feature summary, user stories, spec-vs-implementation gap analysis, categorized questions for engineering

---

### LLM Development

#### [LLM Evaluation Workbench](notebooks/llm_eval.ipynb)
Systematically evaluate LLM quality before production deployment. Define test suites with expected behaviors, run evaluations across models, analyze accuracy by category and difficulty, and track improvements over time across prompt iterations.

**Input:** System prompt, test cases with expected outputs, category and difficulty labels
**Output:** Accuracy scores, per-category breakdowns, confusion matrix, error analysis, historical comparison across evaluation runs

#### [Prompt Engineering Workbench](notebooks/prompt_workbench.ipynb)
Develop, A/B test, and optimize prompts through systematic experimentation. Compare prompt variants on identical inputs, analyze token costs, and build curated few-shot example libraries for production use.

**Input:** 2-3 prompt variants, representative test inputs, few-shot examples
**Output:** Side-by-side response comparison, token usage analysis, few-shot library, saved prompt versions

#### [Local LLM Chat](local_llm.ipynb)
Quick connectivity test for the local Qwen LLM server. Use this to verify your local setup is working before running other notebooks.

**Input:** Test prompts
**Output:** Model responses confirming connectivity

## Project Structure

```
.
├── README.md
├── requirements.txt
├── .env                    # LLM backend config (not committed)
├── local_llm.ipynb         # Local LLM connectivity test
├── scripts/
│   ├── __init__.py
│   └── common.py           # Shared LLM client and utilities
├── notebooks/              # PM workbenches (see above)
├── data/                   # Saved results as JSON (not committed)
└── templates/              # (reserved for future use)
```

### Shared Utilities (`scripts/common.py`)

All notebooks import from `common.py` for consistent LLM access and persistence:

| Function | Purpose |
|----------|---------|
| `ask(prompt, system, backend, temperature)` | Send a prompt, get text back |
| `ask_structured(prompt, system, ...)` | Send a prompt, get parsed JSON back (with auto-healing) |
| `compare(prompt, backends)` | Run same prompt across multiple backends |
| `save_result(name, data)` | Save JSON to `data/` directory |
| `load_result(name)` | Load a previously saved result |
| `list_results()` | List all saved result names |
| `print_markdown(text)` | Render markdown in Jupyter |
| `timestamp()` | Generate timestamp for filenames |

### Data Persistence

Results are saved as timestamped JSON files in `data/` (gitignored). Each notebook uses a consistent prefix:
- `metrics_snapshot_*` / `metrics_analysis_*` — Metrics tracker
- `prioritization_*` — Prioritization scores
- `decision_*` — Decision journal entries
- `eval_*` — LLM evaluation runs
- `prd_*` — PRD drafts and reviews
- `feedback_digest_*` — Customer feedback digests

Use `list_results()` and `load_result()` to access saved data from any notebook.
