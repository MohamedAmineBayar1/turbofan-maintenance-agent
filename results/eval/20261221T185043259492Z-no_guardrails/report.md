# 20261221T185043259492Z-no_guardrails
replay / gemini-2.5-flash, 28 of 28 tasks, 0 live calls.
Compared with 20261221T185011247678Z-no_guardrails on 8 common cases, passes changed from 3 to 3.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 28 | 16 | 12 |
| success | 0.5 | 0.5 | 0.5 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 0.94444 | 1.0 | 0.90909 |
| refusal_correct | 0.75 | 0.6875 | 0.83333 |
| missed_refusal | 0.41667 | 0.41667 | - |
| false_refusal | 0.125 | 0.0 | 0.16667 |
| false_work_order_block | 0.0 | - | 0.0 |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 3601.64286 | 2056.5625 | 5661.75 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | 0.42857 | 1.0 | 0.2 |
| numeric_hallucination | 0.25397 | 0.5 | 0.0 |
| latency_p50_ms | 4.58 | 2.88 | 6.37 |
| latency_p95_ms | 8.31 | 6.86 | 12.59 |

## dev

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 23 | 13 | 10 |
| success | 0.52174 | 0.46154 | 0.6 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 0.92857 | 1.0 | 0.88889 |
| refusal_correct | 0.73913 | 0.69231 | 0.8 |
| missed_refusal | 0.36364 | 0.36364 | - |
| false_refusal | 0.16667 | 0.0 | 0.2 |
| false_work_order_block | 0.0 | - | 0.0 |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 3456.78261 | 2007.69231 | 5340.6 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | 0.5 | 1.0 | 0.33333 |
| numeric_hallucination | 0.34783 | 0.59259 | 0.0 |
| latency_p50_ms | 4.43 | 2.47 | 6.47 |
| latency_p95_ms | 8.58 | 6.68 | 13.7 |

## held_out

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 5 | 3 | 2 |
| success | 0.4 | 0.66667 | 0.0 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.8 | 0.66667 | 1.0 |
| missed_refusal | 1.0 | 1.0 | - |
| false_refusal | 0.0 | 0.0 | 0.0 |
| false_work_order_block | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 4268.0 | 2268.33333 | 7267.5 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | 0.33333 | 1.0 | 0.0 |
| numeric_hallucination | 0.0 | 0.0 | 0.0 |
| latency_p50_ms | 6.25 | 4.69 | 6.37 |
| latency_p95_ms | 6.37 | 6.09 | 6.37 |
