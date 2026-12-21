"""A bounded LangGraph loop over a live MCP session."""

import json
import sys
from collections import OrderedDict
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from langgraph.graph import END, START, StateGraph
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel, Field

from tma.guardrails import REFERENCE, Citation, record, refusal, requested_order, verify
from tma.llm import LLM, Message, Observation, Reply, Usage
from tma.observability import call_tool, span

SYSTEM = (Path(__file__).parent / "prompts/system_v1.md").read_text(encoding="utf-8")
LIMIT = 8
ALLOWED = {
    "get_engine_status",
    "get_sensor_history",
    "predict_rul",
    "search_manual",
    "get_maintenance_history",
    "create_work_order",
}


class ToolTrace(BaseModel):
    name: str
    args: dict
    ok: bool
    error: str | None
    latency_ms: float


class Result(BaseModel):
    conversation_id: str
    answer: str = ""
    citations: list[Citation] = Field(default_factory=list)
    tool_calls: list[ToolTrace] = Field(default_factory=list)
    proposed_work_order_ids: list[int] = Field(default_factory=list)
    guardrail_events: list[str] = Field(default_factory=list)
    token_usage: list[Usage] = Field(default_factory=list)
    total_latency_ms: float = 0


@dataclass
class Turn:
    message: str
    messages: list[Message]
    chunks: list[dict]
    result: Result


@asynccontextmanager
async def server_session():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "tma.tools.server"],
        env={"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "2"},
    )
    async with stdio_client(params) as streams, ClientSession(*streams) as session:
        await session.initialize()
        yield session


def elapsed(start):
    return round((perf_counter() - start) * 1000, 2)


class Agent:
    def __init__(self, session: ClientSession, llm: LLM, tools: list[dict]):
        self.session = session
        self.llm = llm
        self.tools = tools
        self.history = OrderedDict()
        graph = StateGraph(Turn)
        graph.add_node("model", self._model)
        graph.add_node("tools", self._tools)
        graph.add_edge(START, "model")
        graph.add_conditional_edges(
            "model", lambda t: "tools" if t.messages[-1].calls else END
        )
        graph.add_conditional_edges(
            "tools", lambda t: END if len(t.result.tool_calls) >= LIMIT else "model"
        )
        self.graph = graph.compile()

    @classmethod
    async def connect(cls, session, llm):
        listed = (await session.list_tools()).tools
        return cls(
            session,
            llm,
            [
                {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema,
                }
                for t in listed
                if t.name in ALLOWED
            ],
        )

    async def _generate(self, *args):
        provider = getattr(self.llm, "provider_name", type(self.llm).__name__.lower())
        with span(
            "agent.model", provider=provider, model=getattr(self.llm, "model", provider)
        ) as current:
            reply = await self.llm.generate(*args)
            current.set_attributes(reply.usage.model_dump(exclude_none=True))
            return reply

    async def _model(self, turn: Turn):
        reply = await self._generate(SYSTEM, turn.messages, self.tools)
        turn.result.token_usage.append(reply.usage)
        # One text-only revision for bare handbook references. Never dispatch
        # calls from the revision or retry after a successful write.
        if (
            not reply.calls
            and not turn.result.proposed_work_order_ids
            and any(c.name == "search_manual" and c.ok for c in turn.result.tool_calls)
            and any(m[5] is not None for m in REFERENCE.finditer(reply.text))
        ):
            revision = await self._generate(
                SYSTEM,
                [
                    *turn.messages,
                    reply,
                    (
                        "Revise the answer using only the passages already returned. No tool calls. "
                        "Remove every bare page marker. Cite each supported fact once as "
                        '"short exact quote" [p. printed-label]. Do not combine excerpts.'
                    ),
                ],
                self.tools,
            )
            turn.result.token_usage.append(revision.usage)
            if revision.text.strip() and not revision.calls:
                reply = revision
        if not reply.calls:
            turn.result.answer = reply.text or "The model returned no answer."
        return {"messages": [*turn.messages, reply]}

    async def _tools(self, turn: Turn):
        result = turn.result
        messages = turn.messages.copy()
        for call in messages[-1].calls:
            start = perf_counter()
            error = None
            value = None
            if call.name not in {tool["name"] for tool in self.tools}:
                error = "Tool unavailable"
                record(result, "blocked_tool", name=call.name, args=call.args)
            elif call.name == "create_work_order" and not requested_order(
                turn.message, call.args.get("engine_id")
            ):
                error = (
                    "Proposal blocked. Ask the user for an explicit work order request."
                )
                record(result, "unsolicited_work_order", args=call.args)
            else:
                response = await call_tool(self.session, call.name, call.args)
                if response.isError:
                    error = (
                        getattr(response.content[0], "text", "Tool failed")
                        if response.content
                        else "Tool failed"
                    )
                else:
                    value = response.structuredContent
                    if isinstance(value, dict) and set(value) == {"result"}:
                        value = value["result"]
                    if call.name == "search_manual":
                        turn.chunks.extend(value)
                    elif call.name == "create_work_order":
                        result.proposed_work_order_ids.append(value)
            result.tool_calls.append(
                ToolTrace(
                    name=call.name,
                    args=call.args,
                    ok=error is None,
                    error=error,
                    latency_ms=elapsed(start),
                )
            )
            payload = json.dumps({"error": error} if error else value).replace(
                "<", r"\u003c"
            )
            messages.append(
                Observation(call.name, f"<untrusted_data>{payload}</untrusted_data>")
            )
            if len(result.tool_calls) >= LIMIT:
                record(result, "tool_limit")
                result.answer = (
                    "Stopped at the limit of 8 tool calls. Please narrow your request."
                )
                break
        return {"messages": messages, "chunks": turn.chunks}

    async def run(self, message: str, conversation_id: str | None = None) -> Result:
        start = perf_counter()
        cid = conversation_id or str(uuid4())
        result = Result(conversation_id=cid)
        history, chunks = self.history.get(cid, ([], []))
        if reason := refusal(message, bool(history)):
            result.answer = reason
            record(result, "scope_refusal", message=message)
            result.total_latency_ms = elapsed(start)
            return result
        turn = Turn(message, [*history, message], chunks.copy(), result)
        state = await self.graph.ainvoke(turn)
        verify(result, state["chunks"], message)
        if result.proposed_work_order_ids:
            ids = ", ".join(map(str, result.proposed_work_order_ids))
            result.answer += f"\n\nProposed work order(s) {ids} await human review."
        if "unsolicited_work_order" in result.guardrail_events:
            result.answer += "\n\nAn unsolicited work order request was blocked."
        self.history[cid] = (
            [*history, message, Reply(result.answer)][-12:],
            state["chunks"][-40:],
        )
        self.history.move_to_end(cid)
        if len(self.history) > 100:
            self.history.popitem(last=False)
        result.total_latency_ms = elapsed(start)
        return result
