import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agentic_rag.db import connect_ro
from agentic_rag.operations import answer


class EvidenceTest(unittest.TestCase):
    def test_read_only_connection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "with # and space.db"
            with closing(sqlite3.connect(path)) as db:
                db.execute("create table states(state text)")
            with closing(connect_ro(path)) as db:
                self.assertEqual(
                    db.execute("select count(*) from states").fetchone()[0], 0
                )
                with self.assertRaises(sqlite3.DatabaseError):
                    db.execute("insert into states values ('XX')")

    def test_mixed_evidence_and_missing_period(self):
        result = answer(
            "How many deliveries were late in SP? Explain the promise rule."
        )
        self.assertEqual(result["value"], 1820)
        self.assertEqual([e["source"] for e in result["evidence"]], ["SP", "promise"])
        self.assertFalse(
            answer("How many deliveries were late in SP yesterday?")["evidence"]
        )
        self.assertFalse(answer("Compare late orders in SP and RJ")["evidence"])

    def test_wrong_visible_number_fails_grading(self):
        from agentic_rag.grading import score
        case = json.loads((ROOT/"eval/operations.jsonl").read_text().splitlines()[0])
        result = answer(case["question"])
        result["answer"] = "SP · late: 999"
        self.assertFalse(score(case,result)["numeric"])
        self.assertFalse(score(case,result)["citations"])
