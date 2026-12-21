"""Week 1 API."""

from fastapi import FastAPI

app = FastAPI(title="Turbofan Maintenance Agent")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
