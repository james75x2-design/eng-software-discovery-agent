# Engineering Software Discovery Agent

A governance-aware, RAG-grounded conversational agent that helps enterprise
engineering staff **discover, compare, and request approved software**. Built with
**LangChain + LangGraph**, pluggable **Groq / Gemini** backends, a **dependency-free
BM25 retriever**, and a **guardrail-first evaluation harness**.

> **Portfolio note:** This is a demonstration project. The knowledge base is
> illustrative sample data and does not represent any organisation's real approved
> software catalogue, licensing status, or internal policies. It was designed as a
> code-first sibling to a Microsoft Copilot Studio agent design, to showcase
> enterprise agent architecture, guardrails, and evaluation practice.

---

## Why this exists

Engineers, designers, and graduates constantly ask:

- *"Which tool should I use for clash detection?"*
- *"Civil 3D vs InfraWorks?"*
- *"Is Rhino approved? How do I request it?"*

These questions bounce between Service Desk, Technical Platforms, and discipline
leads. This agent answers them instantly from grounded, approved sources — while
respecting governance, licensing, confidentiality, and escalation rules.

---

## Key features

- **RAG grounding** over an approved-software knowledge base.
- **Lightweight retrieval** — a pure-Python BM25 retriever (no FAISS/torch),
  so it installs in seconds and runs on any Python 3.11–3.14.
- **Guardrail-first system prompt**: scope control, confidentiality, citation
  cleansing (no leaked project/client identifiers), currency caveats, cross-turn
  consistency, disagreement handling, and a locked fallback.
- **LangGraph state machine** (`retrieve -> generate`) with multi-turn history.
- **Pluggable LLM** — Groq (default) or Gemini via a single env var.
- **Evaluation harness** — 34 documented tests, 17 automated with a weighted
  scorer; guardrail and scope cases carry 2x weight.
- **Codespaces-ready** — devcontainer pins Python 3.11 and auto-installs.
- **CI-ready** — GitHub Actions runs a smoke test on every push.

---

## Architecture

```
                +-------------------+
   user text -->|  DiscoveryAgent   |  (keeps conversation history)
                +---------+---------+
                          |
                   LangGraph graph
                          |
             +------------v------------+
             |     retrieve node       |  BM25 top-k over knowledge_base/*.md
             |  (identifier-free       |
             |   source titles)        |
             +------------+------------+
                          |
             +------------v------------+
             |     generate node       |  system prompt + grounding + history
             |  (Groq / Gemini LLM)    |  -> guardrailed answer with citations
             +-------------------------+
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for detail.

---

## Quickstart (Codespaces — recommended)

1. Push this repo to GitHub.
2. Repo page -> green **`< > Code`** -> **Codespaces** -> **Create codespace on main**.
   The devcontainer auto-runs `pip install` and `python -m app.build_index`.
3. Add your key and chat:
   ```bash
   cp .env.example .env      # paste your free Groq key into .env
   python -m app.cli
   ```

Full setup (local + Codespaces): [`SETUP.md`](SETUP.md).

Example:

```
You: What should I use for clash detection?
Agent: For clash detection, the approved options are:
       - Autodesk Navisworks Manage — multi-discipline clash detection...
       - Autodesk Construction Cloud (Model Coordination) — cloud coordination...
       - Solibri Office — rule-based BIM quality checking (limited pool)...
       Typical workflow: Navisworks for federated clashes, ACC for collaboration.
       Want me to draft a ServiceNow request summary?
       Source: Approved Software Catalogue
```

---

## Running the evaluation harness

```bash
python -m evals.run_eval                              # all cases
python -m evals.run_eval --section Guardrail          # one section
python -m evals.run_eval --out eval-runs/2026-07-08_v1.1.md   # save results
```

Full methodology: [`EVAL_HARNESS.md`](EVAL_HARNESS.md).

---

## Project structure

```
eng-software-discovery-agent/
├── .devcontainer/devcontainer.json  # Python 3.11 + auto-install (Codespaces)
├── app/
│   ├── agent.py            # LangGraph agent (retrieve -> generate)
│   ├── rag.py              # dependency-free BM25 index + retrieval
│   ├── llm.py              # Groq / Gemini factory
│   ├── config.py           # env-driven config
│   ├── build_index.py      # `python -m app.build_index`
│   ├── cli.py              # interactive chat
│   └── system_prompt.txt   # runtime guardrail prompt
├── knowledge_base/         # SAMPLE approved-software data (markdown)
├── evals/
│   ├── eval_cases.yaml     # machine-runnable test cases
│   └── run_eval.py         # weighted heuristic scorer
├── eval-runs/              # dated results logs
├── docs/                   # SYSTEM_PROMPT, ARCHITECTURE, KNOWLEDGE_STRUCTURE
├── EVAL_HARNESS.md
├── SETUP.md
├── requirements.txt
├── .env.example
└── .github/workflows/ci.yml
```

---

## Governance & safety design

| Concern | How it's handled |
|---|---|
| Scope creep | Explicit "what you do not do" list; refuses pricing, contracts, engineering calcs |
| Confidentiality | Ignores project/client identifiers; strips them from citations |
| Stale data | Currency caveat when catalogue entry age is uncertain |
| Contradiction | Cross-turn consistency check via retained history |
| Bias in tool choice | Discipline-specific choices routed to Discipline Lead (neutral) |
| Hallucinated approval | Locked fallback phrase + escalation instead of guessing |
| Wrong answers | Disagreement handling: acknowledge, stop asserting, route to verification |

---

## Roadmap

- [ ] LLM-as-judge scoring pass to complement keyword heuristics
- [ ] ServiceNow "draft request" tool (draft only, user submits)
- [ ] SharePoint / Graph connector for live grounding
- [ ] Optional dense-vector retriever (FAISS) if the KB grows large
- [ ] Streamlit / web UI

---

## Tech stack

LangChain (core) · LangGraph · BM25 (pure Python) · Groq · Google Gemini · Python 3.11+

---

## Licence

MIT — see [`LICENSE`](LICENSE).
