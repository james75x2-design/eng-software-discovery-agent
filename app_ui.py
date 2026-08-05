"""Streamlit chat UI for the Engineering Software Discovery Agent.

Run locally (with the MCP toggle visible):
    SHOW_MCP=true streamlit run app_ui.py
Run base-only (e.g. on Streamlit Community Cloud, where the MCP subprocess/import
is not supported):
    streamlit run app_ui.py

This UI is a thin front-end over the existing app.agent.DiscoveryAgent. It does
not change any agent logic. Sidebar controls let you switch LLM provider
(Groq/Gemini). The MCP tool-layer toggle is shown ONLY when SHOW_MCP is set, so
the public deployment stays clean (base mode) while MCP remains available locally.
"""
from __future__ import annotations

import os

import streamlit as st

# Show the MCP controls only when explicitly enabled (e.g. locally). On Streamlit
# Cloud, leave SHOW_MCP unset so the toggle is hidden and the app runs base-only.
SHOW_MCP = os.getenv("SHOW_MCP", "").lower() in ("1", "true", "yes", "on")

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Engineering Software Discovery Agent",
    page_icon="🛠️",
    layout="centered",
)


# ---------------------------------------------------------------------------
# Agent builder (rebuilds when settings change)
# ---------------------------------------------------------------------------
def build_agent(provider: str, model: str, enable_mcp: bool, mcp_mode: str):
    """Apply settings via env vars, reload config, and return a fresh agent."""
    os.environ["LLM_PROVIDER"] = provider
    os.environ["LLM_MODEL"] = model
    os.environ["ENABLE_MCP"] = "true" if enable_mcp else "false"
    os.environ["MCP_MODE"] = mcp_mode

    import importlib

    from app import config as _config

    importlib.reload(_config)  # pick up the env changes
    from app import agent as _agent

    importlib.reload(_agent)
    return _agent.DiscoveryAgent()


# ---------------------------------------------------------------------------
# Sidebar controls
# ---------------------------------------------------------------------------
st.sidebar.title("⚙️ Settings")

# Default provider/model can be pre-set via env (e.g. Streamlit secrets).
_default_provider = os.getenv("LLM_PROVIDER", "gemini").lower()
_provider_options = ["gemini", "groq"]
_provider_index = _provider_options.index(_default_provider) if _default_provider in _provider_options else 0
provider = st.sidebar.selectbox("LLM provider", _provider_options, index=_provider_index)

if provider == "gemini":
    _models = ["gemini-2.0-flash", "gemini-2.5-flash", "gemini-2.5-flash-lite"]
else:
    _models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
_default_model = os.getenv("LLM_MODEL", "")
_model_index = _models.index(_default_model) if _default_model in _models else 0
model = st.sidebar.selectbox("Model", _models, index=_model_index)

# MCP controls are shown only when SHOW_MCP is set (see top of file).
enable_mcp = False
mcp_mode = "stub"
if SHOW_MCP:
    enable_mcp = st.sidebar.toggle("Enable MCP tool layer", value=False)
    if enable_mcp:
        mcp_mode = st.sidebar.radio(
            "MCP server",
            ["stub", "autodesk"],
            index=1,
            help="stub = local demo (no creds). autodesk = real Autodesk Product Help server.",
        )

st.sidebar.divider()
if st.sidebar.button("🔄 Reset conversation"):
    for key in ("agent", "messages", "settings_sig"):
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.caption(
    "This is a portfolio demo. The knowledge base is illustrative sample data "
    "and does not represent any organisation's real approved-software catalogue."
)


# ---------------------------------------------------------------------------
# (Re)build the agent when settings change
# ---------------------------------------------------------------------------
settings_sig = (provider, model, enable_mcp, mcp_mode)
if st.session_state.get("settings_sig") != settings_sig:
    try:
        st.session_state.agent = build_agent(provider, model, enable_mcp, mcp_mode)
        st.session_state.settings_sig = settings_sig
        st.session_state.messages = []
    except Exception as exc:  # noqa: BLE001 - show a friendly UI error
        st.error(
            f"Could not initialise the agent: {type(exc).__name__}: {exc}\n\n"
            "Check that your secrets/.env has a valid API key for the selected "
            "provider (GROQ_API_KEY or GOOGLE_API_KEY)."
        )
        st.stop()


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
mode_label = f"MCP: {mcp_mode}" if enable_mcp else "base (no MCP)"
st.title("🛠️ Engineering Software Discovery Agent")
st.caption(
    f"Discover, compare, and request approved engineering software · "
    f"**{provider} / {model}** · **{mode_label}**"
)

# Starter prompts
if not st.session_state.get("messages"):
    st.markdown("**Try asking:**")
    cols = st.columns(2)
    starters = [
        "What should I use for clash detection?",
        "Compare Civil 3D and InfraWorks",
        "Is Rhino approved?",
        "Is AutoCAD approved?",
    ]
    for i, s in enumerate(starters):
        if cols[i % 2].button(s, use_container_width=True):
            st.session_state.pending_prompt = s
            st.rerun()


# ---------------------------------------------------------------------------
# Render chat history
# ---------------------------------------------------------------------------
for msg in st.session_state.get("messages", []):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# ---------------------------------------------------------------------------
# Handle input (typed or from a starter button)
# ---------------------------------------------------------------------------
prompt = st.chat_input("Ask about approved engineering software…")
if not prompt and st.session_state.get("pending_prompt"):
    prompt = st.session_state.pop("pending_prompt")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                reply = st.session_state.agent.ask(prompt)
            except Exception as exc:  # noqa: BLE001 - surface provider/rate-limit errors gracefully
                reply = (
                    f"⚠️ The model call failed: **{type(exc).__name__}**.\n\n"
                    "This is often a rate limit on the free tier. Try switching "
                    "provider/model in the sidebar, or wait for the daily reset."
                )
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
