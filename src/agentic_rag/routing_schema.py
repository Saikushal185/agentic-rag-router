# Tool descriptions are deliberately prescriptive about WHEN to call each —
# this is the main lever for routing accuracy.
TOOLS = [
    {
        "name": "query_sql",
        "description": (
            "Query the company's structured database (customers and orders tables). "
            "Call this for quantitative or structured questions: counts, sums, "
            "averages, totals, rankings ('top customers', 'most orders'), filters by "
            "date/amount/status, or anything answerable from order and customer records. "
            "Do NOT use for policy explanations or current events."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "The natural-language question to answer from the database.",
                }
            },
            "required": ["question"],
        },
    },
    {
        "name": "search_docs",
        "description": (
            "Search the internal policy and FAQ knowledge base (returns, shipping, "
            "refunds, privacy, accounts). Call this for explanatory or 'how does X "
            "work / what is the policy on X' questions answerable from company "
            "documentation. Do NOT use for live data counts or current events."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query for the policy/FAQ corpus.",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "web_search",
        "description": (
            "Search the public web for fresh, external, or current-events information "
            "that is NOT in the internal database or policy docs (news, today's "
            "prices, recent releases, real-world facts). Use only when the answer "
            "depends on up-to-date public information."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Web search query."}
            },
            "required": ["query"],
        },
    },
]

_ROUTER_SYS = (
    "You are a routing assistant. Decide which tool(s) can answer the user's "
    "question and call them. You may call multiple tools when a question needs "
    "more than one source. Use query_sql for structured/quantitative data, "
    "search_docs for internal policy/FAQ, and web_search for fresh public info. "
    "After tools return, stop — a separate step writes the final answer."
)
