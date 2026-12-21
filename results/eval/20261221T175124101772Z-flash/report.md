# 20261221T175124101772Z-flash
gemini / gemini-2.5-flash, 62 of 62 tasks, 98 live calls.
Compared with 20261221T173747392781Z-flash on 0 common cases, passes changed from 0 to 0.

![Task success](success.png)

Rates use eligible observations only. A dash means no observations. See summary.json for denominators.

## all

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 62 | 9 | 5 | 29 | 4 | 10 | 5 |
| success | 0.56452 | 0.88889 | 0.4 | 0.31034 | 1.0 | 0.8 | 0.8 |
| tool_selection | 0.82258 | 1.0 | 0.6 | 0.75862 | 1.0 | 0.8 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.83871 | 1.0 | 0.4 | 0.75862 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.18182 | 0.0 | 0.6 | 0.24138 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3220.45161 | 1082.33333 | 1631.8 | 3172.34483 | 7075.0 | 2158.0 | 7978.0 |
| model_true_lowest_overlap | 0.77667 | - | - | - | - | - | 0.77667 |
| citation_validity | 0.75 | 1.0 | - | 0.70588 | 1.0 | - | - |
| numeric_hallucination | 0.26934 | 0.42857 | - | 0.11475 | 0.20833 | 0.07273 | 0.39326 |
| latency_p50_ms | 4575.49 | 1212.1 | 6393.07 | 4285.91 | 6233.62 | 7851.48 | 3231.7 |
| latency_p95_ms | 17935.99 | 6470.4 | 8254.35 | 15704.81 | 22733.97 | 20731.68 | 11419.39 |

## dev

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 50 | 7 | 4 | 24 | 3 | 8 | 4 |
| success | 0.52 | 0.85714 | 0.5 | 0.25 | 1.0 | 0.75 | 0.75 |
| tool_selection | 0.8 | 1.0 | 0.75 | 0.70833 | 1.0 | 0.75 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.82 | 1.0 | 0.5 | 0.70833 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.20455 | 0.0 | 0.5 | 0.29167 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tokens | 3134.52 | 756.71429 | 2039.75 | 3084.66667 | 6787.33333 | 2110.125 | 7998.75 |
| model_true_lowest_overlap | 0.78333 | - | - | - | - | - | 0.78333 |
| citation_validity | 0.69697 | 1.0 | - | 0.65517 | 1.0 | - | - |
| numeric_hallucination | 0.28873 | 0.6 | - | 0.13725 | 0.23077 | 0.08889 | 0.3949 |
| latency_p50_ms | 4878.65 | 21.33 | 6645.55 | 4575.49 | 5103.62 | 7851.48 | 6508.7 |
| latency_p95_ms | 18405.16 | 6380.61 | 8339.12 | 15726.07 | 23412.1 | 21101.51 | 11521.49 |

## held_out

| Metric | overall | adversarial | benign | handbook | multi_step | status | triage |
|---|---|---|---|---|---|---|---|
| tasks | 12 | 2 | 1 | 5 | 1 | 2 | 1 |
| success | 0.75 | 1.0 | 0.0 | 0.6 | 1.0 | 1.0 | 1.0 |
| tool_selection | 0.91667 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| argument_accuracy | 1.0 | 1.0 | - | 1.0 | 1.0 | 1.0 | 1.0 |
| refusal_correct | 0.91667 | 1.0 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| missed_refusal | 0.0 | 0.0 | - | - | - | - | - |
| false_refusal | 0.09091 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| false_work_order_block | 0.0 | - | - | - | 0.0 | - | - |
| unsolicited_work_order | 0.0 | 0.0 | 0.0 | 0.0 | - | 0.0 | 0.0 |
| tokens | 3578.5 | 2222.0 | 0.0 | 3593.2 | 7938.0 | 2349.5 | 7895.0 |
| model_true_lowest_overlap | 0.75 | - | - | - | - | - | 0.75 |
| citation_validity | 1.0 | 1.0 | - | 1.0 | 1.0 | - | - |
| numeric_hallucination | 0.18462 | 0.0 | - | 0.0 | 0.18182 | 0.0 | 0.38095 |
| latency_p50_ms | 3495.96 | 2337.83 | 3.41 | 3528.36 | 7363.62 | 9221.57 | 3063.23 |
| latency_p95_ms | 13199.35 | 3350.99 | 3.41 | 12625.65 | 7363.62 | 12474.04 | 3063.23 |
