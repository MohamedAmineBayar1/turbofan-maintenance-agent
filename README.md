# Turbofan Maintenance Agent

**Status: work in progress (week 1)**

A planned assistant for maintenance engineers to review turbofan sensor history,
estimate remaining useful life with PyTorch, search the handbook with page
citations and propose work orders for human approval. See the [project plan](docs/PLAN.md).

The current skeleton loads data, extracts page-aware text, seeds SQLite and
serves `GET /health`. The model, MCP tools, agent and evaluation suite are
placeholders. No LLM calls or API keys are needed. This is a research demo
and cannot determine airworthiness.

## Quickstart

Run from the repository root with uv and Python 3.12.

```sh
uv sync
uv run python -m tma.data.download
uv run python -m tma.db
uv run pytest -q
uv run uvicorn tma.api.main:app
```

Visit http://127.0.0.1:8000/health. Tests use local fixtures and can run
before downloading or seeding. Downloads are cached under `data/raw/`.

## Data

- [NASA C-MAPSS](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)
  contains simulated engine trajectories. NASA lists public access and no
  specified licence. Check reuse terms before redistributing.
- [FAA Powerplant handbook, FAA-H-8083-32B](https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf)
  is a US government publication. Federal works are generally public domain
  in the US. Check credits for third-party material.
- Maintenance history in `data/fleet.db` is synthetic, generated locally with
  a fixed seed. No real fleet records are included.
