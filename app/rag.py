"""Retrieval layer: lightweight, dependency-free BM25-style retriever.

Design notes
------------
- No FAISS, torch, or sentence-transformers -> installs cleanly on Python 3.14
  and starts instantly (great for constrained/corporate environments).
- Splits markdown KB files into chunks, tags each with its source title
  (used for clean, identifier-free citations), and scores with BM25.
- For a small curated knowledge base, keyword/BM25 retrieval performs on par
  with dense vectors while being far cheaper to install and run.
- The index is built in-memory on demand and cached to a JSON file so the
  build/query split matches the original vector-store workflow.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from app import config

_TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9\-\+\.]*")

# BM25 parameters
_K1 = 1.5
_B = 0.75


@dataclass
class RetrievedChunk:
    text: str
    source_title: str


def _tokenize(text: str) -> List[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text)]


def _source_title(path: Path) -> str:
    """Human-friendly source title (no internal identifiers)."""
    return path.stem.replace("_", " ").title()


def _split_markdown(raw: str, max_chars: int = 800, overlap: int = 100) -> List[str]:
    """Simple heading-aware splitter (no external dependency)."""
    # Split on markdown headings but keep the heading with its section.
    sections = re.split(r"(?=^#{1,6}\s)", raw, flags=re.MULTILINE)
    chunks: List[str] = []
    for section in sections:
        section = section.strip()
        if not section:
            continue
        if len(section) <= max_chars:
            chunks.append(section)
            continue
        # Further split long sections by paragraph, packing up to max_chars.
        paras = [p.strip() for p in section.split("\n\n") if p.strip()]
        buf = ""
        for p in paras:
            if len(buf) + len(p) + 2 <= max_chars:
                buf = f"{buf}\n\n{p}" if buf else p
            else:
                if buf:
                    chunks.append(buf)
                # carry a small overlap from the tail of the previous buffer
                tail = buf[-overlap:] if buf else ""
                buf = f"{tail}\n\n{p}" if tail else p
        if buf:
            chunks.append(buf)
    return chunks


def build_index() -> int:
    """Build the BM25 index from knowledge_base/*.md. Returns chunk count."""
    records = []
    for md in sorted(config.KB_DIR.glob("*.md")):
        raw = md.read_text(encoding="utf-8")
        title = _source_title(md)
        for chunk in _split_markdown(raw):
            records.append({"text": chunk, "source_title": title})

    if not records:
        raise RuntimeError(f"No knowledge base files found in {config.KB_DIR}")

    # Precompute token stats for BM25.
    doc_tokens = [_tokenize(r["text"]) for r in records]
    doc_len = [len(t) for t in doc_tokens]
    avgdl = sum(doc_len) / len(doc_len) if doc_len else 0.0

    df: Counter = Counter()
    for toks in doc_tokens:
        for term in set(toks):
            df[term] += 1

    index = {
        "records": records,
        "doc_tf": [dict(Counter(t)) for t in doc_tokens],
        "doc_len": doc_len,
        "avgdl": avgdl,
        "df": dict(df),
        "n_docs": len(records),
    }

    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    (config.INDEX_DIR / "bm25_index.json").write_text(
        json.dumps(index), encoding="utf-8"
    )
    return len(records)


def _load_index() -> Dict | None:
    path = config.INDEX_DIR / "bm25_index.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _bm25_score(query_terms: List[str], idx: Dict, doc_i: int) -> float:
    tf = idx["doc_tf"][doc_i]
    dl = idx["doc_len"][doc_i]
    avgdl = idx["avgdl"] or 1.0
    n = idx["n_docs"]
    df = idx["df"]
    score = 0.0
    for term in query_terms:
        if term not in tf:
            continue
        n_qi = df.get(term, 0)
        if n_qi == 0:
            continue
        idf = math.log(1 + (n - n_qi + 0.5) / (n_qi + 0.5))
        freq = tf[term]
        denom = freq + _K1 * (1 - _B + _B * dl / avgdl)
        score += idf * (freq * (_K1 + 1)) / denom
    return score


def retrieve(query: str, k: int | None = None) -> List[RetrievedChunk]:
    """Return top-k chunks for a query. Empty list if no index."""
    idx = _load_index()
    if idx is None:
        return []
    k = k or config.RAG_TOP_K
    query_terms = _tokenize(query)
    scored = [
        (_bm25_score(query_terms, idx, i), i) for i in range(idx["n_docs"])
    ]
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [i for score, i in scored[:k] if score > 0]
    records = idx["records"]
    return [
        RetrievedChunk(
            text=records[i]["text"],
            source_title=records[i].get("source_title", "Knowledge base article"),
        )
        for i in top
    ]


def format_context(chunks: List[RetrievedChunk]) -> str:
    """Format retrieved chunks into a grounding block for the LLM."""
    if not chunks:
        return "NO_GROUNDING_FOUND"
    blocks = []
    for i, c in enumerate(chunks, 1):
        blocks.append(f"[Source {i}: {c.source_title}]\n{c.text}")
    return "\n\n---\n\n".join(blocks)
