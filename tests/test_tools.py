import asyncio
import json
from contextlib import closing

import pandas as pd
import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from tma import db, tools
from tma.tools.server import server

ENGINE = "FD001-001"
ORDER = {
    "engine_id": ENGINE,
    "task": "Inspect",
    "priority": "high",
    "justification": "Review reading",
}


@pytest.fixture
def fleet(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE", tmp_path / "fleet.db")

    def readings(subset, split):
        assert subset == "FD001"
        rows = []
        for cycle in range(1, 32):
            row = dict.fromkeys(tools.SENSORS, 5.0)
            row.update(unit=1, cycle=cycle, sensor_1=cycle % 2)
            if cycle == 31:
                row["sensor_1"] = 1000 if split == "train" else 9
                row["sensor_2"] = 8
            rows.append(row)
        return pd.DataFrame(rows)

    monkeypatch.setattr(tools.cmapss, "readings", readings)
    with closing(db.connect(db.DATABASE)) as conn:
        db.seed(conn)
        assert conn.execute("SELECT count(*) FROM engines").fetchone()[0] == 100
        yield conn


def test_telemetry_and_reads(fleet, monkeypatch):
    status = tools.get_engine_status(ENGINE)
    assert status["cycle"] == 31
    assert {s for s, v in status["anomaly_flags"].items() if v} == {
        "sensor_1",
        "sensor_2",
    }
    assert tools.get_sensor_history(ENGINE, ["sensor_1"], 2) == [
        {"cycle": 30, "sensor_1": 0},
        {"cycle": 31, "sensor_1": 9},
    ]
    records = tools.get_maintenance_history(ENGINE)
    assert records and all(
        r["source"] == "synthetic" and r["cycle"] <= 31 for r in records
    )
    monkeypatch.setattr(
        tools.rul, "predict", lambda n: {"rul": n, "std": 0.5, "model": "fake"}
    )
    monkeypatch.setattr(tools.manual, "search", lambda q: [{"text": q}])
    assert tools.predict_rul("FD001-100")["rul"] == 100
    assert tools.search_manual("oil") == [{"text": "oil"}]
    rows = fleet.execute(
        "SELECT action, arguments, result FROM audit_log ORDER BY id"
    ).fetchall()
    assert len(rows) == 5
    assert json.loads(rows[0][2]) == status
    assert json.loads(rows[-1][1]) == {"query": "oil"}


def test_validation(fleet):
    for sensors, cycles in [
        (["bogus"], 1),
        ([], 30),
        (["sensor_1"], 0),
        (["sensor_1"], 501),
        (["sensor_1"], True),
    ]:
        with pytest.raises(ValueError):
            tools.get_sensor_history(ENGINE, sensors, cycles)
    for invalid in [
        {"priority": "urgent"},
        {"task": " "},
        {"justification": ""},
        {"engine_id": "FD001-101"},
    ]:
        with pytest.raises(ValueError):
            tools.create_work_order(**(ORDER | invalid))
    with pytest.raises(ValueError):
        tools.search_manual(" ")
    rows = fleet.execute("SELECT result FROM audit_log").fetchall()
    assert len(rows) == 10 and all("error" in json.loads(r[0]) for r in rows)
    assert not fleet.execute("SELECT * FROM work_orders").fetchall()


def test_reviews(fleet):
    first = tools.create_work_order(**ORDER)
    second = tools.create_work_order(**ORDER)
    assert db.approve_work_order(first)["status"] == "approved"
    assert db.reject_work_order(second)["status"] == "rejected"
    with pytest.raises(ValueError):
        db.reject_work_order(first)
    with pytest.raises(ValueError):
        db.approve_work_order(second)
    rows = fleet.execute(
        "SELECT action, work_order_id FROM audit_log ORDER BY id"
    ).fetchall()
    assert len(rows) == 6
    assert rows[2:4] == [("approve_work_order", first), ("reject_work_order", second)]


def test_mcp(fleet):
    async def exercise():
        async with create_connected_server_and_client_session(server) as client:
            listed = (await client.list_tools()).tools
            assert len(listed) == 6
            assert {t.name for t in listed} == {
                "get_engine_status",
                "get_sensor_history",
                "predict_rul",
                "search_manual",
                "get_maintenance_history",
                "create_work_order",
            }
            result = await client.call_tool("get_engine_status", {"engine_id": ENGINE})
            assert not result.isError and result.structuredContent["cycle"] == 31
            order = await client.call_tool("create_work_order", ORDER)
            assert not order.isError
            invalid = await client.call_tool(
                "get_engine_status", {"engine_id": "missing"}
            )
            assert invalid.isError
            malformed = await client.call_tool(
                "create_work_order", {"engine_id": ENGINE}
            )
            assert malformed.isError

    asyncio.run(exercise())
    assert fleet.execute("SELECT status FROM work_orders").fetchall() == [("proposed",)]
    logs = fleet.execute("SELECT result FROM audit_log ORDER BY id").fetchall()
    assert len(logs) == 4
    assert all("error" in json.loads(r[0]) for r in logs[2:])
