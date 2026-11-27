import sqlite3
import json
from pathlib import Path
from agentic_rag.grading import score
import streamlit as st
from agentic_rag.operations import answer


def render():
    st.title("Delivery evidence desk")
    st.write("Olist · All purchase months · State aggregates and demo policies")
    q = st.text_input("Operations question", "How many deliveries were late in SP?")
    if st.button("Inspect answer", type="primary"):
        if not q.strip():
            st.info("Enter a state metric or policy question.")
            return
        try:
            result = answer(q)
        except (OSError, ValueError, sqlite3.DatabaseError):
            st.error("Evidence unavailable. Run python scripts/build_operations.py.")
            return
        labels = Path(__file__).parent / "eval/operations.jsonl"
        for line in labels.read_text().splitlines():
            case = json.loads(line)
            if case["question"].casefold() == q.strip().casefold():
                with st.expander("Evaluator decision"):
                    st.write(case["rule"])
                    st.json({"expected_route":case["route"], "expected_numeric":case["value"],
                             "expected_sources":[v for v in (case["source"],case["passage"]) if v],
                             "checks":score(case,result)})
                break
        if not result["evidence"]:
            st.warning(result["answer"])
            return
        st.subheader("Answer")
        st.write(result["answer"])
        for e in result["evidence"]:
            if "sql" in e:
                st.code(e["sql"], language=None)
                st.write("Bound state", e["source"], " · Query result", e["value"])
            else:
                st.write("Supporting passage · " + e["source"])
                st.text(e["passage"])
