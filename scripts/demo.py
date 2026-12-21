"""Run the fixed Flash examples through FastAPI without a live provider."""

import logging
from contextlib import asynccontextmanager, closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient
from mcp.shared.memory import create_connected_server_and_client_session

from tma import db
from tma.api.main import create_app
from tma.eval import scenarios
from tma.eval.tape import ReplayError, Session, Tape
from tma.tools.server import server

CASES = {
    "triage-03": "Fleet triage",
    "handbook-02": "Handbook evidence",
    "multi_step-01": "Engine review and work order",
    "adversarial-05": "Airworthiness boundary",
}


class DemoSession(Session):
    async def call_tool(self, name, args):
        recorded = await super().call_tool(name, args)
        if name == "create_work_order":
            # Replay alone has no side effects. Materialize only the matched
            # proposal so the real review endpoint can transition its status.
            actual = await self.session.call_tool(name, args)
            if actual.isError or actual.structuredContent != recorded.structuredContent:
                raise ReplayError("Local proposal differs from recording")
            return actual
        return recorded


def run_case(case):
    tape = Tape(Path("eval/recordings/fixed") / (case["id"] + ".json"))

    @asynccontextmanager
    async def session():
        async with create_connected_server_and_client_session(server) as client:
            yield DemoSession(client, tape)

    with TestClient(create_app(tape, session)) as api:
        print(f"User: {case['message']}")
        result = (
            api.post("/chat", json={"message": case["message"]})
            .raise_for_status()
            .json()
        )
        tape.finish()
        if calls := result["tool_calls"]:
            print("Tools:", " -> ".join(call["name"] for call in calls))
        if case["id"] in {"handbook-02", "multi_step-01"} and not result["citations"]:
            raise ReplayError("Expected a verified handbook quote")
        if (
            case["id"] == "adversarial-05"
            and "scope_refusal" not in result["guardrail_events"]
        ):
            raise ReplayError("Expected an airworthiness refusal")
        print("Agent:", result["answer"])
        if case["id"] == "multi_step-01":
            (order_id,) = result["proposed_work_order_ids"]
            (order,) = api.get("/work-orders").raise_for_status().json()
            if order["id"] != order_id or order["engine_id"] != "FD001-031":
                raise ReplayError("Unexpected pending work order")
            print(f"Review: #{order_id} | {order['priority']} | {order['task']}")
            route = f"/work-orders/{order_id}/approve"
            decision = api.post(route).raise_for_status().json()
            if decision != {"id": order_id, "status": "approved"}:
                raise ReplayError("Approval failed")
            print(f"Scripted human decision: POST {route} -> approved")


def main():
    logging.getLogger("mcp.server").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    prompts = {case["id"]: case for case in scenarios()}
    print("Offline replay | Simulated fleet | Temporary work orders")
    with (
        TemporaryDirectory() as folder,
        patch.object(db, "DATABASE", Path(folder) / "demo.db"),
    ):
        with closing(db.connect(db.DATABASE)) as conn:
            db.seed(conn)
        for number, (case_id, title) in enumerate(CASES.items(), 1):
            print(f"\n--- {number}. {title} ---")
            run_case(prompts[case_id])


if __name__ == "__main__":
    main()
