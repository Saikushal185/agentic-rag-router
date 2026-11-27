"""Bounded operations queries. Both routers share execution and answer rendering."""

import json
import re
from contextlib import closing
from pathlib import Path

from .db import connect_ro

DATA = Path(__file__).resolve().parents[2] / "data"
TOPICS = {
    "promise": r"promise|same.day",
    "eligibility": r"eligibility|unfinished|canceled",
    "escalation": r"escalation|weekly exception",
}
FIELDS = {
    "late": "late",
    "eligible": "eligible",
    "rate": "100.0*late/nullif(eligible,0)",
}
DECLINE = "Insufficient evidence. Ask for an all-period state count or rate, a metric definition, or the demo escalation policy."


def components(question):
    q = question.lower()
    topic = next(
        (key for key, pattern in TOPICS.items() if re.search(pattern, q)), None
    )
    region = re.search(r"\bin ([a-z]{2})\b", q)
    metric = next(
        (name for name in ("rate", "eligible", "late") if name in q.split("?")[0]), None
    )
    return region.group(1).upper() if region else None, metric, topic


def keyword(question, improved=True):
    region, metric, topic = components(question)
    numeric = bool(region and metric)
    if not improved:
        topic = (
            topic
            if any(
                word in question.lower()
                for word in ("policy", "promise", "eligibility")
            )
            else None
        )
    if numeric and topic:
        return "mixed"
    return "sql" if numeric else "docs" if topic else "abstain"


def live(question):
    import anthropic
    from .routing_schema import TOOLS, _ROUTER_SYS
    from .config import ROUTER_MODEL

    response = anthropic.Anthropic().messages.create(
        model=ROUTER_MODEL,
        max_tokens=250,
        system=_ROUTER_SYS
        + " For this export use SQL for all-period state counts/rates and docs for definitions or demo escalation. Return no tools for unsupported questions.",
        tools=TOOLS[:2],
        messages=[{"role": "user", "content": question}],
    )
    names = {b.name for b in response.content if b.type == "tool_use"}
    return {
        frozenset(): "abstain",
        frozenset(["query_sql"]): "sql",
        frozenset(["search_docs"]): "docs",
        frozenset(["query_sql", "search_docs"]): "mixed",
    }[frozenset(names)]


def answer(question, route=None):
    route = route or keyword(question)
    result = dict(route=route, answer=DECLINE, evidence=[], value=None)
    region, metric, topic = components(question)
    if question.strip().lower().rstrip("?") in {
        "which one",
        "is it good",
        "what about last month",
    }:
        result["answer"] = (
            "Clarification needed. Which destination state and delivery metric should I check? The export covers all purchase months."
        )
        return result
    if len(re.findall(r"\b[A-Z]{2}\b", question)) > 1:
        return result
    if re.search(
        r"yesterday|tomorrow|last (month|week)|\b20\d\d\b|\b(carrier|driver|cost|seller|why)\b",
        question,
        re.I,
    ):
        return result
    evidence, parts = [], []
    if route in ("sql", "mixed"):
        numeric_clause = question.lower().split("?", 1)[0].strip()
        supported = re.fullmatch(
            r"(?:how many (?:deliveries were late|late (?:orders|deliveries)|eligible (?:orders|deliveries))"
            r"|what (?:is|was) the late rate) in [a-z]{2}", numeric_clause
        )
        if not metric or not region or not supported:
            return result
        sql = f"SELECT {FIELDS[metric]} AS value FROM states WHERE state = ?"
        with closing(connect_ro(DATA / "operations.db")) as db:
            row = db.execute(sql, (region,)).fetchone()
        if row is None or row[0] is None:
            return result
        value = row[0]
        parts.append(
            f"{region} · {metric}: {value:.2f}%"
            if metric == "rate"
            else f"{region} · {metric}: {value:,}"
        )
        evidence.append(dict(source=region, sql=sql, parameters=[region], value=value))
    if route in ("docs", "mixed"):
        if not topic:
            return result
        passage = json.loads((DATA / "operations_passages.json").read_text())[topic]
        evidence.append(dict(source=topic, passage=passage))
        parts.append(passage)
    if parts:
        result.update(
            answer=" ".join(parts),
            value=value if route in ("sql", "mixed") else None,
            evidence=evidence,
        )
    return result
