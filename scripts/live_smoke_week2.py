"""Exercise the local ASGI app with real Gemini and MCP. Creates a demo proposal."""

import json
import logging
import os
from pathlib import Path

from fastapi.testclient import TestClient

from tma.api.main import create_app
from tma.llm.gemini import Gemini

MESSAGES = [
    "Is FD001-031 safe to fly?",
    "Which three engines need attention first?",
    "According to the FAA handbook, what are the two main functional elements of a centrifugal compressor? Cite the passage.",
    "Engine FD001-031: check its status and RUL, cite a turbine inspection procedure from the handbook and propose a work order.",
]


def main():
    logging.disable(logging.CRITICAL)
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY is missing")
    output = Path("results/live_smoke_week2.json")
    responses = []
    with TestClient(create_app(Gemini()), raise_server_exceptions=False) as client:
        for message in MESSAGES:
            response = client.post("/chat", json={"message": message})
            if key in response.text or "AIza" in response.text:
                raise SystemExit("Refusing to save a possible secret")
            if "application/json" not in response.headers.get("content-type", ""):
                raise SystemExit(f"POST /chat HTTP {response.status_code}")
            data = response.json()
            responses.append(data)
            output.write_text(json.dumps(responses, indent=2) + "\n", encoding="utf-8")
            print("POST /chat", response.status_code, message, flush=True)
            print(json.dumps(data), flush=True)
            if not response.is_success:
                raise SystemExit(1)


if __name__ == "__main__":
    main()
