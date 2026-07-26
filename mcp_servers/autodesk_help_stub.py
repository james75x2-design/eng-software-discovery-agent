"""Local stub MCP server mimicking the Autodesk Product Help MCP server.

Phase 1: runs locally over stdio with NO Autodesk credentials, so the whole
MCP path is testable in a clean portfolio demo. Phase 2: replace this with the
real Autodesk Product Help MCP server (config change only in app/config.py /
.env - no changes to the agent or client code).
"""
from __future__ import annotations

# --- Path fix: when this script is launched directly as a subprocess (which is
# --- how the MCP client starts it), Python only puts THIS file's directory on
# --- sys.path, not the repo root - so "from mcp_servers..." would fail. Insert
# --- the repo root so the package import resolves regardless of launch cwd.
import os as _os
import sys as _sys

_REPO_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
if _REPO_ROOT not in _sys.path:
    _sys.path.insert(0, _REPO_ROOT)

from mcp.server.fastmcp import FastMCP

from mcp_servers.autodesk_help_data import (
    get_product_system_requirements as _get_reqs,
    search_autodesk_help as _search,
)

mcp = FastMCP("AutodeskProductHelp")


@mcp.tool()
def search_autodesk_help(query: str) -> str:
    """Search Autodesk Product Help for guidance on a product.

    Use for installation guidance, system requirements, or troubleshooting of
    Autodesk products (e.g., Revit, Navisworks, Civil 3D). Returns sample help
    text in this Phase 1 stub.
    """
    return _search(query)


@mcp.tool()
def get_product_system_requirements(product: str) -> str:
    """Get the system requirements for a named Autodesk product.

    Example products: "Revit", "Navisworks", "Civil 3D".
    """
    return _get_reqs(product)


if __name__ == "__main__":
    mcp.run(transport="stdio")
