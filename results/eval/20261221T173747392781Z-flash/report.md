# 20261221T173747392781Z-flash
gemini / gemini-2.5-flash, 27 of 88 tasks, 61 live calls.
**Partial run** — Gemini HTTP 503
Compared with 20261221T172848069815Z-flash on 0 common cases, passes changed from 0 to 0.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 27 | 5 | 5 | 5 | 4 | 4 | 4 |
| success | 0.74074 | 1.0 | 0.2 | 0.6 | 1.0 | 0.75 | 1.0 |
| tool_selection | 0.88889 | 1.0 | 1.0 | 0.6 | 1.0 | 0.75 | 1.0 |
| argument_accuracy | 0.81818 | 1.0 | 0.2 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.88889 | 1.0 | 0.8 | 0.6 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.125 | 0.0 | 0.2 | 0.4 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.66667 | - | 1.0 | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4805.85185 | 942.0 | 8850.0 | 3066.2 | 6177.5 | 2232.5 | 7956.75 |
| model_true_lowest_overlap | 0.80556 | - | - | - | - | - | 0.80556 |
| citation_validity | 1.0 | - | - | 1.0 | 1.0 | - | - |
| numeric_hallucination | 0.25279 | 0.25 | 0.13333 | 0.25 | 0.09231 | 0.14286 | 0.3876 |
| latency_p50_ms | 8220.27 | 10.02 | 15503.27 | 2941.7 | 12746.97 | 6303.69 | 6074.81 |
| latency_p95_ms | 22996.39 | 7415.15 | 28031.04 | 14912.84 | 20110.56 | 14685.51 | 10960.34 |

## dev

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 23 | 4 | 5 | 3 | 3 | 4 | 4 |
| success | 0.69565 | 1.0 | 0.2 | 0.33333 | 1.0 | 0.75 | 1.0 |
| tool_selection | 0.86957 | 1.0 | 1.0 | 0.33333 | 1.0 | 0.75 | 1.0 |
| argument_accuracy | 0.77778 | 1.0 | 0.2 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.86957 | 1.0 | 0.8 | 0.33333 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.15 | 0.0 | 0.2 | 0.66667 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.66667 | - | 1.0 | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4843.52174 | 588.75 | 8850.0 | 1235.66667 | 6777.33333 | 2232.5 | 7956.75 |
| model_true_lowest_overlap | 0.80556 | - | - | - | - | - | 0.80556 |
| citation_validity | 1.0 | - | - | 1.0 | 1.0 | - | - |
| numeric_hallucination | 0.25984 | 0.4 | 0.13333 | 0.5 | 0.07018 | 0.14286 | 0.3876 |
| latency_p50_ms | 5078.57 | 7.56 | 15503.27 | 10.92 | 13590.82 | 6303.69 | 6074.81 |
| latency_p95_ms | 23492.19 | 3566.99 | 28031.04 | 2648.62 | 20494.07 | 14685.51 | 10960.34 |

## held_out

| Metric | overall | adversarial | handbook | multi_step |
|---|---|---|---|---|
| tasks | 4 | 1 | 2 | 1 |
| success | 1.0 | 1.0 | 1.0 | 1.0 |
| tool_selection | 1.0 | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | - | - | - | - |
| false_refusal | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | - | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4589.25 | 2355.0 | 5812.0 | 4378.0 |
| model_true_lowest_overlap | - | - | - | - |
| citation_validity | 1.0 | - | 1.0 | 1.0 |
| numeric_hallucination | 0.13333 | 0.0 | 0.0 | 0.25 |
| latency_p50_ms | 10123.76 | 8220.27 | 12449.68 | 11903.12 |
| latency_p95_ms | 15857.18 | 8220.27 | 16144.42 | 11903.12 |
