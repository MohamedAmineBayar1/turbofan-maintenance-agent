# Model card | FD001 remaining useful life

## Intended use and data

Estimate cycles remaining and compare rankings on the simulated NASA
C-MAPSS FD001 fleet. FD001 covers one operating condition and one fault
mode. The training trajectories reach failure. The separate test
trajectories end early and have reference remaining lives. No maintenance
records, handbook passages or test labels enter prediction.

## Training and selection

- Split whole training engines 80/20 with seed 42 before windowing. Fit
  min-max scaling on the training partition only. Keep sensor channels with
  sample standard deviation at least 1e-6 (2, 3, 4, 6-9, 11-15, 17, 20, 21).
- Slide a 30-cycle window one cycle at a time within each engine. The
  target is cycles from the window end to failure, capped at 125. At test
  time score the last window once per engine, repeating the first reading
  on the left for short histories.
- Histogram gradient boosting uses the last value, mean and linear slope
  of each channel. It uses seed 42 and disables early stopping.
- Each PyTorch ensemble averages five networks (seeds 42-46). Three
  temporal convolution layers feed a dense regressor with dropout.
  Training uses Adam, initial learning rate 0.002, batches of 256 and mean
  squared error. Keep each seed's best validation RMSE checkpoint.
  V1 allows 25 epochs with patience 5. V2 allows 60 with patience 10
  and halves the learning rate on a plateau (patience 3).
- Select between CNN schedules by validation ensemble RMSE. The committed
  run selected v2 for the prediction tool. The comparison excludes the
  boosting baseline from tool selection.

## Test results

Each cell gives RMSE in cycles / NASA score, rounded to three decimals,
over 100 test engines. Lower is better. The asymmetric score penalizes
overestimating life more heavily. Capping changes the reference labels
only. CNN member predictions stay clipped to 0-125 in both columns.

| Run and estimator | Capped at 125 | Uncapped |
| --- | ---: | ---: |
| [Histogram boosting](../results/rul_FD001.json) | 12.593 / 246.064 | 13.654 / 270.867 |
| [CNN v1](../results/rul_FD001_v1.json) | 13.881 / 363.528 | 15.085 / 397.195 |
| [CNN v2](../results/rul_FD001.json) | 13.762 / 352.628 | 15.003 / 387.523 |

Boosting scored best on both targets. The tool returns the CNN mean and
population standard deviation across seeds. This **uncalibrated seed spread**
measures disagreement among networks sharing the same data. All can be
wrong together. It gives no coverage guarantee or probability of failure.

## Limits

The cap obscures differences among long-lived engines. Validation uses
overlapping windows and test scoring uses one endpoint per unit. Results
do not establish performance under changing conditions, different faults
or sensor drift. Use only for simulated experiments. **Do not use on real
engines or for maintenance intervals, dispatch or airworthiness decisions.**
