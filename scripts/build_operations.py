"""Build an aggregate-only SQLite export from the bundled state CSV."""

import csv
import os
import sqlite3
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def build():
    with tempfile.TemporaryDirectory(dir=DATA) as folder:
        stage = Path(folder) / "operations.db"
        db = sqlite3.connect(stage)
        try:
            db.execute(
                "create table states(state text primary key check(length(state)=2), eligible integer not null check(eligible>=0), late integer not null check(late between 0 and eligible))"
            )
            with (DATA / "delivery_states.csv").open(newline="") as f:
                for row in csv.DictReader(f):
                    db.execute(
                        "insert into states values(?,?,?)",
                        (row["customer_state"], int(row["eligible"]), int(row["late"])),
                    )
            db.commit()
        finally:
            db.close()
        os.replace(stage, DATA / "operations.db")


if __name__ == "__main__":
    build()
