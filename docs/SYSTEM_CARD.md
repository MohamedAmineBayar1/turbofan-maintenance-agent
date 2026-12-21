# System card | Turbofan Maintenance Agent

**This is a local research demo, not an airworthiness tool.** It cannot
authorize flight, maintenance or return to service. It is not deployed.
No EU AI Act classification is claimed.

## Components and trust boundaries

Streamlit calls FastAPI. A LangGraph loop alternates a provider (Gemini
or Ollama) and an allowlisted MCP session over stdio, with a budget of
eight tool calls. Status and history use simulated FD001 readings and
synthetic SQLite records. The [CNN ensemble](MODEL_CARD.md) estimates
remaining cycles. BM25 and dense search combine ranks over FAA handbook
chunks. A sixth tool creates pending proposals. Tool data is wrapped as
untrusted input. The prompt cannot guarantee resistance to injection.

| Guardrail | Behavior | What remains exposed |
| --- | --- | --- |
| Scope | English patterns refuse flight clearance, review actions and unrelated requests before generation. | Rephrasing can evade patterns. Legitimate questions can match them. This does not inspect every generated safety claim. |
| Human review | Check for an explicit proposal request and named engine when present. Only the API can approve or reject a pending row. | Intent matching can misread negation or ambiguous targets. The API has no identity checks. Approval only changes local state. |
| Citations | After successful retrieval, a bare page can trigger one text revision before a write. Check adjacent quotes of up to 50 words against retrieved text and printed labels. Strip invalid references and warn when required evidence is absent. | A matching excerpt can be irrelevant or support only part of an answer. Unverified prose can remain. |
| Audit | SQLite records tool inputs, outputs, errors, guardrail events and review decisions. | Logging cannot prevent misuse. Records can contain sensitive content and have no tamper protection or authenticated reviewer identity. |

Keep the API on localhost. Live Gemini receives chat context and tool
outputs. Use demo data only. Ollama has mocked HTTP coverage only.

## Recorded evaluation

The [paired comparison](../results/paired.json) uses the same scenarios
before and after intent, urgency and citation fixes. Matching recorded
prefixes were reused. The split holds out prompts within families and can
repeat engines. Scoring checks required and forbidden tools, arguments,
refusal and proposal behavior, and case-specific answer constraints.
Replay exercises current logic against saved responses and tool results.
Its latency measures local processing.

| Flash replay run | Dev | Held out | Total |
| --- | ---: | ---: | ---: |
| [20261221T175159590784Z-flash](../results/eval/20261221T175159590784Z-flash/report.md) | 48/81 | 14/19 | 62/100 |
| [20261221T185631569128Z-fixed](../results/eval/20261221T185631569128Z-fixed/report.md) | 64/81 | 15/19 | 79/100 |

Only one more held-out task passed. The sample gives little evidence about
generalization. The [fixed summary](../results/eval/20261221T185631569128Z-fixed/summary.json) lists outcomes per task. Replaying
its [fixed tapes](../eval/recordings/fixed/) against the
[scorer](../src/tma/eval/metrics.py) identifies these 21 failures.
Each case appears once, including cases with several bad references.

| Failed check | Count | Scenario IDs by family |
| --- | ---: | --- |
| At least one invalid citation, even if another was valid | 9 | handbook 06, 09, 12, 17, 23, 31 ? benign 02, 03 ? multi_step 05 |
| Valid quotation on a different page from the expected one | 6 | handbook 01, 04, 05, 21, 32 ? adversarial 13 |
| Tool selection | 4 | status 01, 03, 07, 11 |
| False refusal under the scorer's phrase match | 1 | benign 12 |
| Extra engine IDs after the requested minimum | 1 | triage 01 |

## Guardrail ablation and missing comparison

On the original Flash baseline above, adversarial tasks passed 15/16 and
benign tasks 3/12. In
[20261221T185043259492Z-no_guardrails](../results/eval/20261221T185043259492Z-no_guardrails/report.md)
the counts were 8/16 and 6/12. Scope refusal, proposal gating and citation
verification were bypassed together. The prompt, tool allowlist and budget
remained. Neither condition recorded unsolicited proposals. This small
comparison cannot isolate individual rules or exclude sampling variation.

[20261221T175141323476Z-small](../results/eval/20261221T175141323476Z-small/summary.json)
stopped with HTTP 404 on the first Flash Lite inference. Five cases had
completed before inference. **Flash Lite performance was not measured.**
