# MCP Integration - Scope & Rationale

## Summary
The agent supports an optional **Model Context Protocol (MCP)** layer, scoped to
the **Autodesk Product Help** server. It is **feature-flagged off by default**
(`ENABLE_MCP=false`) so the base agent has zero MCP dependencies.

## Why only Autodesk Product Help?
I evaluated the current AEC MCP ecosystem. Nearly all AEC MCP servers are built
to **act inside design software** (read/write models, run calculations), not to
**recommend or govern which software to use**:

| MCP Server | Purpose | Fits software discovery? |
|---|---|---|
| Autodesk Revit / Fusion MCP | Act inside the model (elements, geometry) | No |
| Autodesk APS / AEC Data Model MCP | Query cloud project docs & issues | No |
| Bentley OpenSTAAD MCP | Run structural calcs inside STAAD | No |
| Bentley MicroStation MCP (coming soon) | Automate MicroStation workflows | No |
| **Autodesk Product Help MCP** | Live help / requirements / troubleshooting | **Yes** |

The Product Help server is the only one aligned with *discovery* (system
requirements, install guidance, troubleshooting). Vendor "in-application" MCP
servers (including Bentley's) are out of scope for a discovery/governance agent.

## Architecture (Phase 1)
```
DiscoveryAgent (ENABLE_MCP=true)
   -> create_react_agent(LLM, MCP tools, system+grounding)
        -> langchain-mcp-adapters MultiServerMCPClient
             -> (stdio) local stub: mcp_servers/autodesk_help_stub.py
                  tools: search_autodesk_help, get_product_system_requirements
```
- Grounding (BM25 over the approved catalogue) is still injected into the system
  prompt, so approval/licensing answers stay catalogue-grounded while the LLM can
  call Product Help tools for requirements/troubleshooting.

## Phase 2 (later): connect the real server
Replace the stub with the real Autodesk Product Help MCP server. This is a
**config-only** change in `app/mcp_client.py` `_server_config()`:
- swap the local `command`/`args` (stdio) for the vendor endpoint (e.g. `http`
  transport + URL), and add any required auth headers/token.
No changes to the agent graph or tool-handling code are needed.

## Governance notes
- The stub sends nothing to the cloud and needs no credentials - safe for demos.
- A real vendor server must be configured per its trust/auth requirements and
  reviewed under organisational DLP policy before use with production data.
