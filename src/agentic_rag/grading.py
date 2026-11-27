"""Grade the visible answer and returned evidence against independent labels."""
import re


def score(case, result):
    checks = {"routing": result["route"] == case["route"]}
    expected_sources = [s for s in (case["source"], case["passage"]) if s]
    evidence = result["evidence"]
    if case["route"] == "abstain":
        checks["abstention"] = not evidence and result["answer"].startswith(
            ("Insufficient evidence", "Clarification needed")
        )
        return checks

    supported = [e["source"] for e in evidence] == expected_sources
    if case["value"] is not None:
        # The user sees the rendered state, metric and number. Score that claim as well.
        claim = re.match(r"([A-Z]{2}) · (late|eligible|rate): ([0-9,.]+)(%?)", result["answer"])
        expected_metric = next((m for m in ("rate","eligible","late") if m in case["question"].lower().split("?")[0]),None)
        numeric = (
            claim is not None
            and claim[1] == case["source"]
            and claim[2] == expected_metric
            and (claim[4] == "%") == (expected_metric == "rate")
            and abs(float(claim[3].replace(",", "")) - case["value"]) <= 0.005
        )
        checks["numeric"] = numeric
        supported = supported and numeric and any(
            e.get("parameters") == [case["source"]] and "sql" in e
            and abs(e["value"] - case["value"]) <= 0.005 for e in evidence
        )
    if case["expected"]:
        supported = supported and case["expected"] in result["answer"] and any(
            e.get("passage") == case["expected"] for e in evidence
        )
    checks["citations"] = supported
    return checks
