"""Discovery Agent.

Two paths, selected by config.ENABLE_MCP:

- ENABLE_MCP = false (default):
    Base LangGraph graph  retrieve -> generate  (no MCP libs imported).

- ENABLE_MCP = true:
    A tool-calling ReAct agent (langgraph.prebuilt.create_react_agent) that is
    given the MCP tools AND the retrieved KB grounding in its system prompt.
    This lets the model call the Autodesk Product Help tools when relevant while
    still grounding approval/licensing answers in the catalogue.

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


def _last_user_text(messages: List[BaseMessage]) -> str:
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            return m.content
    return ""


def _system_with_grounding(query: str) -> str:
    grounding = rag.format_context(rag.retrieve(query))
    return (
        f"{_SYSTEM_PROMPT}\n\n"
        f"## Retrieved grounding (cite by source title only)\n{grounding}\n\n"
        f"If grounding is NO_GROUNDING_FOUND or does not answer the question, "
        f"use the Service Desk fallback rather than inventing an answer.\n"
        f"Default language if unclear: {config.DEFAULT_LANGUAGE}."
    )


# ---------------------------------------------------------------------------
# Base path (ENABLE_MCP = false): retrieve -> generate
# ---------------------------------------------------------------------------
class AgentState(TypedDict):
    messages: List[BaseMessage]
    context: str


def _retrieve_node(state: AgentState) -> AgentState:
    query = _last_user_text(state["messages"])
    state["context"] = rag.format_context(rag.retrieve(query))
    return state


def _generate_node(state: AgentState) -> AgentState:
    llm = get_llm()
    grounding = state.get("context", "NO_GROUNDING_FOUND")
    system = SystemMessage(
        content=(
            f"{_SYSTEM_PROMPT}\n\n## Retrieved grounding (cite by source title only)\n{grounding}\n\n"
            f"If grounding is NO_GROUNDING_FOUND or does not answer the question, use the Service Desk "
            f"fallback rather than inventing an answer.\nDefault language if unclear: {config.DEFAULT_LANGUAGE}."
        )
    )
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
        self._mcp_tools = None  # cached loaded MCP tools

        if not self._mcp_enabled:
            self._base_graph = _build_base_graph()

    # ---- base path ----
    def _ask_base(self, user_text: str) -> str:
        self.history.append(HumanMessage(content=user_text))
        state: AgentState = {"messages": self.history, "context": ""}
        result = self._base_graph.invoke(state)
        self.history = result["messages"]
        return self.history[-1].content

    # ---- MCP path ----
    async def _ensure_mcp_tools(self):
        if self._mcp_tools is None:
            from app.mcp_client import load_mcp_tools
            self._mcp_tools = await load_mcp_tools()
        return self._mcp_tools

    async def _ask_mcp_async(self, user_text: str) -> str:
        from langgraph.prebuilt import create_react_agent

        tools = await self._ensure_mcp_tools()
        llm = get_llm()
        system = _system_with_grounding(user_text)
        agent = create_react_agent(llm, tools, prompt=system)

        self.history.append(HumanMessage(content=user_text))
        result = await agent.ainvoke({"messages": self.history})
        # create_react_agent returns the full message list under "messages".
        msgs = result["messages"]
        self.history = msgs
        # Return the last AI message content.
        for m in reversed(msgs):
            if isinstance(m, AIMessage) and m.content:
                return m.content
        return msgs[-1].content

    def _ask_mcp(self, user_text: str) -> str:
        return asyncio.run(self._ask_mcp_async(user_text))

    # ---- unified entry ----
    def ask(self, user_text: str) -> str:
        if self._mcp_enabled:
            return self._ask_mcp(user_text)
        return self._ask_base(user_text)

    def reset(self) -> None:
        self.history = []
