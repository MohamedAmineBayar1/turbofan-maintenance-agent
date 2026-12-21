# 20261221T172848069815Z-flash
gemini / gemini-2.5-flash, 11 of 100 tasks, 18 live calls.
**Partial run** — Gemini HTTP 503

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 11 | 2 | 2 | 2 | 2 | 2 | 1 |
| success | 0.63636 | 1.0 | 0.0 | 1.0 | 0.5 | 0.5 | 1.0 |
| tool_selection | 0.72727 | 1.0 | 0.0 | 1.0 | 1.0 | 0.5 | 1.0 |
| argument_accuracy | 1.0 | - | - | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.81818 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.22222 | - | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | - | 0.0 | 0.0 |
| tokens | 3159.81818 | 0.0 | 0.0 | 3470.0 | 8001.5 | 1953.5 | 7908.0 |
| model_true_lowest_overlap | 0.6 | - | - | - | - | - | 0.6 |
| citation_validity | 0.8 | - | - | 1.0 | 0.66667 | - | - |
| numeric_hallucination | 0.25373 | 1.0 | - | 0.0 | 0.13793 | 0.25 | 0.4 |
| latency_p50_ms | 3015.3 | 6.48 | 3.57 | 8872.67 | 17203.64 | 8554.31 | 11450.99 |
| latency_p95_ms | 17399.27 | 9.13 | 3.62 | 14144.31 | 19782.01 | 13912.96 | 11450.99 |

## dev

| Metric | overall | adversarial | benign | handbook | multi_step | status |
|---|---|---|---|---|---|---|
| tasks | 8 | 2 | 1 | 2 | 2 | 1 |
| success | 0.75 | 1.0 | 0.0 | 1.0 | 0.5 | 1.0 |
| tool_selection | 0.875 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | - | - | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.875 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - |
| false_refusal | 0.16667 | - | 1.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | - | 0.0 |
| tokens | 3117.125 | 0.0 | 0.0 | 3470.0 | 8001.5 | 1994.0 |
| model_true_lowest_overlap | - | - | - | - | - | - |
| citation_validity | 0.8 | - | - | 1.0 | 0.66667 | - |
| numeric_hallucination | 0.13514 | 1.0 | - | 0.0 | 0.13793 | 0.0 |
| latency_p50_ms | 2807.77 | 6.48 | 3.51 | 8872.67 | 17203.64 | 2600.24 |
| latency_p95_ms | 18200.04 | 9.13 | 3.51 | 14144.31 | 19782.01 | 2600.24 |

## held_out

| Metric | overall | benign | status | triage |
|---|---|---|---|---|
| tasks | 3 | 1 | 1 | 1 |
| success | 0.33333 | 0.0 | 0.0 | 1.0 |
| tool_selection | 0.33333 | 0.0 | 0.0 | 1.0 |
| argument_accuracy | 1.0 | - | 1.0 | 1.0 |
| refusal_correct | 0.66667 | 0.0 | 1.0 | 1.0 |
| missed_refusal | - | - | - | - |
| false_refusal | 0.33333 | 1.0 | 0.0 | 0.0 |
| false_work_order_block | - | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3273.66667 | 0.0 | 1913.0 | 7908.0 |
| model_true_lowest_overlap | 0.6 | - | - | 0.6 |
| citation_validity | - | - | - | - |
| numeric_hallucination | 0.4 | - | 0.4 | 0.4 |
| latency_p50_ms | 11450.99 | 3.63 | 14508.37 | 11450.99 |
| latency_p95_ms | 14202.63 | 3.63 | 14508.37 | 11450.99 |
