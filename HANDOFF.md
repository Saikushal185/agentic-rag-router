# Operations evidence and evaluation

The bundled CSV contains the 27 state rows from Project 1's Olist mart. To refresh, run this inside a DuckDB connection to that warehouse, then copy the resulting CSV to this repository's data directory and run the SQLite builder.

```sql
COPY (SELECT customer_state,eligible,late FROM delivery_by_state ORDER BY customer_state)
TO 'delivery_states.csv' (HEADER, FORMAT CSV);
```

The fixed downstream pipeline selects a parameterized aggregate query and retrieves a named metric/policy passage. It formats the executed result directly. The live comparison reuses the existing Anthropic tool schema, model setting and routing prompt, restricted to SQL and docs with a scope instruction. Only the question enters the routing request. Tool outputs and passages stay local. The original Chroma/model chat remains available as a separate workspace.

## Evaluation

Local commit 8a91a95 records the 60 questions, references, split and numeric targets before implementation. Ten development and five held-out rows per category. The split is question-disjoint and shares question templates and the three documents. These scores characterize a narrow interface. State samples, paraphrases and expected answers were authored together; an independent, newly authored set would test broader generalization.

| Router / split | Route | Numeric | Citation support | Clarify or abstain |
|---|---:|---:|---:|---:|
| Simple keyword / development | 32/40 | 20/20 | 22/30 | 10/10 |
| Refined keyword / development | 40/40 | 20/20 | 30/30 | 10/10 |
| Simple keyword / held out | 12/20 | 10/10 | 7/15 | 5/5 |
| Refined keyword / held out | 20/20 | 10/10 | 15/15 | 5/5 |
| Live Anthropic / both | Pending | Pending | Pending | Pending |

On development questions the simple router missed policy references such as “weekly exception summary” when “policy” was absent. The refinement recognizes passage-specific terms. Downstream answering stays fixed. Skipping the document part of a mixed request can still earn numeric credit but fails citation support. Source identifiers, full passages, numeric tolerance (0.005), and the answer are available in each JSON trace. Baseline and refined use identical inputs. No response cache or paid model calls. After the first held-out scoring pass, presentation work distinguished clarification from refusal and a guard declined multi-state comparisons. Repeated scores are regression checks; the held-out set is now consumed.

The matcher supports all-period state counts, rates and three document topics. Novel wording and complex multi-clause questions can elude the scope guard. Avoid interpreting a successful matched passage as arbitrary claim verification.

## Demonstration

Submit each prompt below and expand **Evaluator decision**. Open eval/frozen-development.json for saved outputs.

| Question | Answer and evidence |
|---|---|
| How many deliveries were late in SP? | 1,820; executed parameterized query and SP binding |
| What is the escalation policy? | Weekly state exception summary to the regional operations lead; demo escalation passage |
| How many deliveries were late in SP? How is the promise defined? | Both the count and the calendar-date passage |
| Which carrier caused the delays? | Insufficient evidence; no citation or numeric claim |

## Technical references

- [Anthropic tool evaluation notebook](https://github.com/anthropics/anthropic-cookbook/blob/main/tool_evaluation/tool_evaluation.ipynb), reference implementation for evaluating tool choice against task labels. Used for routing comparison; local scoring needs no API.
- [CPython SQLite reference implementation](https://github.com/python/cpython/blob/main/Lib/test/test_sqlite3/test_hooks.py), reference for authorization hooks. SQLite read-only URI, query-only mode and an operation allowlist enforce the export boundary. The CSV builder writes a fresh validated database before replacing the old one.

## Interview walkthrough

I wanted to know if the router could earn trust on a count, a policy question and a question the evidence cannot answer. I froze 60 cases, then separated routing from deterministic evidence retrieval. A routing error could still produce the right number while omitting policy evidence, so I scored those separately. On the 20 held-out prompts the refined local router supported all 15 answerable responses and declined all five unsupported ones. This is a template-heavy benchmark. I would require a fresh question set and an authorized live comparison before selecting a production router.

## Resume

- Built an evaluated operations copilot backed by 27 read-only Olist state aggregates, with executed SQL, bound parameters and supporting passages visible in Streamlit.
- Authored a 60-question benchmark and improved locally measured held-out routing from 12/20 to 20/20 using passage-specific routing terms; scored numerical and citation support independently.


## Design and review record

The installed registry and GitHub were searched for unlsop, Unslop and Better UI. The original spelling yielded no matching repository. Unslop also refers to prose-cleaning tools and a profile generator. Better UI has upstream and vendored copies. Used the instructions directly from Damir Sokolovsky's UI-specific [Unslop skill](https://github.com/heydamir/unslop/blob/main/skills/unslop/SKILL.md) and Jakub Krehel's [Better UI skill](https://github.com/jakubkrehel/skills/blob/main/skills/better-ui/SKILL.md). Both are installable agent skills; neither required running an installer here.

Browser checks used Edge at 1366 × 950 and 390 × 844. The final captured states fit the viewport width. Tab traversal was exercised, and axe-core's text color-contrast rule reported zero violations on those states. Canvas chart labels were inspected visually; axe does not certify those labels. These checks cover the default theme. Screenshots are in reports/desktop.png and reports/mobile.png.

**CodeRabbit review pending.** Free hosted review of the unpublished diffs was authorized. Neither CodeRabbit CLI nor its VS Code extension was installed, and winget returned no package. Automatic approval review rejected the command to download the official Windows PowerShell installer for inspection with the reason “blocked by policy.” No project diff was submitted and there are no CodeRabbit findings. Local test, browser and manual findings are identified separately. [Official Windows installation and authentication](https://docs.coderabbit.ai/cli/windows).

The default evidence workspace places the executed SQL and retrieved passage directly after the answer. Tested numeric, document, mixed, ambiguous and no-evidence prompts, tab navigation and scoped messages for an empty question or missing database. A browser scan found low-contrast SQL keywords; neutral code text passed the rescan. Three regression tests passed, including read-only SQLite enforcement and an incorrect rendered number failing the grader. Final uncached mean end-to-end latencies in milliseconds were 1.026/0.928 for baseline/refined development and 0.851/1.386 for held-out. Only local keyword measurements are reported. JSON traces contain individual durations and evidence. Paid LLM comparison and cost remain pending.

## Verified change scope

Base commit `b93d08b40f257dd7437089420c161ec472332ae0`. Local commands exercised: `python scripts/build_operations.py; python eval/operations.py {baseline,frozen} {development,heldout} (all four combinations); python -m unittest discover -s eval -p test_operations.py; streamlit run app.py`.

- `.gitignore`
- `HANDOFF.md`
- `README.md`
- `app.py`
- `data/delivery_states.csv`
- `data/operations_passages.json`
- `eval/baseline-development.json`
- `eval/baseline-heldout.json`
- `eval/frozen-development.json`
- `eval/frozen-heldout.json`
- `eval/operations.jsonl`
- `eval/operations.py`
- `eval/test_operations.py`
- `operations_ui.py`
- `reports/desktop.png`
- `reports/mobile.png`
- `requirements-operations.txt`
- `scripts/build_operations.py`
- `src/agentic_rag/db.py`
- `src/agentic_rag/grading.py`
- `src/agentic_rag/operations.py`
- `src/agentic_rag/router.py`
- `src/agentic_rag/routing_schema.py`
