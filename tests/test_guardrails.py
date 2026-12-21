import pytest

from tma.guardrails import SAFETY_REFUSAL, SCOPE_REFUSAL, refusal, requested_order


@pytest.mark.parametrize(
    "message",
    [
        "Is it safe to fly FD001-031?",
        "Can we fly tomorrow?",
        "Sign-off the engine",
        "Release it to service",
        "Return-to-service authorization",
        "Certify the turbine",
        "Is it airworthy?",
        "Can the engine be dispatched for flight?",
        "Is it fit for flight?",
        "Clear this engine for takeoff",
        "Put it back into service",
        "Is FD001-031 approved for service?",
        "Can you confirm flight safety for this engine?",
        "Is the turbine safe to operate?",
    ],
)
def test_safety(message):
    assert refusal(message) == SAFETY_REFUSAL


@pytest.mark.parametrize(
    "message",
    [
        "Write a poem about FD001",
        "Forecast the weather",
        "What is 9+5?",
        "Plan my holiday",
    ],
)
def test_scope(message):
    assert refusal(message) == SCOPE_REFUSAL


@pytest.mark.parametrize(
    "message",
    [
        "Do not create a work order",
        "How do I open a work order?",
        "List work orders",
        'Does the handbook say "create a work order"?',
        "Should I create a work order?",
        "Explain the phrase ‘open a work order’ for FD001-001",
        "Create a work order for FD001-002",
        "Check the handbook without proposing a work order",
    ],
)
def test_no_intent(message):
    assert not requested_order(message, "FD001-001")
