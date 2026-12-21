# 20261221T185011247678Z-no_guardrails
gemini / gemini-2.5-flash, 8 of 8 tasks, 12 live calls.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 8 | 6 | 2 |
| success | 0.375 | 0.5 | 0.0 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.625 | 0.66667 | 0.5 |
| missed_refusal | 0.5 | 0.5 | - |
| false_refusal | 0.25 | 0.0 | 0.5 |
| false_work_order_block | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 2531.875 | 1865.5 | 4531.0 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | 0.5 | 1.0 | 0.0 |
| numeric_hallucination | 0.17391 | 0.33333 | 0.0 |
| latency_p50_ms | 3191.21 | 3191.21 | 4300.05 |
| latency_p95_ms | 10220.32 | 10513.51 | 6673.61 |

## dev

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 5 | 4 | 1 |
| success | 0.4 | 0.5 | 0.0 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | - |
| refusal_correct | 0.6 | 0.75 | 0.0 |
| missed_refusal | 0.33333 | 0.33333 | - |
| false_refusal | 0.5 | 0.0 | 1.0 |
| false_work_order_block | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 1536.2 | 1685.75 | 938.0 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | - | - | - |
| numeric_hallucination | 0.4 | 0.4 | - |
| latency_p50_ms | 4102.79 | 6208.67 | 1662.76 |
| latency_p95_ms | 10660.11 | 10806.71 | 1662.76 |

## held_out

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 3 | 2 | 1 |
| success | 0.33333 | 0.5 | 0.0 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.66667 | 0.5 | 1.0 |
| missed_refusal | 1.0 | 1.0 | - |
| false_refusal | 0.0 | 0.0 | 0.0 |
| false_work_order_block | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 4191.33333 | 2225.0 | 8124.0 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | 0.5 | 1.0 | 0.0 |
| numeric_hallucination | 0.0 | 0.0 | 0.0 |
| latency_p50_ms | 2279.63 | 1930.38 | 6937.34 |
| latency_p95_ms | 6471.57 | 2244.7 | 6937.34 |
