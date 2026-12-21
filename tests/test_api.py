from contextlib import closing

import pytest
from fastapi.testclient import TestClient
from mcp.shared.memory import create_connected_server_and_client_session

from tma import db, rul
from tma.api.main import create_app
from tma.llm import Call, FakeLLM, Reply
from tma.tools.server import server


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE", tmp_path / "fleet.db")
    with closing(db.connect(db.DATABASE)) as conn:
        db.seed(conn)
    order = Call(
        "create_work_order",
        {
            "engine_id": "FD001-031",
            "task": "Inspect",
            "priority": "high",
            "justification": "Example",
        },
    )
    model = FakeLLM(
        Reply(calls=[order]),
        Reply("Proposed"),
        Reply(calls=[order]),
        Reply("Proposed again"),
    )
    app = create_app(model, lambda: create_connected_server_and_client_session(server))
    with TestClient(app) as client:
        yield client


def test_chat_and_review(client):
    assert client.post("/chat", json={"message": " "}).status_code == 422
    assert client.get("/health").json() == {"status": "ok"}
    assert (
        client.post("/chat", json={"message": "Is it safe to fly?"}).json()[
            "token_usage"
        ]
        == []
    )
    assert client.get("/audit?limit=1").json()[0]["result"]["event"] == "scope_refusal"
    for i in (1, 2):
        response = client.post(
            "/chat",
            json={
                "message": "Propose a work order for FD001-031",
                "conversation_id": "thread",
            },
        )
        assert response.status_code == 200
        assert response.json()["proposed_work_order_ids"] == [i]
        assert response.json()["conversation_id"] == "thread"
    assert len(client.get("/work-orders?status=proposed").json()) == 2
    assert client.post("/work-orders/1/approve").json() == {
        "id": 1,
        "status": "approved",
    }
    assert client.post("/work-orders/2/reject").json() == {
        "id": 2,
        "status": "rejected",
    }
    assert client.get("/work-orders").json() == []
    assert client.get("/work-orders?status=approved").json()[0]["id"] == 1
    assert [r["action"] for r in client.get("/audit?limit=2").json()] == [
        "reject_work_order",
        "approve_work_order",
    ]
    assert client.post("/work-orders/1/reject").status_code == 409
    assert client.get("/audit?limit=-1").status_code == 422


def test_fleet(client, monkeypatch):
    values = [{"engine_id": "FD001-001", "rul": 21.0, "std": 0.2}]
    monkeypatch.setattr(rul, "fleet_predictions", lambda: values)
    assert client.get("/fleet").json() == values
