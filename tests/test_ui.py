import httpx
from streamlit.testing.v1 import AppTest

from tma.ui import app


def test_demo(monkeypatch):
    calls = []
    pending = [
        {
            "id": 42,
            "engine_id": "FD001-001",
            "task": "Check oil",
            "justification": "Test",
            "priority": "low",
        }
    ]

    def api(method, url, **kwargs):
        calls.append(url)
        if url.endswith("/fleet"):
            data = [
                {"engine_id": f"FD001-{i:03}", "rul": i, "std": 1.0}
                for i in range(100, 0, -1)
            ]
        elif url.endswith("/approve"):
            pending.clear()
            data = {"status": "approved"}
        elif url.endswith("/chat"):
            data = {
                "answer": "OK",
                "conversation_id": "abc",
                "citations": [],
                "tool_calls": [],
                "guardrail_events": [],
            }
        else:
            data = pending
        return httpx.Response(200, json=data, request=httpx.Request(method, url))

    monkeypatch.setenv("TMA_API_URL", "http://demo.test")
    monkeypatch.setattr(httpx, "request", api)
    monkeypatch.setattr(httpx, "get", lambda url, **kw: api("GET", url, **kw))
    ui = AppTest.from_file(app.__file__, default_timeout=15).run()
    assert not ui.exception
    assert ui.dataframe[0].value.rul.tolist() == list(range(1, 101))
    ui.chat_input[0].set_value("Check engine").run()
    assert not ui.exception and len(ui.chat_message) == 2
    ui.button(key="approve-42").click().run()
    assert not ui.exception and ui.success[0].value == "Order #42 approved."
    assert calls.count("http://demo.test/fleet") == 1
