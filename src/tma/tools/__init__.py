"""Validated fleet operations shared by Python and MCP callers."""

import sqlite3
from contextvars import ContextVar
from functools import wraps
from inspect import signature
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints, validate_call

from tma import db, manual, rul
from tma.data import cmapss

SENSORS = [name for name in cmapss.COLUMNS if name.startswith("sensor_")]
NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Priority = Literal["low", "medium", "high", "critical"]
# The MCP adapter sets this per request so validation failures are logged once.
request_audit = ContextVar("request_audit", default=None)


def audited(function):
    """Inject a transaction and keep it out of the public tool signature."""
    sig = signature(function)
    public = sig.replace(parameters=list(sig.parameters.values())[1:])
    checked = validate_call(config={"strict": True})(function)

    @wraps(function)
    def call(*args, **kwargs):
        request = request_audit.get()
        if request is not None:
            request["handled"] = True
            arguments = request["arguments"]
        else:
            try:
                arguments = public.bind(*args, **kwargs).arguments
            except TypeError:
                arguments = {"args": args, "kwargs": kwargs}

        def operation(connection):
            bound = public.bind(*args, **kwargs)
            if "engine_id" in bound.arguments:
                engine = bound.arguments["engine_id"]
                fleet = function.__name__ == "predict_rul" and engine == "fleet"
                if not fleet and (
                    not isinstance(engine, str)
                    or not connection.execute(
                        "SELECT 1 FROM engines WHERE id = ?", (engine,)
                    ).fetchone()
                ):
                    raise ValueError("Unknown engine ID")
            return checked(connection, *args, **kwargs)

        return db.run_audited(function.__name__, arguments, operation)

    call.__signature__ = public
    return call


def _telemetry(engine_id):
    frame = cmapss.readings("FD001", "test")
    unit = frame[frame.unit == int(engine_id.split("-")[1])].sort_values("cycle")
    if unit.empty:
        raise ValueError("Missing telemetry for engine")
    return unit


@audited
def get_engine_status(connection, engine_id: str) -> dict[str, Any]:
    """Return latest readings and sensor names more than three healthy SDs away."""
    latest = _telemetry(engine_id).iloc[-1]
    train = cmapss.readings("FD001", "train")
    healthy = train.loc[train.cycle <= 30, SENSORS]
    values = latest[SENSORS]
    # For a constant channel, flag only a change from its healthy value.
    deviation = (values - healthy.mean()).abs()
    flagged = deviation > 3 * healthy.std()
    constant = healthy.nunique() == 1
    flagged[constant] = values[constant] != healthy.iloc[0][constant]
    return {
        "engine_id": engine_id,
        "cycle": int(latest.cycle),
        "readings": values.to_dict(),
        "anomaly_flags": flagged.to_dict(),
    }


@audited
def get_sensor_history(
    connection,
    engine_id: str,
    sensors: list[str],
    cycles: Annotated[int, Field(strict=True, ge=1, le=500)],
) -> list[dict]:
    """Get up to the requested number of latest cycles in chronological order."""
    if not sensors or not set(sensors).issubset(SENSORS):
        raise ValueError("Select one or more of sensor_1 through sensor_21")
    columns = ["cycle", *dict.fromkeys(sensors)]
    return _telemetry(engine_id).tail(cycles)[columns].to_dict("records")


@audited
def predict_rul(connection, engine_id: str) -> dict[str, Any]:
    """Estimate RUL and std in cycles for one engine or use engine_id='fleet' for all, lowest RUL first."""
    if engine_id == "fleet":
        return {"engines": rul.fleet_predictions()}
    return rul.predict(int(engine_id.split("-")[1]))


@audited
def search_manual(connection, query: NonBlank) -> list[dict]:
    """Find handbook passages with PDF and printed page references."""
    return manual.search(query)


@audited
def get_maintenance_history(connection, engine_id: str) -> list[dict]:
    """Return maintenance records with their source labels."""
    cursor = connection.cursor()
    cursor.row_factory = sqlite3.Row
    return [
        dict(row)
        for row in cursor.execute(
            "SELECT * FROM maintenance_history WHERE engine_id = ? AND cycle <= ? ORDER BY cycle, id",
            (engine_id, int(_telemetry(engine_id).cycle.max())),
        )
    ]


@audited
def create_work_order(
    connection,
    engine_id: str,
    task: NonBlank,
    priority: Priority,
    justification: NonBlank,
) -> int:
    """Propose a work order for human review and return its ID."""
    cursor = connection.execute(
        """INSERT INTO work_orders(engine_id, task, priority, justification, status)
           VALUES (?, ?, ?, ?, 'proposed')""",
        (engine_id, task, priority, justification),
    )
    return cursor.lastrowid
