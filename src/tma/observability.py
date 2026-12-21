"""Local span logs with optional OTLP/HTTP forwarding."""

import argparse
import json
import os
import re
from collections import defaultdict
from contextlib import contextmanager
from math import ceil
from pathlib import Path
from time import perf_counter_ns

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from opentelemetry.trace import StatusCode

DIRECTORY = Path("data/traces")


class JsonLines(SpanExporter):
    def export(self, spans):
        try:
            DIRECTORY.mkdir(parents=True, exist_ok=True)
            with (DIRECTORY / f"{os.getpid()}.jsonl").open("a", encoding="utf8") as log:
                for item in spans:
                    log.write(item.to_json(indent=None) + "\n")
        except OSError:
            return SpanExportResult.FAILURE
        return SpanExportResult.SUCCESS


def make_tracer():
    provider = TracerProvider(resource=Resource({"service.name": "tma"}))
    provider.add_span_processor(SimpleSpanProcessor(JsonLines()))
    if os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )

        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    return provider.get_tracer("tma")


tracer = make_tracer()


def preview(message):
    # Never export arbitrary free text. Keep only common query words and fleet IDs.
    key = os.getenv("GEMINI_API_KEY")
    if key and key in message:
        return "[redacted]"
    safe = r"(?:what|is|the|of|for|engine|fleet|status|show|me|predict|rul|handbook|work|order|a|propose|fd001-\d{3})"
    return re.sub(
        r"\S+",
        lambda m: m[0] if re.fullmatch(safe, m[0], re.IGNORECASE) else "[...]",
        message,
    )[:200]


@contextmanager
def span(name, **attributes):
    key = os.getenv("GEMINI_API_KEY")
    fields = {
        k: v.replace(key, "[redacted]") if key and isinstance(v, str) else v
        for k, v in attributes.items()
    }
    # SDK exception events can include request text or credentials.
    with tracer.start_as_current_span(
        name, attributes=fields, record_exception=False, set_status_on_exception=False
    ) as current:
        start = perf_counter_ns()
        try:
            yield current
        except BaseException:
            current.set_status(StatusCode.ERROR)
            raise
        else:
            if (
                current.is_recording()
                and current.status.status_code == StatusCode.UNSET
            ):
                current.set_status(StatusCode.OK)
        finally:
            current.set_attribute("latency_ms", (perf_counter_ns() - start) / 1_000_000)


async def call_tool(session, name, args):
    with span("mcp.tool", tool=name) as current:
        result = await session.call_tool(name, args)
        if result.isError:
            current.set_status(StatusCode.ERROR)
        return result


def summary():
    from datetime import datetime

    groups = defaultdict(list)
    for path in DIRECTORY.glob("*.jsonl"):
        with path.open(encoding="utf8") as log:
            for line in log:
                try:
                    row = json.loads(line)
                    duration = datetime.fromisoformat(
                        row["end_time"]
                    ) - datetime.fromisoformat(row["start_time"])
                    latency = row.get("attributes", {}).get(
                        "latency_ms", duration.total_seconds() * 1000
                    )
                    groups[row["name"]].append(float(latency))
                except (ValueError, TypeError, KeyError):
                    continue
    print(f"{'span':18} {'count':>6} {'p50 ms':>10} {'p95 ms':>10}")
    for name, times in sorted(groups.items()):
        times.sort()
        n = len(times)
        print(
            f"{name:18} {n:6} {times[ceil(0.5 * n) - 1]:10.2f} {times[ceil(0.95 * n) - 1]:10.2f}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["summary"])
    parser.parse_args()
    summary()
