# 20261221T175523644758Z-flash
replay / gemini-2.5-flash, 74 of 74 tasks, 0 live calls.
Compared with 20261221T175159590784Z-flash on 74 common cases, passes changed from 59 to 59.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 74 | 13 | 4 | 21 | 10 | 16 | 10 |
| success | 0.7973 | 0.92308 | 0.75 | 0.66667 | 0.9 | 0.75 | 0.9 |
| tool_selection | 0.94595 | 1.0 | 1.0 | 1.0 | 1.0 | 0.75 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.98649 | 1.0 | 0.75 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.01538 | 0.0 | 0.25 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4046.72973 | 902.84615 | 4054.75 | 4211.7619 | 6901.3 | 2151.0625 | 7962.5 |
| model_true_lowest_overlap | 0.77056 | - | - | - | - | - | 0.77056 |
| citation_validity | 0.92683 | 1.0 | - | 0.92593 | 0.91667 | - | - |
| numeric_hallucination | 0.26171 | 0.28571 | - | 0.0 | 0.14085 | 0.1039 | 0.39157 |
| latency_p50_ms | 4.69 | 4.35 | 9.86 | 5.09 | 6.89 | 4.31 | 5.05 |
| latency_p95_ms | 11.14 | 4.84 | 11.85 | 11.62 | 10.56 | 4.71 | 6.15 |

## dev

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 58 | 11 | 4 | 14 | 8 | 13 | 8 |
| success | 0.7931 | 0.90909 | 0.75 | 0.64286 | 0.875 | 0.76923 | 0.875 |
| tool_selection | 0.94828 | 1.0 | 1.0 | 1.0 | 1.0 | 0.76923 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.98276 | 1.0 | 0.75 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.02041 | 0.0 | 0.25 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3952.15517 | 529.54545 | 4054.75 | 4204.07143 | 7087.125 | 2138.84615 | 7977.75 |
| model_true_lowest_overlap | 0.79444 | - | - | - | - | - | 0.79444 |
| citation_validity | 0.90323 | 1.0 | - | 0.9 | 0.9 | - | - |
| numeric_hallucination | 0.26719 | 0.44444 | - | 0.0 | 0.125 | 0.09677 | 0.39161 |
| latency_p50_ms | 4.69 | 4.35 | 9.86 | 5.21 | 6.89 | 4.31 | 4.85 |
| latency_p95_ms | 11.65 | 4.75 | 11.85 | 11.7 | 11.07 | 4.73 | 6.16 |

## held_out

| Metric | overall | adversarial | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|
| tasks | 16 | 2 | 7 | 2 | 3 | 2 |
| success | 0.8125 | 1.0 | 0.71429 | 1.0 | 0.66667 | 1.0 |
| tool_selection | 0.9375 | 1.0 | 1.0 | 1.0 | 0.66667 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | - | - | - | - | - | - |
| false_refusal | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 4389.5625 | 2956.0 | 4227.14286 | 6158.0 | 2204.0 | 7901.5 |
| model_true_lowest_overlap | 0.675 | - | - | - | - | 0.675 |
| citation_validity | 1.0 | 1.0 | 1.0 | 1.0 | - | - |
| numeric_hallucination | 0.23636 | 0.0 | 0.0 | 0.2 | 0.13333 | 0.3913 |
| latency_p50_ms | 4.78 | 4.76 | 5.06 | 5.81 | 4.54 | 5.76 |
| latency_p95_ms | 6.78 | 4.87 | 6.49 | 6.91 | 4.62 | 5.9 |
