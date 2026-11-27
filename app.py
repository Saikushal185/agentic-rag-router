"""Streamlit chat UI for the agentic RAG router.

Run:  streamlit run app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

st.set_page_config(page_title="Operations copilot", layout="wide")

if st.sidebar.radio("Workspace", ["Delivery evidence", "Original model chat"]) == "Delivery evidence":
    from operations_ui import render
    render()
    st.stop()

from agentic_rag.config import (  # noqa: E402
    EMBEDDING_BACKEND,
    ROUTER_MODEL,
    SYNTHESIS_MODEL,
    WEB_SEARCH_BACKEND,
)
from agentic_rag.router import answer  # noqa: E402

LABELS = {"query_sql": "🗄️ SQL", "search_docs": "📚 Docs", "web_search": "🌐 Web"}


st.title("🧭 Agentic RAG Router")
st.caption("Routes each question to SQL · Docs (RAG) · Web — and shows what fired.")

with st.sidebar:
    st.header("Configuration")
    st.write(f"**Router model:** `{ROUTER_MODEL}`")
    st.write(f"**Synthesis model:** `{SYNTHESIS_MODEL}`")
    st.write(f"**Embedding backend:** `{EMBEDDING_BACKEND}`")
    st.write(f"**Web search backend:** `{WEB_SEARCH_BACKEND}`")
    st.divider()
    st.markdown(
        "**Try:**\n"
        "- How many orders are over $100?\n"
        "- What is the refund policy?\n"
        "- What's the latest news on Mars?\n"
        "- What's the refund policy, and how many orders were returned?"
    )

if "history" not in st.session_state:
    st.session_state.history = []


def render_details(result: dict) -> None:
    fired = result["routing"]
    if fired:
        st.markdown("**Routing decision:** " + "  ".join(LABELS.get(t, t) for t in fired))
    else:
        st.markdown("**Routing decision:** _(no tools fired)_")
    for tc in result["tool_calls"]:
        label = LABELS.get(tc["tool"], tc["tool"])
        with st.expander(f"{label} — tool fired", expanded=False):
            st.write("**Input:**", tc["input"])
            res = tc["result"]
            if tc["tool"] == "query_sql" and res.get("ok"):
                st.code(res.get("sql", ""), language="sql")
                st.write(f"Rows returned: {res.get('row_count')}")
                if res.get("rows"):
                    st.dataframe(res["rows"][:50])
            elif tc["tool"] == "search_docs" and res.get("ok"):
                srcs = sorted({c["source"] for c in res["chunks"]})
                st.write("Sources:", srcs)
            elif tc["tool"] == "web_search" and res.get("ok"):
                for r in res["results"]:
                    st.write(f"- [{r['title']}]({r['url']})")
            else:
                st.warning(res.get("error", "tool error"))


# Replay history
for turn in st.session_state.history:
    with st.chat_message("user"):
        st.write(turn["question"])
    with st.chat_message("assistant"):
        render_details(turn["result"])
        st.markdown(turn["result"]["answer"])

if prompt := st.chat_input("Ask a question..."):
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Routing & answering..."):
            result = answer(prompt)
        render_details(result)
        st.markdown(result["answer"])
    st.session_state.history.append({"question": prompt, "result": result})
