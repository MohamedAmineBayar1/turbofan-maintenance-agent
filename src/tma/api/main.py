"""Local demo API. Human order review stays outside the model's MCP session."""

import json
import sqlite3
from contextlib import asynccontextmanager, closing
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from opentelemetry.trace import StatusCode, get_current_span
from pydantic import BaseModel, ConfigDict, Field

from tma import db, llm
from tma.agent import Agent, Result, server_session
from tma.observability import call_tool, preview, span


class Chat(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str | None = Field(default=None, min_length=1, max_length=128)


def rows(query, *args):
    db.DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(db.connect(db.DATABASE)) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(query, args)]


def review(operation, order_id):
    try:
        return operation(order_id)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


def create_app(provider=None, session_factory=server_session):
    @asynccontextmanager
    async def lifespan(app):
        async with session_factory() as session:
            app.state.agent = await Agent.connect(session, provider or llm.configured())
            yield

    app = FastAPI(title="Turbofan Maintenance Agent", lifespan=lifespan)

    @app.middleware("http")
    async def trace_chat(request, call_next):
        if request.url.path.rstrip("/") != "/chat":
            return await call_next(request)
        with span("/chat") as current:
            response = await call_next(request)
            current.set_attribute("http.response.status_code", response.status_code)
            if response.status_code >= 400:
                current.set_status(StatusCode.ERROR)
            return response

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/chat")
    async def chat(body: Chat) -> Result:
        get_current_span().set_attribute("message", preview(body.message))
        try:
            return await app.state.agent.run(body.message, body.conversation_id)
        except llm.ProviderError as exc:
            raise HTTPException(502, str(exc)) from exc

    @app.get("/fleet")
    async def fleet():
        result = await call_tool(
            app.state.agent.session, "predict_rul", {"engine_id": "fleet"}
        )
        if result.isError:
            raise HTTPException(
                503, "Fleet predictions unavailable. Check FD001 data and model files."
            )
        return result.structuredContent["engines"]

    @app.get("/work-orders")
    def orders(status: Literal["proposed", "approved", "rejected"] = "proposed"):
        return rows("SELECT * FROM work_orders WHERE status=? ORDER BY id DESC", status)

    @app.post("/work-orders/{id}/approve")
    def approve(id: int):
        return review(db.approve_work_order, id)

    @app.post("/work-orders/{id}/reject")
    def reject(id: int):
        return review(db.reject_work_order, id)

    @app.get("/audit")
    def audit(limit: int = Query(50, ge=1, le=500)):
        logs = rows("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", limit)
        for row in logs:
            for field in ("arguments", "result"):
                row[field] = json.loads(row[field])
        return logs

    return app


app = create_app()
