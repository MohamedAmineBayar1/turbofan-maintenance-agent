import sqlite3
from contextlib import closing
from pathlib import Path

import pymupdf
import pytest
from fastapi.testclient import TestClient

from tma.api.main import app
from tma.data.cmapss import load, load_rul
from tma.db import connect, seed
from tma.manual.ingest import Chunk, chunks


@pytest.mark.parametrize("subset", ["FD001", "FD002", "FD003", "FD004"])
def test_targets(tmp_path: Path, subset: str) -> None:
    values = "  ".join(map(str, range(24)))
    rows = "".join(
        f"{unit} {cycle}  {values}  \n"
        for unit, cycle in [(2, 1), (1, 1), (1, 131), (2, 3)]
    )
    for split in ("train", "test"):
        (tmp_path / f"{split}_{subset}.txt").write_text(rows)
    (tmp_path / f"RUL_{subset}.txt").write_text("17  \n7  \n")
    train = load(subset, root=tmp_path)
    assert train.shape == (4, 27)
    assert train.setting_3.iloc[0] == 2
    assert train.sensor_21.iloc[0] == 23
    assert train.rul.tolist() == [2, 125, 0, 0]
    assert load_rul(subset, tmp_path).to_dict() == {1: 17, 2: 7}
    assert load(subset, "test", tmp_path).rul.tolist() == [9, 125, 17, 7]


def test_pdf(tmp_path: Path) -> None:
    path = tmp_path / "tiny.pdf"
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((72, 72), "one two three")
        pdf.new_page()
        pdf.new_page().insert_text((72, 72), "four")
        pdf.save(path)
    assert list(chunks(path, 2)) == [
        Chunk(1, "one two"),
        Chunk(1, "three"),
        Chunk(3, "four"),
    ]


def test_seed_and_orders() -> None:
    with closing(connect(":memory:")) as db:
        seed(db)
        query = "SELECT * FROM maintenance_history ORDER BY id"
        rows = db.execute(query).fetchall()
        assert rows and all(row[-1] == "synthetic" for row in rows)
        seed(db)
        assert db.execute(query).fetchall() == rows
        db.execute(
            """INSERT INTO work_orders(engine_id, task, priority, justification)
                    VALUES (?, 'inspect', 'low', 'demo')""",
            (rows[0][1],),
        )
        assert db.execute("SELECT status FROM work_orders").fetchone() == ("proposed",)
        for status in ("approved", "rejected"):
            db.execute("UPDATE work_orders SET status = ?", (status,))
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE work_orders SET status = 'unknown'")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE work_orders SET engine_id = 'missing'")
        assert db.execute("SELECT * FROM audit_log").fetchall() == []


def test_health() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
