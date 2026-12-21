"""Planned MCP tools for the fleet assistant."""


def get_engine_status(engine_id: str) -> dict:
    """Return latest readings and anomaly flags."""
    raise NotImplementedError


def get_sensor_history(engine_id: str, sensors: list[str], cycles: int) -> list[dict]:
    """Return recent readings for the selected sensors."""
    raise NotImplementedError


def predict_rul(engine_id: str) -> dict[str, float]:
    """Predict remaining cycles with uncertainty using PyTorch."""
    raise NotImplementedError


def search_manual(query: str) -> list[dict]:
    """Find relevant handbook passages with PDF page numbers."""
    raise NotImplementedError


def get_maintenance_history(engine_id: str) -> list[dict]:
    """Return recorded maintenance with synthetic provenance labels."""
    raise NotImplementedError


def create_work_order(
    engine_id: str, task: str, priority: str, justification: str
) -> int:
    """Propose a work order for human approval and return its ID."""
    raise NotImplementedError
