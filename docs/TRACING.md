# Local tracing

Run from the repository root. Each process appends OpenTelemetry spans to
`data/traces/<pid>.jsonl` (ignored by Git). Use
`uv run python -m tma.observability summary` for counts and nearest-rank
median and p95 milliseconds across all files. Move old files aside to isolate a run.
A monotonic timer measures elapsed milliseconds. Older logs fall back to span
timestamps. Replay includes local processing only.

The API traces `/chat`, model turns (including revisions), MCP calls made
by the agent and fleet route, and guardrail events. Token counts depend on
provider usage data. Only a small vocabulary and fleet IDs survive the
200-character chat preview. Arguments, results, answers and exception text
are excluded. The separate SQLite audit log can contain sensitive text.

For optional forwarding, set `OTEL_EXPORTER_OTLP_ENDPOINT` before startup
to the OTLP/HTTP base URL, e.g. `http://localhost:4318` for a local Jaeger
collector or your Langfuse host plus `/api/public/otel`. The HTTP exporter
appends `/v1/traces`. Supply collector authentication via
`OTEL_EXPORTER_OTLP_HEADERS` in the process environment if required.
Keep credentials out of URLs and version control. Local logging stays enabled.
