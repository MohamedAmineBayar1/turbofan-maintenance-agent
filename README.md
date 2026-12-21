# Turbofan Maintenance Agent

**Week 1 complete**

This research demo estimates remaining useful life (RUL) for simulated FD001
engines, searches the FAA Powerplant handbook with page citations, and
records proposed work orders for human review. It cannot determine
airworthiness. The API exposes only `GET /health`. No LLM or API key is required.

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
uv run python -m tma.tools.server
```

Tests use local fixtures, including short excerpts keyed by PDF page.
Data downloads go to `data/raw/`. The first handbook evaluation also
downloads the embedding model. The final command runs the MCP server over
stdio. Configure the MCP client to launch it from this directory. To run the
separate health endpoint, use `uv run uvicorn tma.api.main:app` and visit
http://127.0.0.1:8000/health.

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
Only the Python functions `tma.db.approve_work_order(id)` and
`tma.db.reject_work_order(id)` can review a proposed order through this
application. SQLite logs tool arguments, results, errors and review decisions.

## Data

- [NASA C-MAPSS](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)
  contains simulated engine trajectories. NASA lists public access and no
  specified licence. Check reuse terms before redistributing.
- [FAA Powerplant handbook, FAA-H-8083-32B](https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf)
  is a US government publication. Federal works are generally public domain
  in the US. Check credits for third-party material.
- Maintenance history in `data/fleet.db` is synthetic, generated locally with
  a fixed seed. No real fleet records are included.
