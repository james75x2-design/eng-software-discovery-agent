"""MCP client adapter for the Discovery Agent.

Loads MCP tools as LangChain/LangGraph tools via langchain-mcp-adapters.
MCP libraries are imported lazily so the base agent (ENABLE_MCP=false) has zero
MCP dependencies.

Two modes, selected by config.MCP_MODE:
  - "stub"     (default): local FastMCP stub over stdio - no credentials, safe demo.
  - "autodesk" (Phase 2): the real Autodesk Product Help MCP server over
                Streamable HTTP. Public endpoint; optional bearer token supported.

Switching modes is config-only - no changes to the agent graph or tool handling.
"""
from __future__ import annotations

import sys
from typing import List

from app import config


def _stub_server_config() -> dict:
    """Phase 1: local stub server launched over stdio."""
    return {
        "autodesk_help": {
            "command": sys.executable,
            "args": [config.MCP_AUTODESK_HELP_SCRIPT],
            "transport": "stdio",
        }
    }


def _autodesk_server_config() -> dict:
    """Phase 2: the real Autodesk Product Help MCP server (Streamable HTTP).

    The public endpoint is documented as requiring no auth; if an access token is
    provided via AUTODESK_MCP_TOKEN it is sent as an Authorization header.
    """
    server: dict = {
        "url": config.AUTODESK_MCP_URL,
        "transport": config.AUTODESK_MCP_TRANSPORT,
    }
    if config.AUTODESK_MCP_TOKEN:
        server["headers"] = {"Authorization": f"Bearer {config.AUTODESK_MCP_TOKEN}"}
    return {"autodesk_help": server}


def _server_config() -> dict:
    """Return the MultiServerMCPClient server map for the selected MCP_MODE."""
    if config.MCP_MODE == "autodesk":
        return _autodesk_server_config()
    return _stub_server_config()


async def load_mcp_tools() -> List:
    """Connect to the configured MCP server(s) and return LangChain tools.

    Returns an empty list if ENABLE_MCP is false. Connection errors propagate to
    the caller so it can fall back to the base (no-tools) path.
    """
    if not config.ENABLE_MCP:
        return []
    from langchain_mcp_adapters.client import MultiServerMCPClient

    client = MultiServerMCPClient(_server_config())
    return await client.get_tools()