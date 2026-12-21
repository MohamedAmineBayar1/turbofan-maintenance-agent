import os

import httpx

from . import Call, Observation, ProviderError, Reply, Usage


def message(msg):
    if isinstance(msg, Observation):
        return {"role": "tool", "tool_name": msg.name, "content": msg.data}
    if isinstance(msg, Reply):
        return {
            "role": "assistant",
            "content": msg.text,
            "tool_calls": [
                {"function": {"name": call.name, "arguments": call.args}}
                for call in msg.calls
            ],
        }
    return {"role": "user", "content": msg}


class Ollama:
    def __init__(self, transport=None):
        self.transport = transport

    @property
    def model(self):
        return os.getenv("OLLAMA_MODEL", "llama3.1")

    async def generate(self, system, messages, tools):
        base = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        body = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                *map(message, messages),
            ],
            "tools": [{"type": "function", "function": t} for t in tools],
        }
        try:
            async with httpx.AsyncClient(
                transport=self.transport, timeout=120
            ) as client:
                response = await client.post(base.rstrip("/") + "/api/chat", json=body)
                response.raise_for_status()
                data = response.json()
            msg = data["message"]
            calls = [c["function"] for c in msg.get("tool_calls") or []]
            i, o = data.get("prompt_eval_count"), data.get("eval_count")
            return Reply(
                msg.get("content", ""),
                [Call(c["name"], c["arguments"]) for c in calls],
                Usage(
                    input_tokens=i,
                    output_tokens=o,
                    total_tokens=i + o if i is not None and o is not None else None,
                ),
            )
        except (httpx.HTTPError, KeyError, ValueError, TypeError):
            raise ProviderError("Ollama request failed") from None
