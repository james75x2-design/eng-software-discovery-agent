"""Central configuration loaded from environment variables."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "app"
KB_DIR = ROOT / "knowledge_base"
INDEX_DIR = APP_DIR / "index"
MCP_SERVERS_DIR = ROOT / "mcp_servers"

# ---- LLM ----
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")

# ---- Retrieval ----
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))

# ---- MCP (Phase 1) ----
ENABLE_MCP = os.getenv("ENABLE_MCP", "false").lower() in ("1", "true", "yes", "on")
MCP_AUTODESK_HELP_SCRIPT = str(MCP_SERVERS_DIR / "autodesk_help_stub.py")

# ---- MCP mode (Phase 2): "stub" (local demo) or "autodesk" (real remote server) ----
MCP_MODE = os.getenv("MCP_MODE", "stub").lower()
AUTODESK_MCP_URL = os.getenv("AUTODESK_MCP_URL", "https://developer.api.autodesk.com/knowledge/public/v1/mcp")
AUTODESK_MCP_TRANSPORT = os.getenv("AUTODESK_MCP_TRANSPORT", "streamable_http")
AUTODESK_MCP_TOKEN = os.getenv("AUTODESK_MCP_TOKEN", "")

# ---- Behaviour ----
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "English (Australian)")

SYSTEM_PROMPT_PATH = APP_DIR / "system_prompt.txt"


def load_system_prompt() -> str:
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
