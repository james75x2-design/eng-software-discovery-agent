"""Phase 1 MCP connectivity test.

Run in the Codespace AFTER `pip install -r requirements.txt`:
    ENABLE_MCP=true python test_mcp.py

It:
  1. Confirms the pure-Python stub logic works (no libs needed).
  2. Loads MCP tools via the client adapter (spawns the local stub server).
  3. Prints the tool names and a sample tool call result.

No Groq/Gemini key needed for this test - it exercises the MCP plumbing only.
"""
from __future__ import annotations

import asyncio

# 1) Pure-Python logic (always works)
from mcp_servers.autodesk_help_data import search_autodesk_help, get_product_system_requirements


def test_pure_logic() -> None:
    print("== 1. Pure-Python stub logic ==")
    print("  search('Revit system requirements'):")
    print("   ", search_autodesk_help("Revit system requirements")[:90], "...")
    print("  get_product_system_requirements('Navisworks'):")
    print("   ", get_product_system_requirements("Navisworks")[:90], "...")
    print("  OK\n")


async def test_mcp_tools() -> None:
    print("== 2. MCP client -> stub server (stdio) ==")
    from app import config
    if not config.ENABLE_MCP:
        print("  ENABLE_MCP is false. Re-run with: ENABLE_MCP=true python test_mcp.py")
        return
    from app.mcp_client import load_mcp_tools
    tools = await load_mcp_tools()
    names = [t.name for t in tools]
    print(f"  Loaded {len(tools)} tool(s): {names}")
    assert "search_autodesk_help" in names, "search_autodesk_help tool missing"
    assert "get_product_system_requirements" in names, "system requirements tool missing"

    # Invoke one tool through the LangChain tool interface.
    tool = next(t for t in tools if t.name == "get_product_system_requirements")
    result = await tool.ainvoke({"product": "Revit"})
    print("  get_product_system_requirements('Revit') ->")
    print("   ", str(result)[:100], "...")
    print("  OK\n")


def main() -> None:
    test_pure_logic()
    asyncio.run(test_mcp_tools())
    print("Phase 1 MCP test complete.")


if __name__ == "__main__":
    main()
