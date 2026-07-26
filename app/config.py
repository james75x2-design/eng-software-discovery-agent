from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "app"
KB_DIR = ROOT / "knowledge_base"
INDEX_DIR = APP_DIR / "index"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "English (Australian)")
SYSTEM_PROMPT_PATH = APP_DIR / "system_prompt.txt"
def load_system_prompt() -> str:
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
