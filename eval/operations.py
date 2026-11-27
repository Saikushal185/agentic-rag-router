import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agentic_rag.grading import score
from agentic_rag.operations import answer, keyword, live


def evaluate(cases, router):
    rows = []
    for c in cases:
        start = perf_counter()
        r = answer(c["question"], router(c["question"]))
        checks=score(c,r)
        rows.append(
            dict(
                id=c["id"],
                question=c["question"],
                checks=checks,
                output=r,
                ms=round((perf_counter() - start) * 1000, 3),
            )
        )
    for k in ("routing", "numeric", "citations", "abstention"):
        applicable = [r["checks"][k] for r in rows if k in r["checks"]]
        print(k, sum(applicable), "/", len(applicable))
    print("Mean end-to-end ms", round(sum(r["ms"] for r in rows) / len(rows), 3))
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("router", choices=["baseline", "frozen", "llm"])
    p.add_argument("split", choices=["development", "heldout"])
    args = p.parse_args()
    cases = [
        json.loads(s) for s in (ROOT / "eval/operations.jsonl").read_text().splitlines()
    ]
    assert len({c["question"] for c in cases}) == 60
    assert Counter((c["split"], c["route"]) for c in cases) == {
        (s, r): n
        for s, n in [("development", 10), ("heldout", 5)]
        for r in ["sql", "docs", "mixed", "abstain"]
    }
    rows = evaluate(
        [c for c in cases if c["split"] == args.split],
        {"baseline": lambda q: keyword(q, False), "frozen": keyword, "llm": live}[
            args.router
        ],
    )
    (ROOT / "eval" / f"{args.router}-{args.split}.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
