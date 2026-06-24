"""SQL tool: NL question -> safe parameterized SELECT -> execute -> summarize."""
from __future__ import annotations

import json

import anthropic

from ..config import ROUTER_MODEL, SQL_ROW_LIMIT, require_api_key
from ..db import run_select, schema_text
from ..safety import UnsafeSQLError, ensure_limit, validate_select

_SQL_SCHEMA = {
    "type": "object",
    "properties": {
        "sql": {
            "type": "string",
            "description": "A single read-only SQLite SELECT (or WITH) statement. "
            "Use :named placeholders for any literal values.",
        },
        "params": {
            "type": "object",
            "description": "Mapping of placeholder name -> value. Empty object if none.",
            "additionalProperties": {"type": ["string", "number", "boolean"]},
        },
        "rationale": {
            "type": "string",
            "description": "One sentence on what the query computes.",
        },
    },
    "required": ["sql", "params", "rationale"],
    "additionalProperties": False,
}

_SYS = (
    "You translate a user's question into ONE read-only SQLite SELECT query "
    "against the given schema. Rules: SELECT/WITH only; never modify data; use "
    "named placeholders (:name) for literals; prefer explicit column lists; add "
    "sensible ORDER BY for 'top/most' questions. Today is the current date; use "
    "date(...) functions for relative ranges. Return only the structured fields."
)


def _generate_sql(client: anthropic.Anthropic, question: str) -> dict:
    schema = schema_text()
    resp = client.messages.create(
        model=ROUTER_MODEL,
        max_tokens=1000,
        system=_SYS,
        output_config={"format": {"type": "json_schema", "schema": _SQL_SCHEMA}},
        messages=[
            {
                "role": "user",
                "content": f"Schema:\n{schema}\n\nQuestion: {question}",
            }
        ],
    )
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text)


def query_sql(question: str) -> dict:
    """Run the full NL->SQL->result pipeline. Returns a result dict.

    Keys: ok, sql, params, rationale, rows, row_count, error (if any).
    """
    client = anthropic.Anthropic(api_key=require_api_key())
    try:
        plan = _generate_sql(client, question)
    except Exception as e:  # noqa: BLE001 - surface generation failures to model
        return {"ok": False, "error": f"Failed to generate SQL: {e}"}

    raw_sql = plan.get("sql", "")
    params = plan.get("params", {}) or {}

    try:
        safe_sql = validate_select(raw_sql)
        safe_sql = ensure_limit(safe_sql, SQL_ROW_LIMIT)
        rows = run_select(safe_sql, params)
    except UnsafeSQLError as e:
        return {"ok": False, "sql": raw_sql, "params": params,
                "error": f"Rejected unsafe SQL: {e}"}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "sql": raw_sql, "params": params,
                "error": f"SQL execution error: {e}"}

    return {
        "ok": True,
        "sql": safe_sql,
        "params": params,
        "rationale": plan.get("rationale", ""),
        "rows": rows,
        "row_count": len(rows),
    }


def summarize_result(result: dict) -> str:
    """Compact, model-readable string of the SQL result for tool_result."""
    if not result.get("ok"):
        return f"SQL tool error: {result.get('error', 'unknown error')}"
    rows = result["rows"]
    preview = rows[:20]
    return (
        f"Executed SQL: {result['sql']}\n"
        f"Params: {json.dumps(result['params'])}\n"
        f"Rows returned: {result['row_count']}\n"
        f"Data (up to 20 rows): {json.dumps(preview, default=str)}"
    )
