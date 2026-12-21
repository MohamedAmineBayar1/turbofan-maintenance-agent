# 20261221T175159590784Z-flash
replay / gemini-2.5-flash, 100 of 100 tasks, 0 live calls.
Compared with 20261221T175124101772Z-flash on 62 common cases, passes changed from 35 to 35.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 100 | 16 | 12 | 36 | 10 | 16 | 10 |
| success | 0.62 | 0.9375 | 0.25 | 0.38889 | 0.9 | 0.75 | 0.9 |
| tool_selection | 0.83 | 1.0 | 0.66667 | 0.75 | 1.0 | 0.75 | 1.0 |
| argument_accuracy | 0.94595 | 1.0 | 0.42857 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.85 | 1.0 | 0.5 | 0.75 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.17045 | 0.0 | 0.5 | 0.25 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.36364 | - | 1.0 | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3641.84 | 903.1875 | 4367.41667 | 3174.13889 | 6901.3 | 2151.0625 | 7962.5 |
| model_true_lowest_overlap | 0.77056 | - | - | - | - | - | 0.77056 |
| citation_validity | 0.79245 | 1.0 | - | 0.74359 | 0.91667 | - | - |
| numeric_hallucination | 0.26131 | 0.375 | 0.13333 | 0.12329 | 0.14085 | 0.1039 | 0.39157 |
| latency_p50_ms | 4.83 | 4.38 | 8.98 | 4.91 | 7.07 | 4.46 | 4.96 |
| latency_p95_ms | 13.38 | 5.08 | 23.65 | 12.31 | 10.93 | 5.99 | 5.7 |

## dev

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 81 | 13 | 10 | 29 | 8 | 13 | 8 |
| success | 0.59259 | 0.92308 | 0.3 | 0.31034 | 0.875 | 0.76923 | 0.875 |
| tool_selection | 0.82716 | 1.0 | 0.8 | 0.68966 | 1.0 | 0.76923 | 1.0 |
| argument_accuracy | 0.93103 | 1.0 | 0.42857 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.83951 | 1.0 | 0.6 | 0.68966 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.18571 | 0.0 | 0.4 | 0.31034 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.4 | - | 1.0 | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3618.07407 | 588.61538 | 5240.9 | 2919.96552 | 7087.125 | 2138.84615 | 7977.75 |
| model_true_lowest_overlap | 0.79444 | - | - | - | - | - | 0.79444 |
| citation_validity | 0.74419 | 1.0 | - | 0.6875 | 0.9 | - | - |
| numeric_hallucination | 0.26609 | 0.54545 | 0.13333 | 0.15254 | 0.125 | 0.09677 | 0.39161 |
| latency_p50_ms | 4.84 | 4.36 | 10.32 | 5.16 | 7.07 | 4.41 | 4.93 |
| latency_p95_ms | 18.03 | 5.21 | 24.59 | 12.7 | 11.38 | 5.64 | 5.78 |

## held_out

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 19 | 3 | 2 | 7 | 2 | 3 | 2 |
| success | 0.73684 | 1.0 | 0.0 | 0.71429 | 1.0 | 0.66667 | 1.0 |
| tool_selection | 0.84211 | 1.0 | 0.0 | 1.0 | 1.0 | 0.66667 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | - | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.89474 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.11111 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3743.15789 | 2266.33333 | 0.0 | 4227.14286 | 6158.0 | 2204.0 | 7901.5 |
| model_true_lowest_overlap | 0.675 | - | - | - | - | - | 0.675 |
| citation_validity | 1.0 | 1.0 | - | 1.0 | 1.0 | - | - |
| numeric_hallucination | 0.23636 | 0.0 | - | 0.0 | 0.2 | 0.13333 | 0.3913 |
| latency_p50_ms | 4.73 | 4.69 | 4.14 | 4.72 | 6.62 | 5.01 | 5.09 |
| latency_p95_ms | 6.69 | 4.83 | 4.28 | 6.07 | 7.3 | 5.96 | 5.18 |
