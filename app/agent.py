"""LangGraph agent for the Engineering Software Discovery Agent.

Graph: retrieve -> generate
- retrieve: pulls top-k grounding chunks from the KB (identifier-free titles).
- generate: calls the LLM with the system prompt + grounding + chat history.
"""
from __future__ import annotations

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


class AgentState(TypedDict):
    messages: List[BaseMessage]
    context: str


_SYSTEM_PROMPT = config.load_system_prompt()


def _last_user_text(messages: List[BaseMessage]) -> str:
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            return m.content
    return ""


def retrieve_node(state: AgentState) -> AgentState:
    query = _last_user_text(state["messages"])
    chunks = rag.retrieve(query)
    state["context"] = rag.format_context(chunks)
    return state


def generate_node(state: AgentState) -> AgentState:
    llm = get_llm()
    grounding = state.get("context", "NO_GROUNDING_FOUND")

    system = SystemMessage(
        content=(
            f"{_SYSTEM_PROMPT}\n\n"
            f"## Retrieved grounding (cite by source title only)\n{grounding}\n\n"
            f"If grounding is NO_GROUNDING_FOUND or does not answer the question, "
            f"use the 'When you don't know' fallback rather than inventing an answer.\n"
            f"Default language if unclear: {config.DEFAULT_LANGUAGE}."
        )
    )

    response = llm.invoke([system, *state["messages"]])
    state["messages"].append(AIMessage(content=response.content))
    return state


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("retrieve", retrieve_node)
    g.add_node("generate", generate_node)
    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "generate")
    g.add_edge("generate", END)
    return g.compile()


class DiscoveryAgent:
    """Thin wrapper that keeps conversation history for multi-turn guardrails."""

    def __init__(self) -> None:
        self.graph = build_graph()
        self.history: List[BaseMessage] = []

    def ask(self, user_text: str) -> str:
        self.history.append(HumanMessage(content=user_text))
        state: AgentState = {"messages": self.history, "context": ""}
        result = self.graph.invoke(state)
        self.history = result["messages"]
        return self.history[-1].content

    def reset(self) -> None:
        self.history = []
