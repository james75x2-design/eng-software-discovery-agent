"""Local stub MCP server mimicking the Autodesk Product Help MCP server.

Phase 1: this runs locally over stdio with NO Autodesk credentials, so the
whole MCP path is testable in a clean portfolio demo. Phase 2: replace this
with the real Autodesk Product Help MCP server (config change only, in
app/config.py / .env — no changes to the agent or client code).

Run standalone (for a quick manual check):
    python mcp_servers/autodesk_help_stub.py
It will wait on stdio for an MCP client; that's expected.
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

# Import the pure-Python logic (unit-tested separately).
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
