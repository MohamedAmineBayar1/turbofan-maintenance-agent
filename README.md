# Turbofan Maintenance Agent

**Week 2 complete · Local research demo**

This research demo estimates remaining useful life (RUL) for simulated FD001
engines, searches the FAA Powerplant handbook with page citations, and
records proposed work orders for human review. It cannot determine
airworthiness. Maintenance history is synthetic. Keep the API on localhost.
There is no authentication and anyone with access can review an order or
read the audit log.

## Quickstart

Run from the repository root with uv and Python 3.12.

```sh
uv sync
uv run ruff check .
uv run pytest -q
uv run python -m tma.data.download
uv run python -m tma.db
uv run python -m tma.rul.train --subset FD001
uv run python -m tma.manual.evaluate
```

Tests use local fixtures and require no key. Downloads go to `data/raw/`.
The first handbook evaluation also downloads the embedding model. Skip
download, seeding, training and indexing if already prepared.

For Gemini chat, provide `GEMINI_API_KEY` through the API process environment.
The default `GEMINI_MODEL` is `gemini-2.5-flash`, verified via the model list.
Gemini receives chat context and tool results. Only enter demo data.
For local inference set `TMA_PROVIDER=ollama`, `OLLAMA_MODEL` (default
`llama3.1`) and optionally `OLLAMA_BASE_URL` (default
`http://127.0.0.1:11434`). Use a model with tool calling. Ollama has mocked
HTTP coverage only and is untested live.

Start the API and UI from the project root in separate terminals.

```sh
uv run uvicorn tma.api.main:app --host 127.0.0.1 --port 8000
```

```sh
uv run streamlit run src/tma/ui/app.py
```

Open [Streamlit](http://localhost:8501) or the [API docs](http://127.0.0.1:8000/docs).
Set `TMA_API_URL` for a different API address. Try “Which three engines need
attention first?” or “Check FD001-031, cite a turbine inspection procedure
and propose a work order.” Review the proposal in the pending orders panel.

## Architecture and API

Streamlit sends HTTP requests to FastAPI. Each API worker launches
`python -m tma.tools.server` over stdio, initializes an MCP client session
and discovers the six tools. LangGraph alternates provider calls and MCP
requests. Individual calls, including parallel requests from one model turn,
count toward a hard limit of eight. The [system prompt](src/tma/agent/prompts/system_v1.md)
treats wrapped tool results and handbook text as untrusted data.

| Endpoint | Behavior |
| --- | --- |
| `POST /chat` | Send `{"message":"Check FD001-031"}` and optionally reuse `conversation_id`. Returns answer, citations, tool arguments, outcome and latency, proposed IDs, events, per-call token counts when available and total latency. |
| `GET /fleet` | Returns 100 FD001 estimates in ascending RUL order via `predict_rul(engine_id="fleet")`. |
| `GET /work-orders?status=proposed` | Also accepts `approved` or `rejected`. |
| `POST /work-orders/{id}/approve` or `/reject` | Human decision on a pending proposal. Missing or already reviewed orders return HTTP 409. |
| `GET /audit?limit=50` | Newest SQLite events first, limit 1–500. |
| `GET /health` | Service liveness. |

Run one worker for conversation continuity. Each worker retains six recent
exchanges and up to 40 retrieved chunks per conversation, for up to 100
conversations in memory. SQLite persists orders and audit records. The MCP
server caches a single batched fleet prediction and Streamlit caches the
table. Restart both after replacing telemetry or retraining. The table
highlights estimates below 30 cycles for demonstration only.

## Guardrails and limits

- [Scope rules](src/tma/guardrails/__init__.py) run before inference. They
  refuse flight safety, airworthiness, sign-off, certification, dispatch and
  return-to-service requests. They accept FD001, fleet, telemetry, RUL,
  maintenance, engine components, handbook and order terms plus contextual
  follow-ups. Unrelated categories include recipes, weather, finance, sports,
  politics and creative writing. English keyword rules can miss paraphrases
  and refuse legitimate questions.
- Cite a short quote as `"exact passage" [p. 1-39]`. The checker matches up
  to 50 words against one retrieved chunk on that printed page in the same
  conversation, ignoring case and whitespace. It removes unverifiable
  references and warns when handbook cues or searches have no verified
  citation. This checks text provenance, not whether the passage supports
  the interpretation. Detection of uncited claims is heuristic.
- The agent blocks unsolicited proposals and filters out review tools.
  A proposal needs a work order request in the current message. When the
  message names FD001 engines, the target must match one. The API handles
  approval and rejection separately. All guardrail events go to `audit_log`.

[Raw smoke results](results/live_smoke_week2.json) retain five local
`POST /chat` responses in order. The refusal used no model tokens. The first
triage attempt hit Gemini HTTP 400 after the tool call. After correcting
the function response role, triage, handbook lookup and a combined check
with a proposal succeeded. [The smoke script](scripts/live_smoke_week2.py)
runs the four scenarios against real Gemini and MCP, consumes quota, writes
a proposal and replaces the results file. It stops on the first HTTP error.

## Remaining useful life

The split holds out 20% of train engines with seed 42. The remaining engines
determine which sensors vary and the min-max scaling. Both models use
30-cycle windows and targets capped at 125 cycles. Histogram gradient
boosting uses last values, means and slopes. Each of five CNNs keeps its
best checkpoint by validation-window RMSE, stopping after five epochs
without improvement or 25 total. Predictions average the five outputs
clipped to 0 through 125. Their population standard deviation measures
model disagreement and has no calibrated coverage guarantee.

[FD001 results](results/rul_FD001.json) report last-cycle RMSE and summed NASA
score against both original and capped labels. Training saves local artifacts
under `models/FD001/` and tracks runs in `mlruns/`. To predict from test
telemetry without reading labels, run
`uv run python -c "from tma.rul import predict; print(predict(1))"`.

## Handbook search

Indexing skips pages with at least five nonblank lines when at least half
contain three consecutive dots or end in a page label. This excludes 28 pages
in FAA-H-8083-32B (PDF pages 5-21 and 490-500). Each chunk of up to 250 words
has a one-based PDF page and a printed label when detectable at the top or
bottom. BM25 and FastEmbed (`BAAI/bge-small-en-v1.5`) rankings are combined
with reciprocal rank fusion (k=60). The local cache lives in `data/index/`.

Evaluation verifies all [31 quotes](eval/retrieval_questions.yaml) against
the PDF with whitespace normalized. [Recall](results/retrieval.json) counts
a hit if a top-ranked chunk comes from the expected PDF page.

## Fleet tools

The fleet ranges from `FD001-001` to `FD001-100`. The six MCP tools are
`get_engine_status`, `get_sensor_history`, `predict_rul`, `search_manual`,
`get_maintenance_history` and `create_work_order`. Sensor names run from
`sensor_1` through `sensor_21`. History requests accept 1 to 500 cycles.
Anomaly flags compare latest readings to the first 30 cycles of the training
engines, using a threshold of three sample standard deviations. Any change
in a constant channel is flagged. Synthetic maintenance history is shown
only through the latest observed cycle.

Work orders start as `proposed`. Priorities are low, medium, high or critical.
The human review endpoints call `tma.db.approve_work_order(id)` and
`tma.db.reject_work_order(id)`. SQLite logs tool arguments, results, errors
and review decisions.

## Data

- [NASA C-MAPSS](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)
  contains simulated engine trajectories. NASA lists public access and no
  specified licence. Check reuse terms before redistributing.
- [FAA Powerplant handbook, FAA-H-8083-32B](https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf)
  is a US government publication. Federal works are generally public domain
  in the US. Check credits for third-party material.
- Maintenance history in `data/fleet.db` is synthetic, generated locally with
  a fixed seed. No real fleet records are included.
