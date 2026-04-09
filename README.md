# PaperMind — Agentic AI Research Paper Reviewer

An autonomous multi-agent system that reviews research papers like a program committee chair.

## Architecture

```
PDF / arXiv URL
      ↓
 Paper Parser  (extracts sections: abstract, intro, methods, experiments, conclusion)
      ↓
 Orchestrator  (runs 4 agents in parallel via asyncio)
  ├── Novelty Checker   → Semantic Scholar API + Claude
  ├── Methodology Critic → Claude
  ├── Claims Verifier   → Claude
  └── Clarity Reviewer  → Claude
      ↓
 Aggregator (Claude meta-reviewer synthesizes all reports)
      ↓
 Structured Review Report (JSON + Web UI)
```

## Setup

### 1. Clone / unzip the project

```bash
cd paper_reviewer
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your API key (optional — can also enter in UI)

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Run the server

```bash
python app.py
```

Open `http://localhost:5000` in your browser.

## Usage

1. Enter your Anthropic API key in the UI (or set it via environment variable)
2. Paste an **arXiv URL** like `https://arxiv.org/abs/2310.06825`  
   — OR — upload a **PDF** file
3. Click **Run Full Review**
4. Watch the 4 agents run in parallel with live progress
5. Get a full structured review with:
   - Verdict (Accept / Reject / Borderline)
   - Dimension scores (Novelty, Methodology, Claims, Clarity)
   - Strengths, Weaknesses, Required Changes
   - Per-agent drill-down reports
6. Export as JSON or print the report

## Agents

| Agent | What it does | External tool |
|---|---|---|
| Novelty Checker | Searches prior work, scores originality | Semantic Scholar API |
| Methodology Critic | Evaluates experimental rigor & reproducibility | — |
| Claims Verifier | Checks factual accuracy of key claims | — |
| Clarity Reviewer | Scores writing quality & structure | — |
| Aggregator | Synthesizes all into meta-review | — |

## Tech Stack

- **Backend**: Python, Flask, asyncio
- **LLM**: Anthropic Claude (claude-sonnet-4)
- **PDF parsing**: PyMuPDF (fitz)
- **Paper search**: Semantic Scholar API (free, no key needed)
- **Frontend**: Vanilla HTML/CSS/JS (no build step)

## Project Structure

```
paper_reviewer/
├── app.py                    # Flask web server + SSE streaming
├── requirements.txt
├── agents/
│   ├── orchestrator.py       # Master coordinator
│   ├── base_agent.py         # Shared Claude API logic
│   ├── novelty_checker.py    # Novelty & originality agent
│   ├── method_critic.py      # Methodology & rigor agent
│   ├── claims_verifier.py    # Fact-checking agent
│   ├── clarity_reviewer.py   # Writing quality agent
│   └── aggregator.py         # Meta-reviewer synthesis
├── core/
│   └── paper_parser.py       # PDF + arXiv text extraction
└── static/
    └── index.html            # Full web UI
```

## Extending the Project

- Add more agents (e.g. **Ethics Reviewer**, **Code Quality Checker**)
- Connect to **LangGraph** or **CrewAI** for graph-based orchestration
- Add a **vector database** (Chroma/Pinecone) for persistent related-work memory
- Add **citation graph analysis** using the Semantic Scholar graph API
- Build a **batch review** mode for reviewing entire paper sets
