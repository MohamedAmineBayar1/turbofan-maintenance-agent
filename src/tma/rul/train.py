"""Train on whole FD001 units, then score each test engine once."""

import argparse
import json
import os
import platform
from copy import deepcopy
from importlib.metadata import version
from pathlib import Path
from shutil import copyfile
from time import perf_counter

import joblib
import mlflow
import numpy as np
import torch
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler

from tma.data import cmapss
from tma.rul import WINDOW, cnn, ensemble, model_dir, windows

SEEDS = [42, 43, 44, 45, 46]
MAX_EPOCHS = 60
PATIENCE = 10
BATCH_SIZE = 256


def prepare(frame):
    train_ids, val_ids = train_test_split(
        frame.unit.unique(), test_size=0.2, random_state=42
    )
    train = frame[frame.unit.isin(train_ids)]
    val = frame[frame.unit.isin(val_ids)]
    std = train.filter(regex=r"^sensor_").std()
    scaler = MinMaxScaler().fit(train[std.index[std >= 1e-6]])
    return scaler, train, val


def features(x):
    time = np.arange(x.shape[-1]) - (x.shape[-1] - 1) / 2
    slope = (x @ time) / (time @ time)
    return np.hstack((x[:, :, -1], x.mean(axis=2), slope))


def metrics(pred, truth):
    d = np.asarray(pred, dtype=float) - np.asarray(truth, dtype=float)
    return {
        "rmse": float(np.sqrt(np.mean(d**2))),
        "nasa_score": float(np.expm1(np.where(d < 0, -d / 13, d / 10)).sum()),
    }


def fit_member(seed, x, y, vx, vy, *, extended=True):
    torch.manual_seed(seed)
    model = cnn(x.shape[1])
    optimizer = torch.optim.Adam(model.parameters(), lr=0.002)
    schedule = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, patience=3, factor=0.5
    )
    best = float("inf")
    for epoch in range(1, (MAX_EPOCHS if extended else 25) + 1):
        model.train()
        for idx in torch.randperm(len(x)).split(BATCH_SIZE):
            loss = torch.nn.functional.mse_loss(model(x[idx]), y[idx])
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            pred = torch.cat([model(batch) for batch in vx.split(BATCH_SIZE)])
            rmse = (pred.clamp(0, 125) - vy).square().mean().sqrt().item()
        if extended:
            schedule.step(rmse)
        if rmse < best:
            best, best_epoch, state = rmse, epoch, deepcopy(model.state_dict())
        elif epoch - best_epoch >= (PATIENCE if extended else 5):
            break
    return state, {
        "seed": seed,
        "epochs": epoch,
        "best_epoch": best_epoch,
        "validation_rmse": best,
    }


def train(subset):
    directory = model_dir(subset)
    directory.mkdir(exist_ok=True, parents=True)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    scaler, training, validation = prepare(cmapss.load(subset))
    joblib.dump(scaler, directory / "scaler.joblib")
    x, ends = windows(training, scaler)
    vx, vends = windows(validation, scaler)
    y = ends.rul.to_numpy(dtype=np.float32)
    vy = vends.rul.to_numpy(dtype=np.float32)

    start = perf_counter()
    baseline = HistGradientBoostingRegressor(random_state=42, early_stopping=False)
    baseline.fit(features(x), y)
    baseline_time = perf_counter() - start
    joblib.dump(baseline, directory / "baseline.joblib")
    states, members = [], []
    tensors = [torch.from_numpy(a) for a in (x, y, vx, vy)]
    original = directory / "v1"
    candidate = directory / "v2"
    for folder in (original, candidate):
        folder.mkdir(exist_ok=True)
    if not (original / "ensemble.pt").exists():
        torch.save(
            [fit_member(seed, *tensors, extended=False)[0] for seed in SEEDS],
            original / "ensemble.pt",
        )
    start = perf_counter()
    for seed in SEEDS:
        state, info = fit_member(seed, *tensors)
        states.append(state)
        members.append(info)
    cnn_time = perf_counter() - start
    torch.save(states, candidate / "ensemble.pt")
    validation_rmse = {
        folder.name: metrics(ensemble(vx, folder)[0], vy)["rmse"]
        for folder in (original, candidate)
    }
    selected = min(validation_rmse, key=validation_rmse.get)

    copyfile(directory / selected / "ensemble.pt", directory / "ensemble.pt")

    test, last = windows(cmapss.readings(subset, "test"), scaler, last_only=True)
    truth = cmapss.load_rul(subset).loc[last.unit].to_numpy()
    predictions = {
        "hist_gradient_boosting": baseline.predict(features(test)),
        "cnn_ensemble": ensemble(test, candidate)[0],
    }
    report = {
        "subset": subset,
        "window": WINDOW,
        "split_seed": 42,
        "baseline_seed": 42,
        "validation_units": sorted(map(int, validation.unit.unique())),
        "sensors": scaler.feature_names_in_.tolist(),
        "test_units": len(test),
        "members": members,
        "schedule": {
            "max_epochs": MAX_EPOCHS,
            "patience": PATIENCE,
            "plateau_patience": 3,
            "factor": 0.5,
        },
        "validation_ensemble_rmse": validation_rmse,
        "tool_ensemble": selected,
        "evaluated_ensemble": "v2",
        "training_seconds": {
            "hist_gradient_boosting": baseline_time,
            "cnn_ensemble": cnn_time,
        },
        "versions": {
            "python": platform.python_version(),
            **{
                name: version(name)
                for name in (
                    "torch",
                    "scikit-learn",
                    "pandas",
                    "numpy",
                    "mlflow",
                    "joblib",
                )
            },
        },
        "metrics": {
            name: {
                "uncapped": metrics(pred, truth),
                "capped_at_125": metrics(pred, truth.clip(max=125)),
            }
            for name, pred in predictions.items()
        },
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subset", default="FD001", choices=["FD001"])
    args = parser.parse_args()
    os.environ["MLFLOW_ALLOW_FILE_STORE"] = "true"
    mlflow.set_tracking_uri(Path("mlruns").resolve().as_uri())
    mlflow.set_experiment("rul")
    with mlflow.start_run(run_name=args.subset):
        mlflow.log_params(
            {
                "subset": args.subset,
                "seeds": SEEDS,
                "window": WINDOW,
                "max_epochs": MAX_EPOCHS,
                "batch_size": BATCH_SIZE,
                "split_seed": 42,
            }
        )
        report = train(args.subset)
        for name, scores in report["metrics"].items():
            for truth, values in scores.items():
                mlflow.log_metrics(
                    {f"{name}.{truth}.{k}": v for k, v in values.items()}
                )
        path = Path("results") / f"rul_{args.subset}.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(report, indent=2) + "\n")
        mlflow.log_artifact(str(path))
        print(
            json.dumps(
                {
                    k: report[k]
                    for k in ("validation_ensemble_rmse", "tool_ensemble", "metrics")
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
