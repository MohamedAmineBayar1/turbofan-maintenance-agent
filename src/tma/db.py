"""SQLite storage. Run with python -m tma.db to seed synthetic examples."""

import random
import sqlite3
from contextlib import closing
from pathlib import Path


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
        for unit in range(1, 11):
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


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    with closing(connect("data/fleet.db")) as connection:
        seed(connection)
    print("Seeded synthetic maintenance history in data/fleet.db")
