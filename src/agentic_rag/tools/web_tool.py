"""Web search tool: pluggable backend. Stub by default; real adapter documented.

To wire a real provider (example: Tavily):
  1. pip install tavily-python
  2. set WEB_SEARCH_BACKEND=tavily and TAVILY_API_KEY in .env
  3. the _tavily() adapter below is used automatically.

Any provider works as long as web_search(query) -> {ok, results:[{title,url,snippet}]}.
Alternatively, Anthropic's server-side web_search tool can replace this entirely
(declare {"type": "web_search_20260209", "name": "web_search"} on the router call);
we keep a local function here so the demo is provider-portable and runs offline.
"""
from __future__ import annotations

import os

from ..config import WEB_SEARCH_BACKEND


def _stub(query: str) -> dict:
    return {
        "ok": True,
        "backend": "stub",
        "results": [
            {
                "title": "[STUB] Web search is not configured",
                "url": "https://example.com/configure-web-search",
                "snippet": (
                    f"This is a placeholder result for the query: {query!r}. "
                    "Set WEB_SEARCH_BACKEND=tavily (and TAVILY_API_KEY) in .env to "
                    "fetch live results. The router still correctly chose web search."
                ),
            }
        ],
    }


def _tavily(query: str) -> dict:
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        return {"ok": False, "error": "WEB_SEARCH_BACKEND=tavily requires TAVILY_API_KEY."}
    try:
        from tavily import TavilyClient
    except ImportError:
        return {"ok": False, "error": "pip install tavily-python to use the tavily backend."}

    client = TavilyClient(api_key=key)
    data = client.search(query=query, max_results=5)
    results = [
        {"title": r.get("title", ""), "url": r.get("url", ""),
         "snippet": r.get("content", "")}
        for r in data.get("results", [])
    ]
    return {"ok": True, "backend": "tavily", "results": results}


def web_search(query: str) -> dict:
    """Dispatch to the configured web-search backend."""
    if WEB_SEARCH_BACKEND == "tavily":
        return _tavily(query)
    return _stub(query)


def summarize_result(result: dict) -> str:
    if not result.get("ok"):
        return f"Web tool error: {result.get('error', 'unknown error')}"
    lines = [f"Web search backend: {result.get('backend')}"]
    for r in result["results"]:
        lines.append(f"- {r['title']} ({r['url']})\n  {r['snippet']}")
    return "\n".join(lines)
