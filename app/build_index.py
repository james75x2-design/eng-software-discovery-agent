"""CLI to (re)build the retrieval index. Usage: python -m app.build_index"""
from __future__ import annotations
from app import rag


def main() -> None:
    print(f"Built index with {rag.build_index()} chunks from the knowledge base.")


if __name__ == "__main__":
    main()
