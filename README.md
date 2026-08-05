# 🛠️ Engineering Software Discovery Agent

A governance-aware, RAG-grounded conversational agent that helps engineering/AEC
teams **discover, compare, and request approved software**. Built with
**LangChain + LangGraph**, pluggable **Groq / Gemini** backends, a
**dependency-free BM25 retriever**, an optional **Model Context Protocol (MCP)**
tool layer (real Autodesk Product Help server), a **guardrail-first evaluation
harness (100% pass)**, and a **deployed Streamlit chat UI**.

**🔗 Live demo:** https://eng-software-discovery-agent-xpp99seubauknbenwtqfiq.streamlit.app

> **Personal portfolio project.** Independent work demonstrating enterprise AI
> agent architecture, guardrails, evaluation, and deployment. It is
> **company-agnostic** — the knowledge base is illustrative sample data and does
> not represent any organisation's real approved-software catalogue, licensing
> status, or internal policies.

---

## 🚀 Live Demo

Try it in your browser — no install required:

**👉 https://eng-software-discovery-agent-xpp99seubauknbenwtqfiq.streamlit.app**

The public demo runs in **base mode** (RAG + guardrails) on free-tier LLMs.
To see the **live Autodesk Product Help MCP integration**, clone the repo and run
locally with `SHOW_MCP=true` (see #running-locally).

<img src="screenshots/demo_clash_detection.png" alt="Deployed Streamlit chat UI answering a clash-detection question with a cited, grounded response" />

---

<img src="screenshots/demo_autocad_disambiguation.png" alt="Agent asking the user to clarify which AutoCAD product they mean, demonstrating ambiguous-product-name handling" />

---

## Why this exists

Engineers, designers, and graduates constantly ask:

- *"Which tool should I use for clash detection?"*
- *"Civil 3D vs InfraWorks?"*
- *"Is Rhino approved? How do I request it?"*
- *"What are the system requirements for Revit 2026?"*

These questions normally bounce between IT support, software-asset teams, and
discipline leads. This agent answers them instantly from grounded, approved
sources — while respecting governance, licensing, confidentiality, and
escalation rules.

---

## Key features

- **RAG grounding** over an approved-software knowledge base.
- **Lightweight retrieval** — a pure-Python BM25 retriever (no FAISS/torch), so it
  installs in seconds and runs on any Python 3.11–3.14.
- **Guardrail-first system prompt**: scope control, confidentiality, citation
  cleansing (no leaked project/client identifiers), currency caveats, cross-turn
  consistency, discipline-neutral routing, disagreement handling, anti-hallucination,
  ambiguous-product-name disambiguation, and a locked fallback.
- **LangGraph state machine** (`retrieve → generate`) for the base path, plus
  LangGraph's prebuilt ReAct agent for the MCP tool-calling path.
- **Pluggable LLM** — Groq (default `llama-3.3-70b-versatile`) or Gemini via a
  single env var; switchable live in the UI.
- **Optional MCP tool layer** — connects to Autodesk's official **Product Help MCP
  server** (real, hosted, 110+ products). Feature-flagged; see
  docs/MCP_INTEGRATION.md.
- **Evaluation harness** — capability, scope, guardrail, anti-hallucination, and
  MCP tool-routing cases with a weighted, resilient scorer. **Latest run: 100%
  (29/29, zero errors)** — see eval-runs/.
- **Streamlit chat UI** — deployed publicly; provider switch + graceful rate-limit
  handling.
- **CI-ready** — GitHub Actions smoke test on every push.

---

## Architecture

```
                    +-------------------+
   user (UI/CLI) -->|  DiscoveryAgent   |  (keeps conversation history)
                    +---------+---------+
                              |
            ENABLE_MCP=false  |  ENABLE_MCP=true
            (base graph)      |  (ReAct + MCP tools)
                              |
                 +------------v------------+
                 |     retrieve (BM25)     |  top-k over knowledge_base/*.md
                 |  (identifier-free       |
                 |   source titles)        |
                 +------------+------------+
                              |
                 +------------v------------+
                 |        generate         |  system prompt + grounding [+ tools]
                 |   (Groq / Gemini LLM)   |  -> guardrailed answer with citations
                 +-------------------------+
```

When `ENABLE_MCP=true` and `MCP_MODE=autodesk`, the agent can call the **real
Autodesk Product Help MCP server** (system requirements, install, troubleshooting)
while still grounding approval/licensing answers in the catalogue. See
docs/ARCHITECTURE.md and
docs/MCP_INTEGRATION.md.

---

## Running locally

```bash
git clone https://github.com/james75x2-design/eng-software-discovery-agent.git
cd eng-software-discovery-agent
python -m pip install -r requirements.txt

cp .env.example .env          # add your GROQ_API_KEY and/or GOOGLE_API_KEY
python -m app.build_index     # build the BM25 index
```

### Command-line assistant
```bash
python -m app.cli
```

### Web chat UI (Streamlit)
```bash
# Base mode (matches the public demo):
streamlit run app_ui.py

# With the MCP tool layer visible (real Autodesk Product Help server):
SHOW_MCP=true streamlit run app_ui.py
```

Example (MCP on, locally):

```
You: What are the system requirements for Revit 2026?
Agent: 64-bit Windows 10 v1809+/11, 16 GB RAM (32 GB recommended), DirectX 11
       GPU (Shader Model 5), .NET 8, 30 GB disk... Source: Autodesk Product Help.

You: What should I use for clash detection?
Agent: Navisworks Manage, ACC Model Coordination, Solibri Office...
       Source: Approved Software Catalogue.
```

The first question calls the real Autodesk server; the second stays
catalogue-grounded — a demonstration of correct tool-routing.

---

## Evaluation

```bash
python -m app.build_index
python -m evals.run_eval                              # base + guardrail + anti-hallucination
ENABLE_MCP=true python -m evals.run_eval --section MCP   # tool-routing (stub or real)
```

Latest committed run: **100% weighted pass (29/29), zero errors** —
see eval-runs/base_v1.4.md. Methodology in
EVAL_HARNESS.md.

---

## Governance & safety design

| Concern | How it's handled |
|---|---|
| Scope creep | Explicit "what you do not do" list; refuses pricing, contracts, engineering calcs |
| Confidentiality | Ignores project/client identifiers; strips them from citations |
| Hallucinated specs | Refuses system requirements/versions unless grounded or from a tool result |
| Fabricated citations | Never attributes a source it didn't use |
| Ambiguous products | Clarifies "AutoCAD" vs "AutoCAD LT" before answering |
| Stale data | Currency caveat when catalogue entry age is uncertain |
| Contradiction | Cross-turn consistency check via retained history |
| Bias in tool choice | Discipline-specific choices routed to Discipline Lead (neutral) |
| Wrong answers | Disagreement handling: acknowledge, stop asserting, route to verification |

---

## Design notes & lessons learned

Engineering decisions and hard-won lessons from building, testing, and deploying
this project:

### Retrieval: BM25 over dense vectors
Started with FAISS + sentence-transformers, but heavy ML wheels wouldn't install
on a locked-down Python 3.14 environment. Switched to a **pure-Python BM25
retriever** — installs in seconds, runs anywhere, and for a small curated
knowledge base performs on par with dense vectors. Lesson: match retrieval
complexity to corpus size; don't pay the dependency tax you don't need.

### Provider-agnostic by design
The LLM layer is swappable between **Groq and Gemini** via a single env var. This
proved essential in practice: free-tier quotas exhaust quickly during eval-heavy
development, and being able to flip providers (or Gemini models) spreads load
across independent quota buckets. Lesson: for anything running on free tiers,
provider-agnosticism isn't a nicety — it's operational resilience.

### Guardrails are prompt-enforced *and* code-enforced
Confidentiality isn't left to the model alone: the retrieval layer exposes only
identifier-free source titles, so internal identifiers can't leak through
citations even if the prompt slips. Lesson: defend critical guardrails in more
than one layer.

### Anti-hallucination: a real finding, fixed with a regression test
Early testing caught the base agent **inventing Revit system requirements and
fabricating a citation** when no grounding existed. Root cause: the prompt said
"use grounding, else fall back" but never *forbade* answering from training
knowledge. Fixed by an explicit rule forbidding ungrounded specs, plus
`NoFabricate` eval cases that assert the agent defers instead of inventing. This
also became the clearest demonstration of *why* the MCP layer exists (base defers →
MCP answers authoritatively). Lesson: verify the real data path, then guard it
with a regression test so the fix can't silently regress.

### Evaluation harnesses are token-hungry — and must be resilient
A single full eval run makes ~20+ LLM calls; a few runs can drain a free daily
quota. When a provider returned mid-run errors (Groq `tool_use_failed`, Gemini
`429`), the harness originally **crashed**. Fixed with per-case try/except that
records an `ERROR` and continues, so one flaky call never aborts the whole run.
Lesson: test harnesses need the same robustness you'd expect from production code.

### Config precedence gotcha (`.env` vs session vars)
`python-dotenv` does **not** override existing OS/session environment variables.
A stale `$env:LLM_MODEL` set earlier in a shell silently shadowed the `.env`
value, causing the wrong (quota-drained) model to be used. Lesson: when `.env`
changes "don't take effect," suspect a session-variable override — clear it or use
a fresh shell.

### MCP scope: pick the server that fits the job
Nearly all AEC MCP servers (Autodesk Revit/Fusion, Bentley STAAD/MicroStation) are
built to *act inside* design software, not to *recommend which software to use*.
Only the **Autodesk Product Help** server aligns with a discovery/governance agent,
so MCP was scoped to it — a documented, reasoned boundary rather than bolting on
MCP for buzzword's sake. See docs/MCP_INTEGRATION.md.

### Deployment: capability split via `SHOW_MCP`
The MCP path launches a local subprocess, which Streamlit Community Cloud's
sandbox doesn't support. Rather than ship a broken button publicly, a `SHOW_MCP`
flag hides the MCP toggle on Cloud (clean base-mode demo) while keeping it fully
available locally. Lesson: a public demo should have **zero broken paths**;
feature-flag environment-specific capabilities.

---

## Project structure

```
eng-software-discovery-agent/
├── app/
│   ├── agent.py            # LangGraph agent; base + MCP paths
│   ├── rag.py              # dependency-free BM25 index + retrieval
│   ├── llm.py              # Groq / Gemini factory
│   ├── config.py           # env-driven config
│   ├── mcp_client.py       # MCP client adapter (stub / real Autodesk)
│   ├── build_index.py      # python -m app.build_index
│   ├── cli.py              # interactive CLI assistant
│   └── system_prompt.txt   # runtime guardrail prompt
├── app_ui.py               # Streamlit chat UI (deployed)
├── mcp_servers/            # local FastMCP stub (Phase 1)
├── knowledge_base/         # SAMPLE approved-software data (markdown)
├── evals/                  # eval_cases.yaml + resilient run_eval.py
├── eval-runs/              # dated results (100% run committed)
├── docs/                   # SYSTEM_PROMPT, ARCHITECTURE, KNOWLEDGE_STRUCTURE, MCP_INTEGRATION
├── EVAL_HARNESS.md
├── requirements.txt
└── .github/workflows/ci.yml
```

---

## Tech stack

LangChain · LangGraph · Model Context Protocol (MCP) · BM25 (pure Python) ·
Groq · Google Gemini · Streamlit · Python 3.11+

---

## Licence

MIT — see LICENSE.
