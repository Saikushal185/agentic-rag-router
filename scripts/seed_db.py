"""Seed a deterministic synthetic SQLite demo DB (customers + orders)."""
from __future__ import annotations

import random
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentic_rag.config import DB_PATH  # noqa: E402

SEED = 42
N_CUSTOMERS = 50
N_ORDERS = 400
TIERS = ["Standard", "Silver", "Gold"]
STATUSES = ["completed", "shipped", "pending", "cancelled", "returned"]
COUNTRIES = ["US", "CA", "DE", "FR"]


def build() -> None:
    rng = random.Random(SEED)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name        TEXT NOT NULL,
            email       TEXT NOT NULL,
            country     TEXT NOT NULL,
            tier        TEXT NOT NULL,
            signup_date TEXT NOT NULL
        );
        CREATE TABLE orders (
            order_id     INTEGER PRIMARY KEY,
            customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
            order_date   TEXT NOT NULL,
            amount       REAL NOT NULL,
            status       TEXT NOT NULL
        );
        """
    )

    today = date.today()
    for cid in range(1, N_CUSTOMERS + 1):
        signup = today - timedelta(days=rng.randint(30, 1000))
        conn.execute(
            "INSERT INTO customers VALUES (?,?,?,?,?,?)",
            (cid, f"Customer {cid}", f"customer{cid}@example.com",
             rng.choice(COUNTRIES), rng.choice(TIERS), signup.isoformat()),
        )

    for oid in range(1, N_ORDERS + 1):
        cid = rng.randint(1, N_CUSTOMERS)
        odate = today - timedelta(days=rng.randint(0, 365))
        amount = round(rng.uniform(10, 500), 2)
        conn.execute(
            "INSERT INTO orders VALUES (?,?,?,?,?)",
            (oid, cid, odate.isoformat(), amount, rng.choice(STATUSES)),
        )

    conn.commit()
    c = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    o = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    conn.close()
    print(f"Seeded {DB_PATH} with {c} customers and {o} orders.")


if __name__ == "__main__":
    build()
