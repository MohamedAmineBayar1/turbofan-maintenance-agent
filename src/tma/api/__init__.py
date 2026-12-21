"""Planned chat and human approval endpoints."""


def chat(message: str) -> str:
    """Handle a /chat request through the guarded agent."""
    raise NotImplementedError


def approve(work_order_id: int, approved: bool) -> None:
    """Record a human decision and audit event via /approve."""
    raise NotImplementedError
