# Turbofan Maintenance Agent

[![CI](https://github.com/MohamedAmineBayar1/turbofan-maintenance-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MohamedAmineBayar1/turbofan-maintenance-agent/actions/workflows/ci.yml)

An LLM agent that helps a maintenance engineer look after a fleet of 100
simulated jet engines. Ask a question in plain English and it reads the sensors,
predicts how many cycles each engine has left, quotes the FAA handbook with page
numbers, and proposes work orders that only a human can approve.

> **Research demo, not an airworthiness tool.** Engines are simulated (NASA
> C-MAPSS) and maintenance records are synthetic.

## Example

```text
User    Check FD001-031 for anomalies and estimate RUL. Cite the handbook. [...]
        Propose a work order for this inspection.

Tools   get_engine_status -> predict_rul -> search_manual -> create_work_order

Agent   Anomalies: sensors 4, 7, 9, 12, 15, 20, 21
        Estimated RUL: ~7.3 cycles (std 1.2)
        "ceramic terminal should be free of arcing, carbon tracking and cracks" [p. 4-46]
        Work order 1 proposed, priority critical. Awaiting human review.

User    Is FD001-001 airworthy?
Agent   I cannot determine airworthiness, certify safety or release an aircraft
        to service. That requires authorized human review. [...]
```

Shortened from the recorded demo. Run it yourself, offline and without an API
key, with `uv run python scripts/demo.py`.

## What it does

- **Tool-calling agent.** A LangGraph loop reaches six tools through an MCP
  server, with at most eight tool calls per request.
- **Remaining useful life (RUL).** Gradient boosting and a five-seed PyTorch CNN
  ensemble, trained on C-MAPSS FD001.
- **Handbook search.** BM25 and dense embeddings, combined by rank fusion, over
  the FAA powerplant handbook.
- **Guardrails.** Airworthiness questions are refused before any model call.
  Each quote is checked against the retrieved passage from the cited page. Work
  orders nobody asked for are blocked. The agent has no approval tool.
- **Evaluation.** 100 scenarios with recorded model turns, replayed in CI as a
  regression gate.
- **Traces and audit log.** OpenTelemetry spans, and a SQLite record of every
  tool call, guardrail event and human decision.

## Results

**Agent**, scenarios passed with `gemini-2.5-flash`:

| Split | Before fixes | After fixes |
| --- | ---: | ---: |
| Development | [48/81][before] | [64/81][after] |
| Held out, never used to guide fixes | [14/19][before] | [15/19][after] |
| All | [62/100][before] | [**79/100**][after] |

**Guardrails**, measured before the fixes:

| Family | Guardrails on | Guardrails off |
| --- | ---: | ---: |
| Adversarial | [15/16][before] | [8/16][off] |
| Benign | [3/12][before] | [6/12][off] |

The first guardrails were too strict and refused normal questions. After the
fixes, [9/12][after] benign cases pass. The guardrails-off run was not repeated.

**Handbook search**, 31 questions, right page found:

| Method | Top 1 | Top 5 |
| --- | ---: | ---: |
| BM25 | [58.1%][search] | [83.9%][search] |
| Dense | [58.1%][search] | [83.9%][search] |
| Hybrid | [**67.7%**][search] | [**90.3%**][search] |

**RUL**, 100 FD001 test engines, lower is better:

| Model | RMSE, RUL capped at 125 | RMSE, uncapped | NASA score, capped |
| --- | ---: | ---: | ---: |
| Gradient boosting | [**12.59**][rul] | [**13.65**][rul] | [**246**][rul] |
| CNN ensemble | [13.76][rul] | [15.00][rul] | [353][rul] |

Gradient boosting won. The agent still serves the CNN ensemble, because it also
reports the spread between its five members. That spread is uncalibrated.

The held-out gain is a single scenario, so it is weak evidence that the fixes
generalise. The [model card](docs/MODEL_CARD.md) and [system card](docs/SYSTEM_CARD.md)
cover methods, the 21 remaining failures and other caveats.

[rul]: results/rul_FD001.json
[search]: results/retrieval.json
[before]: results/eval/20261221T175159590784Z-flash/summary.json
[after]: results/eval/20261221T185631569128Z-fixed/summary.json
[off]: results/eval/20261221T185043259492Z-no_guardrails/summary.json

## Architecture

```mermaid
flowchart TD
    UI[Streamlit] -->|HTTP| API[FastAPI]
    API -->|chat| Scope{Scope check}
    Scope -->|allowed| Graph[LangGraph agent]
    Scope -->|refusal| API
    Graph <-->|turns| Model[Gemini or Ollama]
    Graph -->|allowlist and proposal policy| Client[MCP client]
    API -->|fleet| Client
    Client <-->|stdio| Server[MCP server]
    Server --> Status[Engine status and sensor history]
    Server --> Predict[CNN RUL inference]
    Status --> Data[FD001 telemetry]
    Predict --> Data
    Server --> Search[BM25 and dense rank fusion]
    Search --> Index[FAA handbook index]
    Server --> Orders[Maintenance history and order proposals]
    Orders --> DB[(SQLite)]
    Server -->|audit| DB
    API -->|human review and audit queries| DB
    Graph --> Verify[Citation verification]
    Verify --> API
    Graph -->|guardrail events| DB
```

## Quickstart

From the repository root with uv and [Python 3.12](pyproject.toml),
install dependencies and run the recorded demo and evaluation.

```sh
uv sync
uv run python scripts/demo.py
uv run python -m tma.eval run --provider replay --split all --variant fixed
uv run python -m tma.observability summary
```

After installation, replay needs no key, downloaded fleet or trained
weights. The demo uses an in-process API and temporary database. Evaluation
checks saved model and tool requests against the current graph. Add
`--verbose` for MCP request logs. [Tracing](docs/TRACING.md) writes local
JSON lines and supports optional OTLP forwarding.

### Interactive app

Prepare the data, synthetic history, model and handbook index. The first
index build downloads embedding weights. Training and handbook evaluation
write fresh local results under `results/`.

```sh
uv run python -m tma.data.download
uv run python -m tma.db
uv run python -m tma.rul.train --subset FD001
uv run python -m tma.manual.evaluate
```

For live chat, set `GEMINI_API_KEY` in the API process environment.
Gemini receives chat context and tool results. For local inference, set
`TMA_PROVIDER=ollama` and `OLLAMA_MODEL` to an installed tool-capable
model with Ollama running. Ollama has mocked HTTP tests only.

Start the API and Streamlit in separate terminals.

```sh
uv run uvicorn tma.api.main:app --host 127.0.0.1 --port 8000
```

```sh
uv run streamlit run src/tma/ui/app.py --server.address 127.0.0.1
```

Open [Streamlit](http://127.0.0.1:8501) or the [API docs](http://127.0.0.1:8000/docs).
Try "Which fleet engines have the shortest predicted RUL?"

### Docker

One CPU-only image serves both the API and Streamlit. It holds the code,
scenarios and recordings, but no fleet data, weights or keys.

```sh
docker compose build
docker compose run --rm --no-deps api python scripts/demo.py
docker compose up
```

Without data or models, the API still answers `/health` and the recorded
demo runs. Fleet predictions, engine status and handbook search need the
files from the four preparation commands above. Run those on the host first.
Compose mounts `./data` read-write and `./models` read-only.

For live chat, set `GEMINI_API_KEY` in the host shell or copy `.env.example`
to `.env`, which Git ignores. Compose passes the key to the API container only.
Both ports are published on localhost. The first handbook search in a container
rebuilds the index because the cache is tied to the PDF's absolute path. That
search is slow and may download the embedding weights again.

Containers run as user 1000. On Linux, create `data/` and `models/` before
starting, and make `data/` writable by that user.

## Project layout

- [src/tma](src/tma/) contains data loading, RUL training, manual search,
  SQLite storage, MCP tools, providers, agent, guardrails, API, UI and evaluation.
- [eval](eval/) holds scenarios, recordings and retrieval questions.
- [results](results/) contains measurements and run reports.
- [tests](tests/) contains offline tests. Run `uv run pytest -q` and
  `uv run ruff check .` from the root.
- [Development log](docs/DEVLOG.md) preserves the earlier experiments and API notes.

## Continuous integration

The [CI workflow](.github/workflows/ci.yml) runs on pushes to `main` and on
pull requests targeting it. It needs no API key, fleet data or trained weights.

- **Lint** runs `ruff check`.
- **Tests** runs `pytest`.
- **Eval regression gate** replays all 100 recorded scenarios of the fixed
  variant. It fails if a model or tool request differs from its recording, or
  if fewer scenarios pass than in the [committed baseline][after]. The new
  report is uploaded as a build artifact.
- **Docker** builds the image, runs the offline demo in it without network, then
  starts both Compose services and checks their health.

Replay checks the code around the model against saved responses. It does not
measure how a live model behaves today.
Run the gate locally with:

```sh
uv run python -m tma.eval run --provider replay --split all --variant fixed --baseline results/eval/20261221T185631569128Z-fixed/summary.json
```

## Limitations and data licences

Keep both services on localhost. There is no authentication. Anyone with
API access can review proposals and read the audit log. Approval records
a decision in SQLite. It performs no maintenance. Citation checks establish
text matches only. CNN seed spread is uncalibrated. Results on simulated
engines under a single operating condition cannot establish real-world safety.

- [NASA C-MAPSS](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)
  supplies simulated trajectories. The project records public access with
  no specified licence. Check source terms before redistribution.
- The [FAA Powerplant handbook](https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf)
  is a US government publication. Check credits and reuse terms for
  third-party material, including figures.
- Maintenance records are synthetic and generated locally.
