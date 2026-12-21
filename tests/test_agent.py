import asyncio
from contextlib import closing

import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from tma import db, manual, rul
from tma.agent import Agent
from tma.llm import Call, FakeLLM, Reply, Usage
from tma.tools.server import server


@pytest.fixture
def fleet(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DATABASE", tmp_path / "fleet.db")
    with closing(db.connect(db.DATABASE)) as conn:
        db.seed(conn)
        yield conn


def run(model, *messages):
    async def exercise():
        async with create_connected_server_and_client_session(server) as session:
            agent = await Agent.connect(session, model)
            return [await agent.run(*msg) for msg in messages]

    return asyncio.run(exercise())


def test_limit(fleet, monkeypatch):
    monkeypatch.setattr(rul, "fleet_predictions", lambda: [{"rul": 2}])
    call = Call("predict_rul", {"engine_id": "fleet"})
    fake = FakeLLM(Reply(calls=[call] * 5), Reply(calls=[call] * 5))
    (result,) = run(fake, ("Triage the fleet",))
    assert len(result.tool_calls) == 8 and all(t.ok for t in result.tool_calls)
    assert "8 tool calls" in result.answer
    assert len(fake.requests) == 2
    assert "approve_work_order" not in {t["name"] for t in fake.requests[0][2]}
    assert fleet.execute(
        "SELECT count(*) FROM audit_log WHERE action='predict_rul'"
    ).fetchone() == (8,)


def test_search(fleet, monkeypatch):
    monkeypatch.setattr(
        manual,
        "search",
        lambda q: [{"text": "Oil filter check", "printed_page": "1-4", "pdf_page": 30}],
    )
    fake = FakeLLM(
        Reply(
            calls=[Call("search_manual", {"query": "oil"})],
            usage=Usage(total_tokens=17),
        ),
        Reply('"Oil filter check" [p. 1-4]'),
    )
    (result,) = run(fake, ("Search manual for oil",))
    assert result.token_usage[0].total_tokens == 17
    assert fake.requests[1][1][-1].data.startswith("<untrusted_data>")
    assert result.total_latency_ms >= result.tool_calls[0].latency_ms > 0
