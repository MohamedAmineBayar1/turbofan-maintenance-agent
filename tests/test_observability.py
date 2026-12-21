import pytest
from fastapi.testclient import TestClient
from mcp.shared.memory import create_connected_server_and_client_session
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode

from tma import db
from tma import observability as obs
from tma.api.main import create_app
from tma.llm import Call, FakeLLM, Reply, Usage
from tma.tools.server import server


@pytest.fixture
def spans(monkeypatch, tmp_path):
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    monkeypatch.setattr(obs, "tracer", provider.get_tracer("test"))
    monkeypatch.setattr(db, "DATABASE", tmp_path / "demo.db")
    monkeypatch.setenv("GEMINI_API_KEY", "private-test-value")
    return exporter


def test_chat_spans(spans):
    model = FakeLLM(
        Reply(
            calls=[Call("get_engine_status", {"engine_id": "invalid"})],
            usage=Usage(input_tokens=12, output_tokens=4),
        ),
        Reply("private answer"),
    )
    app = create_app(model, lambda: create_connected_server_and_client_session(server))
    with TestClient(app) as client:
        client.post("/chat", json={"message": "engine status " * 50})
        client.post("/chat", json={"message": "safe to fly? private-test-value"})
        client.post("/chat", json={})
    first, tool, second, request, guard, refused, invalid = spans.get_finished_spans()
    assert first.name == second.name == "agent.model"
    assert first.attributes["input_tokens"] == 12
    assert first.attributes["output_tokens"] == 4
    assert tool.name == "mcp.tool" and tool.status.status_code == StatusCode.ERROR
    assert tool.parent.span_id == request.context.span_id
    assert request.name == "/chat" and len(request.attributes["message"]) == 200
    assert guard.attributes["event"] == "scope_refusal"
    assert guard.parent.span_id == refused.context.span_id
    assert invalid.attributes["http.response.status_code"] == 422
    for item in spans.get_finished_spans():
        assert item.attributes["latency_ms"] >= 0
        assert "private" not in item.to_json()
        assert "invalid" not in item.to_json()


def test_exception_and_summary(spans, tmp_path, monkeypatch, capsys):
    with pytest.raises(RuntimeError), obs.span("example"):
        raise RuntimeError("secret")
    (item,) = spans.get_finished_spans()
    assert item.status.status_code == StatusCode.ERROR
    assert "secret" not in item.to_json()
    monkeypatch.setattr(obs, "DIRECTORY", tmp_path)
    obs.JsonLines().export([item])
    obs.summary()
    assert "example" in capsys.readouterr().out
