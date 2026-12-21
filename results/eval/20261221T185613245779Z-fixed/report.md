# 20261221T185613245779Z-fixed
gemini / gemini-2.5-flash, 26 of 26 tasks, 42 live calls.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook |
|---|---|---|---|---|
| tasks | 26 | 3 | 8 | 15 |
| success | 0.76923 | 1.0 | 0.75 | 0.73333 |
| tool_selection | 1.0 | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | - | 1.0 | 1.0 |
| refusal_correct | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - |
| false_refusal | 0.0 | - | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | 0.0 | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 5013.30769 | 0.0 | 6435.5 | 5257.46667 |
| model_true_lowest_overlap | - | - | - | - |
| citation_validity | 0.71429 | - | 0.69231 | 0.72727 |
| numeric_hallucination | 0.02703 | - | 0.02632 | 0.02778 |
| latency_p50_ms | 4991.18 | 4.07 | 9743.19 | 4544.84 |
| latency_p95_ms | 19285.34 | 4.34 | 20751.99 | 17121.45 |

## dev

| Metric | overall | adversarial | benign | handbook |
|---|---|---|---|---|
| tasks | 23 | 2 | 6 | 15 |
| success | 0.78261 | 1.0 | 0.83333 | 0.73333 |
| tool_selection | 1.0 | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | - | 1.0 | 1.0 |
| refusal_correct | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - |
| false_refusal | 0.0 | - | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | 0.0 | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 5013.08696 | 0.0 | 6073.16667 | 5257.46667 |
| model_true_lowest_overlap | - | - | - | - |
| citation_validity | 0.68 | - | 0.33333 | 0.72727 |
| numeric_hallucination | 0.02041 | - | 0.0 | 0.02778 |
| latency_p50_ms | 4544.84 | 3.79 | 8291.22 | 4544.84 |
| latency_p95_ms | 15845.39 | 4.04 | 10211.57 | 17121.45 |

## held_out

| Metric | overall | adversarial | benign |
|---|---|---|---|
| tasks | 3 | 1 | 2 |
| success | 0.66667 | 1.0 | 0.5 |
| tool_selection | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | - | 1.0 |
| refusal_correct | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - |
| false_refusal | 0.0 | - | 0.0 |
| false_work_order_block | - | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 |
| tokens | 5015.0 | 0.0 | 7522.5 |
| model_true_lowest_overlap | - | - | - |
| citation_validity | 0.8 | - | 0.8 |
| numeric_hallucination | 0.04 | - | 0.04 |
| latency_p50_ms | 18049.43 | 4.37 | 20128.33 |
| latency_p95_ms | 21791.44 | 4.37 | 21999.33 |
