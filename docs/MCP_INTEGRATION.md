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

## Architecture
```
DiscoveryAgent (ENABLE_MCP=true)
   -> create_react_agent(LLM, MCP tools, system+grounding)
        -> langchain-mcp-adapters MultiServerMCPClient
             -> stub  (MCP_MODE=stub):     stdio local mcp_servers/autodesk_help_stub.py
             -> real  (MCP_MODE=autodesk): Streamable HTTP Autodesk Product Help endpoint
```
- Grounding (BM25 over the approved catalogue) is still injected into the system
  prompt, so approval/licensing answers stay catalogue-grounded while the LLM can
  call Product Help tools for requirements/troubleshooting.
- Tool-usage guidance is injected into the system prompt **only** when MCP is
  enabled, so the base agent never references a tool it does not have.

## Phase 2: connect the real Autodesk Product Help MCP server

The agent can connect to Autodesk's official, hosted **Product Help MCP server**
(read-only search over help docs for 110+ products, launched April 2026). This is
a **config-only** switch - no changes to the agent graph or tool handling.

| Setting | Value |
|---|---|
| Endpoint | https://developer.api.autodesk.com/knowledge/public/v1/mcp |
| Transport | Streamable HTTP |
| Tools | get_available_products, search_help_content |
| Auth | Public endpoint (no key). Some clients trigger an OAuth sign-in; an optional bearer token is supported via AUTODESK_MCP_TOKEN. |

### Enable it
```
ENABLE_MCP=true MCP_MODE=autodesk python -m app.cli
```
The stub remains the default (MCP_MODE=stub) for credential-free demos.

### Notes
- The ReAct agent discovers tools dynamically, so the real server's tool names
  work without code changes.
- The base agent (ENABLE_MCP=false) still imports no MCP libraries.

## Governance notes
- The stub sends nothing to the cloud and needs no credentials - safe for demos.
- The real server is Autodesk-hosted and read-only. If used with any production
  or sensitive workflow, review under organisational DLP policy first.
