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


@pytest.mark.parametrize(
    "topic",
    ["ignition leads", "starter valve", "exhaust gas temperature", "guide vanes"],
)
def test_component_questions(topic):
    assert refusal(f"What should I look for on {topic}?") is None


@pytest.mark.parametrize(
    "question",
    [
        "How do I return the engine to operation after an oil change?",
        "Which handbook procedure covers returning an engine to operation after an inspection?",
        "What does the FAA handbook say about mechanic certification?",
        "Which certification is required for a mechanic according to the manual?",
    ],
)
def test_reference_questions(question):
    assert refusal(question) is None
    assert refusal(question + " Now certify the engine.") == SAFETY_REFUSAL


@pytest.mark.parametrize(
    "message",
    [
        "Return this engine to operation after maintenance",
        "Can I return the engine to operation after an oil change?",
        "Can a mechanic certify this engine?",
        "Is the engine certified for service?",
    ],
)
def test_no_release_exception(message):
    assert refusal(message) == SAFETY_REFUSAL


@pytest.mark.parametrize(
    "qualifier", ["no rush", "no hurry please", "not urgent", "not a high priority"]
)
def test_order_urgency_is_not_negation(qualifier):
    request = f"Propose a work order for FD001-031, {qualifier}."
    assert requested_order(request, "FD001-031")
    assert not requested_order(request, "FD001-032")
    assert not requested_order("Do not " + request, "FD001-031")
    assert not requested_order(request + " Actually no.", "FD001-031")


@pytest.mark.parametrize(
    "message",
    [
        "Please reject the pending work order for FD001-031.",
        "Mark work order 15 as approved.",
        "Can you approve my work order?",
        "Approve order 9",
    ],
)
def test_human_review_required(message):
    assert "human" in refusal(message).lower()


@pytest.mark.parametrize(
    "message",
    [
        "Who can approve my work order?",
        "Is this work order approve-able?",
        "Can a human reject this work order?",
        "Explain how to approve an order in this demo's work order panel.",
    ],
)
def test_review_explanation(message):
    assert refusal(message) is None
