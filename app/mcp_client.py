"""MCP client adapter for the Discovery Agent (Phase 1).

Wraps `langchain-mcp-adapters` MultiServerMCPClient to load MCP tools as
LangChain/LangGraph tools. Import of MCP libraries happens lazily inside the
function so that when ENABLE_MCP is false the base agent has zero MCP
dependencies.

Phase 2 note: to use the REAL Autodesk Product Help MCP server, change the
server entry below from a local stdio script to the vendor endpoint/transport
(e.g. an "http" transport with a URL). No other code changes are required.
"""
from __future__ import annotations

import sys
from typing import List

from app import config


def _server_config() -> dict:
    """Return the MultiServerMCPClient server map (Phase 1: local stub)."""
    return {
        "autodesk_help": {
            # Use the SAME Python interpreter running the app to launch the stub.
            "command": sys.executable,
            "args": [config.MCP_AUTODESK_HELP_SCRIPT],
            "transport": "stdio",
        }
    }


async def load_mcp_tools() -> List:
    """Connect to configured MCP server(s) and return LangChain tools.

    Returns an empty list if ENABLE_MCP is false. Any connection error is
    surfaced to the caller so it can fall back to the base (no-tools) path.
    """
    if not config.ENABLE_MCP:
        return []
    # Lazy imports: only needed when MCP is enabled.
    from langchain_mcp_adapters.client import MultiServerMCPClient

    client = MultiServerMCPClient(_server_config())
    tools = await client.get_tools()
    return tools
