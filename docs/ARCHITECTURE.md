# Architecture

## Overview
A RAG-grounded LangGraph agent that answers software-discovery questions from an
approved-software knowledge base while enforcing governance guardrails defined in
the system prompt.

## Components
| Component | File | Responsibility |
|---|---|---|
| Config | `app/config.py` | Env vars, paths, model + retrieval settings |
| LLM factory | `app/llm.py` | Returns a Groq or Gemini chat model |
| Retrieval | `app/rag.py` | Dependency-free BM25 index; identifier-free source titles |
| Agent graph | `app/agent.py` | LangGraph `retrieve -> generate`; multi-turn history |
| CLI | `app/cli.py` | Interactive chat loop |
| Index builder | `app/build_index.py` | Rebuilds the index from the KB |
| System prompt | `app/system_prompt.txt` | All guardrails (source of truth in `docs/`) |

## Data flow
1. User message enters `DiscoveryAgent.ask()`, appended to history.
2. `retrieve` node scores the latest user turn against the BM25 index and pulls
   top-k KB chunks. Each carries only a human-friendly source title (no IDs).
3. `generate` node builds a system message = guardrail prompt + grounding +
   language default, then calls the LLM with the full conversation history.
4. Response is appended to history and returned.

## Retrieval design (lightweight by choice)
- **No FAISS / torch / sentence-transformers.** A pure-Python BM25 retriever
  installs in seconds and runs on any Python 3.11–3.14. This keeps corporate
  installs unblocked and Codespaces startup fast and cheap.
- **Index:** JSON file in `app/index/` (git-ignored, rebuildable).
- **Chunking:** heading-aware markdown splitter (~800 chars, 100 overlap).
- **Citation hygiene:** only the file-derived title is exposed to the model, so
  internal identifiers in source text never surface in citations.

## Why LangGraph
Explicit, inspectable state machine — easy to extend (add a `classify_intent`,
`draft_ticket`, or `guardrail_check` node). History is first-class, which is what
makes the cross-turn consistency guardrail possible.

## Extensibility roadmap
- Tools: ServiceNow draft-request (draft only), SharePoint live search.
- Nodes: intent classifier, explicit guardrail-verification node.
- Judging: LLM-as-judge eval pass alongside the keyword scorer.
- Optional upgrade path: swap BM25 for dense vectors (FAISS) if the KB grows large.
