"""Run the router over the eval set and report routing accuracy.

Routing is scored on the SET of tools fired vs the expected set:
- exact: fired set == expected set
- covered: expected set is a subset of fired set (right sources, maybe extra)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentic_rag.router import answer  # noqa: E402

TESTSET = Path(__file__).resolve().parent / "testset.jsonl"


def main() -> None:
    rows = [json.loads(l) for l in TESTSET.read_text().splitlines() if l.strip()]
    exact = covered = 0
    print(f"Running {len(rows)} routing cases...\n")
    for i, row in enumerate(rows, 1):
        q, expected = row["question"], set(row["expected"])
        try:
            result = answer(q)
            fired = set(result["routing"])
        except Exception as e:  # noqa: BLE001
            print(f"{i:2}. ERROR  {q[:60]!r}: {e}")
            continue
        is_exact = fired == expected
        is_covered = expected.issubset(fired)
        exact += is_exact
        covered += is_covered
        mark = "OK " if is_exact else ("~  " if is_covered else "XX ")
        print(f"{i:2}. {mark} expected={sorted(expected)} fired={sorted(fired)}  | {q[:55]}")

    n = len(rows)
    print("\n--- Routing accuracy ---")
    print(f"Exact match : {exact}/{n} = {exact / n:.0%}")
    print(f"Covered     : {covered}/{n} = {covered / n:.0%}")


if __name__ == "__main__":
    main()
