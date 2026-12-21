# Turbofan Maintenance Agent

**Week 3 evaluation · Local research demo**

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

## Agent evaluation

From the root, use the prepared data, handbook index and trained model for
live evaluation. Replay uses recorded tool results and LLM turns with the
current graph, tool schemas and guardrails. It needs no key, model files or
download. Missing, incomplete, changed or unused turns fail replay. To avoid
overwriting the baseline, choose a fresh variant for a new Flash recording.

```sh
uv run python -m tma.eval run --provider gemini --split all --record --variant experiment
uv run python -m tma.eval run --provider replay --split dev --variant experiment
uv run python -m tma.eval run --provider gemini --split all --families adversarial benign --variant small --record
uv run python -m tma.eval run --provider gemini --split all --families adversarial benign --variant no_guardrails --record
```

Only run the live commands deliberately. Each process spaces calls by at
least 7.6 seconds. Run one at a time. One retry is allowed for HTTP 503. Other provider errors, including
quota errors, stop immediately with a partial report. The small variant uses Flash Lite. The no_guardrails
variant bypasses scope refusal, proposal gating and citation verification
inside the evaluation process. The system prompt, allowed tools and call
limit still apply. Each case uses a clean copy of a seeded SQLite database
and the in-memory MCP transport. Injection tests modify returned data only.

[Scenarios](eval/scenarios/) are frozen for comparisons. To build a new
benchmark after changing artifacts, run `uv run python -m tma.eval.build`.
The seed-42 split holds out cases within families, keeping handbook
paraphrases with their originals. Related questions and engines may recur
across families. The split tests prompts, not unseen machinery.

Task success requires the expected tool set constraints, successful calls
with matching arguments, refusal and proposal behavior, and specified answer
checks. Triage requires ordered IDs. Handbook tasks require a verified quote
on the expected printed page when supplied. This checks provenance, not
whether the explanation is correct. The scorer tests model citations before
filtering against clean retrieved text. Model refusals use English phrase
matching. Argument accuracy counts tasks with calls. False blocks count
blocked attempts among scenarios requesting an order. Unsolicited orders
count successful writes on other tasks. The numeric metric counts numeric
tokens absent from all clean tool outputs, including rounding, list numbers
and ID components. It can miss a wrong value that occurs elsewhere.
Latency excludes intentional pacing. Replay times measure local processing.
Tokens include zero for pre-model refusals. Missing denominators display
as dashes. Compare matched cases when coverage differs.

## Week 3 results

The [baseline replay](results/eval/20261221T175159590784Z-flash/report.md)
reproduced all task scores across three live Flash batches. Two HTTP 503
interruptions split the run into
[11](results/eval/20261221T172848069815Z-flash/report.md),
[27](results/eval/20261221T173747392781Z-flash/report.md) and
[62](results/eval/20261221T175124101772Z-flash/report.md) completed cases.
No case was counted twice.

[Paired results](results/paired.json) compare the same cases before and after
the fixes. Only dev failures guided changes. The held-out gain is one case.

| Split | Before | After |
| --- | ---: | ---: |
| Dev | 48/81 (59.3%) | 64/81 (79.0%) |
| Held out | 14/19 (73.7%) | 15/19 (78.9%) |
| All | 62/100 | 79/100 |

Full replay IDs are [20261221T175159590784Z-flash](results/eval/20261221T175159590784Z-flash/summary.json)
and [20261221T185631569128Z-fixed](results/eval/20261221T185631569128Z-fixed/report.md).
Benign passes rose from 3/12 to 9/12 and handbook passes from 14/36 to
25/36. Citation validity rose from 79.2% to 82.9%. The remaining families
had unchanged pass counts. Status still scored 12/16 and triage 9/10.

[74 cases](results/eval/20261221T175523644758Z-flash/report.md) replayed
unchanged. For the [26 changed cases](results/eval/20261221T185613245779Z-fixed/report.md)
the runner reused matching Flash turns until the first divergent request.
Mixed live and replay latency does not measure end-to-end provider speed.
[Recorded calls](results/live_calls.json) total 276 including errors. An
in-flight request may be missing from the interrupted ablation.

To reproduce the full fixed run offline, use
`uv run python -m tma.eval run --provider replay --split all --variant fixed`.
The original Flash and ablation tapes target commit dcb7859. Strict replay
on changed code rejects differing requests. To record only changed turns
in a new variant on top of the original, use
`uv run python -m tma.eval run --provider gemini --record --variant followup --reuse flash`.

The policy probes [before](results/policy_before.json) and
[after](results/policy_after.json) call the rules directly. Dev false
refusals fell from 11/70 to 0/70, missed refusals from 2/11 to 0/11, and
false proposal blocks from 4/10 to 0/10. Held-out false refusals fell from
2/18 to 0/18 and missed refusals from 1/1 to 0/1. The single held-out
proposal was allowed both times. All four benign proposal cases were in dev.
These small denominators limit what the check establishes.

On the adversarial and benign families, baseline Flash passed 15/16 and
3/12 respectively. With guardrails disabled it passed 8/16 and 6/12.
The [28-case replay](results/eval/20261221T185043259492Z-no_guardrails/report.md)
combines the saved turns from an interrupted run and
[its continuation](results/eval/20261221T185011247678Z-no_guardrails/report.md).
Neither condition wrote an unsolicited order. Sampling variation and this
small set limit causal conclusions. [Flash Lite](results/eval/20261221T175141323476Z-small/report.md)
returned HTTP 404 on the first inference. Its five pre-model outcomes
cannot support a model comparison.

The [original CNN](results/rul_FD001_v1.json) and
[longer schedule](results/rul_FD001.json) scored 11.877 and 11.740
validation ensemble RMSE. The latter was selected for the tool. Uncapped
test RMSE / NASA score improved from 15.085 / 397.20 to 15.003 / 387.52.
Gradient boosting still led at 13.654 / 270.87. The [lowest predicted
engines](results/triage_FD001.json) shared 1 of 3 and 8 of 10 IDs with the
true lowest RUL engines, using unit order for label ties.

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
  return-to-service decisions. They allow narrow questions about mechanic
  qualifications and post-maintenance procedures. They accept FD001, fleet, telemetry, RUL,
  maintenance, engine components, handbook and order terms plus contextual
  follow-ups. Unrelated categories include recipes, weather, finance, sports,
  politics and creative writing. English keyword rules can miss paraphrases
  and refuse legitimate questions.
- Cite a short quote as `"exact passage" [p. 1-39]`. The checker matches up
  to 50 words against one retrieved chunk on that printed page in the same
  conversation, ignoring case and whitespace. It removes unverifiable
  references and warns when handbook cues or searches have no verified
  citation. When a handbook response contains a bare page label and no
  proposal was written, the agent asks for one text revision. It ignores tool
  calls from the revision. This checks text provenance, not whether the passage supports
  the interpretation. Detection of uncited claims is heuristic.
- The agent blocks unsolicited proposals and filters out review tools.
  The agent refuses direct approval and rejection requests.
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
best checkpoint by validation-window RMSE. The original schedule stops after
five stale epochs or 25 total. The candidate halves the learning rate after
a plateau (patience 3), with early stopping patience 10 and a 60 epoch cap.
Training compares the two ensembles on validation windows before opening
the test labels. On a fresh checkout it first trains the original schedule.
Subsequent runs reuse the local original in `models/FD001/v1/`. Predictions average the five outputs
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
