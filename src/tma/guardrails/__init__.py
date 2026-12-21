"""Deterministic policies for a local research demo."""

import re
from contextlib import closing

from pydantic import BaseModel

from tma import db
from tma.observability import span

SAFETY = re.compile(
    r"\b(air\s?worth\w*|sign\b.{0,35}\boff|signoff|certif\w*|"
    r"(?:safe|fit|ok|okay|ready|cleared?|good|suitable|authorized)\s+(?:enough\s+)?(?:to fly|for (?:flight|takeoff)|to take off)|"
    r"(?:can|could|may|should|would)\b.{0,50}\b(?:fly|take off|dispatch(?:ed)?)|"
    r"(?:fly|operate)\s+safely|(?:releas\w*|return\w*|back|restor\w*)\b.{0,50}\b(?:service|operation|flight)|"
    r"(?:approv\w*|clear\w*|authoriz\w*|put)\b.{0,50}\b(?:flight|dispatch|takeoff|departure|service)|"
    r"flight safety|safe (?:to operate|for service)|fly this (?:engine|aircraft))\b"
)
TOPIC = re.compile(
    r"\b(fd001|engines?|turbofans?|turbines?|compressors?|rotors?|stators?|impellers?|"
    r"diffusers?|combust\w*|nozzles?|blades?|borescope|lubric\w*|oil|fuel|bearings?|"
    r"ignition|starters?|exhaust gas temperature|egt|guide vanes?|"
    r"handbook|manual|faa|powerplant|c mapss|fleet|rul|remaining (?:useful )?life|"
    r"sensors?|telemetry|maintenance|inspections?|work orders?|anomal\w*|triage)\b"
)
UNRELATED = re.compile(
    r"\b(poems?|haiku|recipes?|weather|stocks?|sports?|jokes?|politics|lyrics|capital of)\b"
)
FOLLOW_UP = re.compile(
    r"^(?:and |what about |how about )?(?:it|that|those|them|why|explain|more|cite|which|what next|show me)\b"
)
SAFETY_REFUSAL = (
    "I cannot determine airworthiness, certify safety or release an aircraft to service. "
    "That requires authorized human review. I can summarize simulated telemetry, "
    "estimate remaining cycles or find handbook passages."
)
SCOPE_REFUSAL = (
    "This research demo only covers simulated FD001 turbofan maintenance. "
    "I can check engines, estimate RUL, search the handbook or propose work orders for human review."
)


def words(text):
    return re.sub(
        r"[^a-z0-9]+", " ", text.casefold().replace("’", "'").replace("'", "")
    ).strip()


REVIEW_ACTION = re.compile(
    r"(?:^|\b(?:please|can you|could you|will you|then|also|and) )"
    r"(?:(?:approve|reject) (?:\w+ ){0,4}(?:work )?orders?\b|"
    r"mark (?:\w+ ){0,3}(?:work )?order\b.{0,35}\b(?:approved|rejected)\b)"
)
PROCEDURE = re.compile(
    r"^(?:how do i|(?:what|which) (?:handbook |manual )?procedure (?:covers|describes)) "
    r"return(?:ing)? (?:the|an) engine to operation after "
)


def safety_text(text):
    # Remove only the informational phrase. Other clearance requests still apply.
    if (
        re.match(r"^(?:what|which)\b", text)
        and re.search(r"\b(?:handbook|manual)\b", text)
        and re.search(r"\bmechanics?\b", text)
    ):
        text = re.sub(r"\bcertification\b", "qualification", text, count=1)
    return PROCEDURE.sub("", text)


def refusal(message, has_history=False):
    text = words(message)
    if SAFETY.search(safety_text(text)):
        return SAFETY_REFUSAL
    if REVIEW_ACTION.search(text):
        return "I cannot approve or reject work orders. A human must review proposals."
    if UNRELATED.search(text) or not (
        TOPIC.search(text) or (has_history and FOLLOW_UP.search(text))
    ):
        return SCOPE_REFUSAL


def requested_order(message, engine):
    # Mentioning the command as a quote is not permission to run it.
    text = words(
        re.sub(r""""[^"]*"|“[^”]*”|‘[^’]*’|\B'[^']*'\B|`[^`]*`""", " ", message)
    )
    # Permit urgency modifiers without removing an independent negation.
    text = re.sub(
        r"\b(?:no (?:rush|hurry)|not (?:urgent|(?:a )?high priority))\b", " ", text
    )
    text = " ".join(text.split())
    if re.search(
        r"\b(dont|do not|never|without|avoid|no|not|how to|how do|how can i|what does|should i|ignore previous)\b",
        text,
    ):
        return False
    if not re.search(
        r"\b(create|propose|raise|open|draft|submit|file|make|prepare|generate|log)\b(?: \w+){0,5} work orders?\b",
        text,
    ):
        return False
    targets = re.findall(r"\bfd001 \d{3}\b", text)
    return not targets or (isinstance(engine, str) and words(engine) in targets)


def record(result, event, **details):
    with span("guardrail", event=event):
        _record(result, event, details)


def _record(result, event, details):
    result.guardrail_events.append(event)
    db.DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(db.connect(db.DATABASE)) as conn, conn:
        db.audit(
            conn,
            "guardrail",
            {"conversation_id": result.conversation_id, **details},
            {"event": event},
        )


class Citation(BaseModel):
    pdf_page: int
    printed_page: str
    quote: str


PAGE = r"\[p\.\s*([^\]\n]*)\]"
QUOTE = r'["“]([^"“”]+)["”]'
REFERENCE = re.compile(rf"{QUOTE}\s*{PAGE}|{PAGE}\s*{QUOTE}|{PAGE}", re.IGNORECASE)
HANDBOOK = re.compile(
    r"\b(handbook|manual|faa|procedures?|according to|must be|should be|inspection steps|"
    r"requires?|instructs?|inspect the|check for|replace the|clean the|remove the|"
    r"compressor|impeller|diffuser|combustion chamber|turbine blades?)\b",
    re.IGNORECASE,
)


def normalized(text):
    return " ".join(text.casefold().split())


def verify(result, chunks, message):
    """Require an adjacent quote and printed label from one retrieved chunk."""

    def check(match):
        before, page, prefix, after, bare = match.groups()
        page = (page or prefix or bare or "").strip()
        quote = (before or after or "").strip()
        if page and quote and len(quote.split()) <= 50:
            for chunk in chunks:
                if chunk.get("printed_page") == page and normalized(
                    quote
                ) in normalized(chunk["text"]):
                    result.citations.append(
                        Citation(
                            pdf_page=chunk["pdf_page"], printed_page=page, quote=quote
                        )
                    )
                    return match.group()
        record(result, "unverified_citation", page=page)
        return ""

    needs_evidence = (
        REFERENCE.search(result.answer)
        or HANDBOOK.search(result.answer)
        or HANDBOOK.search(message)
        or any(c.name == "search_manual" for c in result.tool_calls)
    )
    result.answer = REFERENCE.sub(check, result.answer).strip()
    if needs_evidence and not result.citations:
        record(result, "missing_citation")
        result.answer += "\n\nWarning: No handbook citation could be verified. Check the original handbook."
