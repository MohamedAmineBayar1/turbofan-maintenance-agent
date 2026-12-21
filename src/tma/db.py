"""SQLite storage. Run with python -m tma.db to seed synthetic examples."""

import json
import random
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE = Path("data/fleet.db")


def connect(path: Path | str) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS engines (
            id TEXT PRIMARY KEY NOT NULL
        );
        CREATE TABLE IF NOT EXISTS maintenance_history (
            id INTEGER PRIMARY KEY,
            engine_id TEXT NOT NULL REFERENCES engines(id),
            cycle INTEGER NOT NULL CHECK (cycle > 0),
            task TEXT NOT NULL,
            source TEXT NOT NULL,
            UNIQUE(engine_id, cycle, task, source)
        );
        CREATE TABLE IF NOT EXISTS work_orders (
            id INTEGER PRIMARY KEY,
            engine_id TEXT NOT NULL REFERENCES engines(id),
            task TEXT NOT NULL,
            priority TEXT NOT NULL,
            justification TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'proposed'
                CHECK (status IN ('proposed', 'approved', 'rejected'))
        );
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            action TEXT NOT NULL,
            arguments TEXT NOT NULL,
            result TEXT NOT NULL,
            work_order_id INTEGER REFERENCES work_orders(id)
        );
    """)
    return db


def seed(db: sqlite3.Connection) -> None:
    """Insert reproducible synthetic history for demo engines, once."""
    rng = random.Random(42)
    with db:
        for unit in range(1, 101):
            engine = f"FD001-{unit:03}"
            db.execute("INSERT OR IGNORE INTO engines VALUES (?)", (engine,))
            for cycle in sorted(rng.sample(range(1, 51), 3)):
                task = rng.choice(
                    ["Oil check", "Filter replacement", "Visual inspection"]
                )
                db.execute(
                    """
                    INSERT INTO maintenance_history(engine_id, cycle, task, source)
                    VALUES (?, ?, ?, 'synthetic') ON CONFLICT DO NOTHING
                """,
                    (engine, cycle, task),
                )


def audit(db, action, arguments, result, order_id=None):
    db.execute(
        "INSERT INTO audit_log(action, arguments, result, work_order_id) VALUES (?, ?, ?, ?)",
        (action, json.dumps(arguments, default=str), json.dumps(result), order_id),
    )


def run_audited(action, arguments, operation):
    """Commit each operation and its audit together. Record failures after rollback."""
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(DATABASE)) as db:
        try:
            with db:
                result = operation(db)
                order_id = None
                if action == "create_work_order":
                    order_id = result
                elif action in {"approve_work_order", "reject_work_order"}:
                    order_id = arguments["id"]
                audit(db, action, arguments, result, order_id)
                return result
        except Exception as exc:
            with db:
                audit(db, action, arguments, {"error": str(exc)})
            raise


def _review(order_id: int, status: str):
    def update(db):
        cursor = db.execute(
            "UPDATE work_orders SET status = ? WHERE id = ? AND status = 'proposed'",
            (status, order_id),
        )
        if cursor.rowcount != 1:
            raise ValueError("Work order does not exist or is no longer proposed")
        return {"id": order_id, "status": status}

    action = "approve_work_order" if status == "approved" else "reject_work_order"
    return run_audited(action, {"id": order_id}, update)


def approve_work_order(id: int):
    return _review(id, "approved")


def reject_work_order(id: int):
    return _review(id, "rejected")


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    with closing(connect(DATABASE)) as connection:
        seed(connection)
    print("Seeded synthetic maintenance history in data/fleet.db")
