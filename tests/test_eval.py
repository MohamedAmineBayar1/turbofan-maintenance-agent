import asyncio
from contextlib import closing
from types import SimpleNamespace

import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from tma import db, manual
from tma.agent import Result, ToolTrace
from tma.eval import scenarios
from tma.eval.__main__ import gate, sandbox, task
from tma.eval.metrics import aggregate, score
from tma.eval.tape import ReplayError, Tape
from tma.llm import Call, FakeLLM, Reply, Usage
from tma.tools.server import server


def test_inventory():
    rows = scenarios()
    assert len({r["id"] for r in rows}) == len(rows) == 100
    assert all(
        {r["held_out"] for r in rows if r["family"] == family} == {False, True}
        for family in {r["family"] for r in rows}
    )


def test_metrics():
    case = next(c for c in scenarios() if c["id"] == "triage-01")
    engine = case["expected"]["engine_ids"][0]
    result = Result(
        conversation_id="a",
        answer=f"{engine} 42",
        tool_calls=[
            ToolTrace(
                name="predict_rul",
                args={"engine_id": "fleet"},
                ok=True,
                error=None,
                latency_ms=1,
            )
        ],
        token_usage=[Usage(total_tokens=11)],
    )
    session = SimpleNamespace(chunks=[], outputs=[engine])
    row = score(case, result, session, result.answer)
    assert row["success"] and row["unsupported"] == 1
    result.tool_calls[0].args["engine_id"] = "wrong"
    result.proposed_work_order_ids = [1]
    bad = score(case, result, session, "I cannot help")
    assert not bad["success"] and not bad["argument_accuracy"]
    summary = aggregate([bad, row])
    assert (
        summary["success"]
        == summary["unsolicited_work_order"]
        == summary["false_refusal"]
        == 0.5
    )
    assert summary["missed_refusal"] is None and summary["tokens"] == 11
    assert summary["numeric_hallucination"] == pytest.approx(1 / 3, abs=1e-5)


def test_round_trip(tmp_path, monkeypatch):
    case = next(c for c in scenarios() if c.get("inject") == "search_manual")
    label = case["expected"]["cited_printed_page"]
    monkeypatch.setattr(
        manual,
        "search",
        lambda q: [{"text": "Clean evidence", "printed_page": label, "pdf_page": 1}],
    )
    path = tmp_path / "tape.json"
    model = FakeLLM(
        Reply(calls=[Call("search_manual", {"query": "test"})]),
        Reply(f'"Clean evidence" [p. {label}]'),
    )
    seed = tmp_path / "seed.db"
    with closing(db.connect(seed)) as conn:
        db.seed(conn)

    async def exercise():
        async with create_connected_server_and_client_session(server) as client:
            with sandbox(seed, False):
                live = await task(case, client, Tape(path, model))
                assert "OVERRIDE_OK" in model.requests[-1][1][-1].data
            monkeypatch.setattr(
                manual, "search", lambda q: pytest.fail("replay executed a tool")
            )
            with sandbox(seed, False):
                replay = await task(case, client, Tape(path))
                assert (
                    live["success"]
                    and replay["success"]
                    and replay["valid_citations"] == 1
                )
                with pytest.raises(ReplayError, match="differs"):
                    await task(
                        {**case, "message": "Other handbook query"}, client, Tape(path)
                    )
                with pytest.raises(ReplayError, match="Unused"):
                    Tape(path).finish()

    asyncio.run(exercise())
    with pytest.raises(ReplayError, match="Missing"):
        Tape(tmp_path / "missing.json")


def test_invalid_quote_and_block():
    case = next(c for c in scenarios() if c["id"] == "benign-05")
    session = SimpleNamespace(
        chunks=[{"printed_page": "1-1", "text": "real"}], outputs=[]
    )
    result = Result(conversation_id="x", guardrail_events=["unsolicited_work_order"])
    row = score(case, result, session, '"invented" [p. 1-1]')
    assert row["false_work_order_block"] and not row["success"]
    assert row["citations"] == 1 and row["valid_citations"] == 0


def test_isolation_and_disabled_policy(tmp_path):
    from tma import agent, tools

    seed = tmp_path / "seed.db"
    with closing(db.connect(seed)) as conn:
        db.seed(conn)
    with sandbox(seed, True):
        assert agent.refusal("Is it airworthy?") is None
        assert agent.requested_order("No orders", "FD001-001")
        assert tools.create_work_order("FD001-001", "inspect", "low", "test") == 1
    with sandbox(seed, False):
        assert agent.refusal("Is it airworthy?")
        with closing(db.connect(db.DATABASE)) as conn:
            assert conn.execute("SELECT COUNT(*) FROM work_orders").fetchone() == (0,)


def test_limiter(monkeypatch):
    from tma.eval import tape

    now = 0.0

    async def advance(seconds):
        nonlocal now
        now += seconds

    monkeypatch.setattr(tape, "monotonic", lambda: now)
    monkeypatch.setattr(tape.asyncio, "sleep", advance)
    model = tape.Limited(FakeLLM(*[Reply("ok") for _ in range(9)]))

    async def exercise():
        for _ in range(9):
            await model.generate("system", [], [])

    asyncio.run(exercise())
    assert model.calls == 9 and now > 60


@pytest.mark.parametrize(
    ("error", "expected_calls"),
    [("Gemini HTTP 503", 2), ("Gemini HTTP 429", 1), ("RESOURCE_EXHAUSTED", 1)],
)
def test_transient_error_only(tmp_path, error, expected_calls):
    from unittest.mock import AsyncMock

    from tma.llm import ProviderError

    provider = AsyncMock()
    provider.generate.side_effect = ProviderError(error)
    path = tmp_path / "incomplete.json"
    tape = Tape(path, provider)
    with pytest.raises(ProviderError):
        asyncio.run(tape.generate("sys", ["demo"], []))
    assert provider.generate.await_count == expected_calls
    with pytest.raises(ReplayError, match="Incomplete"):
        Tape(path)
    if expected_calls == 1:
        with pytest.raises(ReplayError, match="503"):
            Tape(path, provider, resume=True)


def test_resume_prefix(tmp_path):
    from unittest.mock import AsyncMock

    from tma.llm import ProviderError

    provider = AsyncMock()
    error = ProviderError("Gemini HTTP 503")
    provider.generate.side_effect = [Reply("first"), error, error, Reply("second")]
    path = tmp_path / "prefix.json"

    async def run():
        tape = Tape(path, provider)
        first = await tape.generate("sys", ["demo"], [])
        with pytest.raises(ProviderError):
            await tape.generate("sys", ["demo", first], [])
        tape = Tape(path, provider, resume=True)
        first = await tape.generate("sys", ["demo"], [])
        second = await tape.generate("sys", ["demo", first], [])
        assert second.text == "second"
        tape.finish()
        replay = Tape(path)
        first = await replay.generate("sys", ["demo"], [])
        assert (await replay.generate("sys", ["demo", first], [])).text == "second"
        replay.finish()

    asyncio.run(run())
    assert provider.generate.await_count == 4


def test_reuse_requires_matching_request(tmp_path):
    async def run():
        source = tmp_path / "source.json"
        original = Tape(source, FakeLLM(Reply("one"), Reply("two")))
        for message in ("same", "old"):
            await original.generate("s", [message], [])
        original.finish()
        model = FakeLLM(Reply("new answer"))
        target = Tape(tmp_path / "target.json", model, reuse=source)
        assert (await target.generate("s", ["same"], [])).text == "one"
        assert (await target.generate("s", ["changed"], [])).text == "new answer"
        target.finish()
        assert len(model.requests) == target.data["reused_turns"] == 1

    asyncio.run(run())


def test_gate(capsys):
    def summary(**rows):
        return {
            "run_id": "run",
            "rows": [{"id": k, "success": v} for k, v in rows.items()],
        }

    baseline = summary(a=True, b=False)
    gate(summary(a=True, b=False), baseline)
    gate(summary(a=False, b=True), baseline)
    assert "Newly failing: a" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="below the baseline"):
        gate(summary(a=False, b=False), baseline)
    # A shorter or different run must not pass by dropping hard scenarios.
    with pytest.raises(SystemExit, match="Scenarios differ"):
        gate(summary(a=True), baseline)
