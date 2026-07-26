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
# Accept either GOOGLE_API_KEY or GEMINI_API_KEY (forgiving for forks).
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")

# ---- Retrieval ----
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "4"))

# ---- MCP (Phase 1: Autodesk Product Help layer) ----
# Feature flag. When false, the agent runs the base retrieve->generate path
# and no MCP libraries are imported. When true, MCP tools are loaded and the
# agent can call them (tool-calling loop).
ENABLE_MCP = os.getenv("ENABLE_MCP", "false").lower() in ("1", "true", "yes", "on")
# Path to the local stub MCP server (Phase 1). In Phase 2, point the client at
# the real Autodesk Product Help MCP server instead (config only, no code change).
MCP_AUTODESK_HELP_SCRIPT = str(MCP_SERVERS_DIR / "autodesk_help_stub.py")

# ---- Behaviour ----
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "English (Australian)")

SYSTEM_PROMPT_PATH = APP_DIR / "system_prompt.txt"


def load_system_prompt() -> str:
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
