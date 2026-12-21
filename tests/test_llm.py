import asyncio
import json
from unittest.mock import AsyncMock, MagicMock

import httpx
from google.genai import types

from tma.llm import Call, Observation, Reply
from tma.llm.gemini import Gemini, contents
from tma.llm.ollama import Ollama


def test_ollama(monkeypatch):
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://local/")
    monkeypatch.setenv("OLLAMA_MODEL", "test")

    def respond(request):
        body = json.loads(request.content)
        assert str(request.url) == "http://local/api/chat" and body["model"] == "test"
        assert body["messages"][-1]["tool_name"] == "predict_rul"
        assert body["messages"][-2]["tool_calls"][0]["function"]["arguments"] == {}
        return httpx.Response(
            200,
            json={
                "message": {
                    "content": "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": "search_manual",
                                "arguments": {"query": "oil"},
                            }
                        }
                    ],
                },
                "prompt_eval_count": 10,
                "eval_count": 3,
            },
        )

    model = Ollama(httpx.MockTransport(respond))
    reply = asyncio.run(
        model.generate(
            "system",
            [
                "hello",
                Reply(calls=[Call("predict_rul", {})]),
                Observation("predict_rul", "ok"),
            ],
            [],
        )
    )
    assert reply.calls == [Call("search_manual", {"query": "oil"})]
    assert reply.usage.total_tokens == 13


def test_gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "unused")
    factory = MagicMock()
    monkeypatch.setattr("tma.llm.gemini.genai.Client", factory)
    api = factory.return_value.__enter__.return_value.aio.__aenter__.return_value
    part = types.Part.from_function_call(name="search_manual", args={"query": "oil"})
    part.thought_signature = b"test"
    turn = types.ModelContent(parts=[part])
    api.models.generate_content = AsyncMock(
        return_value=types.GenerateContentResponse(
            candidates=[types.Candidate(content=turn)],
            usage_metadata={"total_token_count": 12},
        )
    )
    reply = asyncio.run(
        Gemini().generate(
            "test",
            ["oil"],
            [
                {
                    "name": "search_manual",
                    "description": "Search",
                    "parameters": {"type": "object"},
                }
            ],
        )
    )
    assert reply.calls == [Call("search_manual", {"query": "oil"})]
    assert reply.usage.total_tokens == 12
    turns = contents(["oil", reply, Observation("search_manual", "data")])
    assert turns[1].parts[0].thought_signature == b"test"
    assert turns[2].role == "user"
    assert turns[2].parts[0].function_response.response == {"data": "data"}
