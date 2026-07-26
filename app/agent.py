"""Discovery Agent.

Two paths, selected by config.ENABLE_MCP:

- ENABLE_MCP = false (default):
    Base LangGraph graph  retrieve -> generate  (no MCP libs imported, and NO
    tool guidance in the system prompt so the agent never mentions tools it
    does not have).

- ENABLE_MCP = true:
    A tool-calling ReAct agent (langgraph.prebuilt.create_react_agent) given the
    MCP tools AND the retrieved KB grounding. Tool-usage guidance is injected
    ONLY in this mode.

Both paths keep conversation history so the consistency guardrail can fire.
"""
from __future__ import annotations

import asyncio
from typing import List, TypedDict

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
)
from langgraph.graph import END, StateGraph

from app import config, rag
from app.llm import get_llm

_SYSTEM_PROMPT = config.load_system_prompt()

# Injected ONLY when MCP is enabled (Option 2: no tool talk in base mode).
_TOOL_GUIDANCE = (
    "\n\n## Using tools\n"
    "- An Autodesk Product Help tool is available. Use it to fetch current system "
    "requirements, installation guidance, or troubleshooting steps when the user "
    "asks about them.\n"
    "- Prefer the approved software catalogue for approval/licensing status, and "
    "the help tool for product usage/requirements/troubleshooting detail.\n"
    "- Only call a tool when it is relevant. Do not call tools for approval-status "
    "questions the catalogue already answers.\n"
    "- After using a tool, cite it as \"Source: Autodesk Product Help\"."
)


def tool_guidance() -> str:
    """Return tool-usage guidance only when MCP is enabled; else empty string."""
    return _TOOL_GUIDANCE if config.ENABLE_MCP else ""


def _last_user_text(messages: List[BaseMessage]) -> str:
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            return m.content
    return ""


def _system_content(grounding: str) -> str:
    return (
        f"{_SYSTEM_PROMPT}{tool_guidance()}\n\n"
        f"## Retrieved grounding (cite by source title only)\n{grounding}\n\n"
        f"If grounding is NO_GROUNDING_FOUND or does not answer the question, use "
        f"the IT Service Desk fallback rather than inventing an answer.\n"
        f"Default language if unclear: {config.DEFAULT_LANGUAGE}."
    )


# ---------------------------------------------------------------------------
# Base path (ENABLE_MCP = false): retrieve -> generate
# ---------------------------------------------------------------------------
class AgentState(TypedDict):
    messages: List[BaseMessage]
    context: str


def _retrieve_node(state: AgentState) -> AgentState:
    state["context"] = rag.format_context(rag.retrieve(_last_user_text(state["messages"])))
    return state


def _generate_node(state: AgentState) -> AgentState:
    llm = get_llm()
    system = SystemMessage(content=_system_content(state.get("context", "NO_GROUNDING_FOUND")))
    response = llm.invoke([system, *state["messages"]])
    state["messages"].append(AIMessage(content=response.content))
    return state


def _build_base_graph():
    g = StateGraph(AgentState)
    g.add_node("retrieve", _retrieve_node)
    g.add_node("generate", _generate_node)
    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "generate")
    g.add_edge("generate", END)
    return g.compile()


# ---------------------------------------------------------------------------
# Public agent
# ---------------------------------------------------------------------------
class DiscoveryAgent:
    """Keeps conversation history and routes to the base or MCP path."""

    def __init__(self) -> None:
        self.history: List[BaseMessage] = []
        self._mcp_enabled = config.ENABLE_MCP
        self._base_graph = None
        self._mcp_tools = None
        if not self._mcp_enabled:
            self._base_graph = _build_base_graph()

    def _ask_base(self, user_text: str) -> str:
        self.history.append(HumanMessage(content=user_text))
        result = self._base_graph.invoke({"messages": self.history, "context": ""})
        self.history = result["messages"]
        return self.history[-1].content

    async def _ensure_mcp_tools(self):
        if self._mcp_tools is None:
            from app.mcp_client import load_mcp_tools
            self._mcp_tools = await load_mcp_tools()
        return self._mcp_tools

    async def _ask_mcp_async(self, user_text: str) -> str:
        from langgraph.prebuilt import create_react_agent
        tools = await self._ensure_mcp_tools()
        llm = get_llm()
        grounding = rag.format_context(rag.retrieve(user_text))
        agent = create_react_agent(llm, tools, prompt=_system_content(grounding))
        self.history.append(HumanMessage(content=user_text))
        result = await agent.ainvoke({"messages": self.history})
        msgs = result["messages"]
        self.history = msgs
        for m in reversed(msgs):
            if isinstance(m, AIMessage) and m.content:
                return m.content
        return msgs[-1].content

    def _ask_mcp(self, user_text: str) -> str:
        return asyncio.run(self._ask_mcp_async(user_text))

    def ask(self, user_text: str) -> str:
        return self._ask_mcp(user_text) if self._mcp_enabled else self._ask_base(user_text)

    def reset(self) -> None:
        self.history = []
