# 20261221T185631569128Z-fixed
replay / gemini-2.5-flash, 100 of 100 tasks, 0 live calls.
Compared with 20261221T185613245779Z-fixed on 26 common cases, passes changed from 20 to 20.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 100 | 16 | 12 | 36 | 10 | 16 | 10 |
| success | 0.79 | 0.9375 | 0.75 | 0.69444 | 0.9 | 0.75 | 0.9 |
| tool_selection | 0.96 | 1.0 | 1.0 | 1.0 | 1.0 | 0.75 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.99 | 1.0 | 0.91667 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.01136 | 0.0 | 0.08333 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | 0.0 | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4298.04 | 733.5625 | 5641.91667 | 4647.47222 | 6901.3 | 2151.0625 | 7962.5 |
| model_true_lowest_overlap | 0.77056 | - | - | - | - | - | 0.77056 |
| citation_validity | 0.82895 | 1.0 | 0.69231 | 0.83673 | 0.91667 | - | - |
| numeric_hallucination | 0.23665 | 0.28571 | 0.02632 | 0.01111 | 0.14085 | 0.1039 | 0.39157 |
| latency_p50_ms | 7.21 | 11.77 | 13.48 | 6.42 | 8.63 | 6.04 | 6.76 |
| latency_p95_ms | 30.0 | 21.74 | 44.37 | 30.11 | 36.16 | 7.73 | 8.15 |

## dev

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 81 | 13 | 10 | 29 | 8 | 13 | 8 |
| success | 0.79012 | 0.92308 | 0.8 | 0.68966 | 0.875 | 0.76923 | 0.875 |
| tool_selection | 0.96296 | 1.0 | 1.0 | 1.0 | 1.0 | 0.76923 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.98765 | 1.0 | 0.9 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.01429 | 0.0 | 0.1 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | 0.0 | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4253.40741 | 448.07692 | 5265.8 | 4748.93103 | 7087.125 | 2138.84615 | 7977.75 |
| model_true_lowest_overlap | 0.79444 | - | - | - | - | - | 0.79444 |
| citation_validity | 0.80357 | 1.0 | 0.33333 | 0.80952 | 0.9 | - | - |
| numeric_hallucination | 0.24552 | 0.44444 | 0.0 | 0.01316 | 0.125 | 0.09677 | 0.39161 |
| latency_p50_ms | 7.35 | 13.61 | 13.48 | 6.4 | 8.63 | 5.98 | 7.0 |
| latency_p95_ms | 29.97 | 22.43 | 39.2 | 30.32 | 40.83 | 7.96 | 8.26 |

## held_out

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 19 | 3 | 2 | 7 | 2 | 3 | 2 |
| success | 0.78947 | 1.0 | 0.5 | 0.71429 | 1.0 | 0.66667 | 1.0 |
| tool_selection | 0.94737 | 1.0 | 1.0 | 1.0 | 1.0 | 0.66667 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4488.31579 | 1970.66667 | 7522.5 | 4227.14286 | 6158.0 | 2204.0 | 7901.5 |
| model_true_lowest_overlap | 0.675 | - | - | - | - | - | 0.675 |
| citation_validity | 0.9 | 1.0 | 0.8 | 1.0 | 1.0 | - | - |
| numeric_hallucination | 0.2 | 0.0 | 0.04 | 0.0 | 0.2 | 0.13333 | 0.3913 |
| latency_p50_ms | 6.82 | 7.16 | 25.14 | 6.77 | 8.93 | 6.66 | 5.79 |
| latency_p95_ms | 14.08 | 10.74 | 38.99 | 7.72 | 9.75 | 6.8 | 6.16 |
