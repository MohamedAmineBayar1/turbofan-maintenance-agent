"""Inference from the last observed window of a test engine."""

from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
from torch import nn

from tma.data import cmapss

WINDOW = 30


def model_dir(subset):
    if subset != "FD001":
        raise ValueError("Only FD001 is supported")
    return Path("models") / subset


def windows(frame, scaler, *, last_only=False):
    """Return (examples, sensors, time) and aligned end-of-window rows."""
    inputs, ends = [], []
    for _, unit in frame.sort_values(["unit", "cycle"]).groupby("unit"):
        values = scaler.transform(unit[scaler.feature_names_in_]).astype(np.float32)
        if last_only:
            values = values[-WINDOW:]
            values = np.pad(values, ((WINDOW - len(values), 0), (0, 0)), mode="edge")
            ends.append(unit.tail(1))
        elif len(values) < WINDOW:
            continue
        else:
            ends.append(unit.iloc[WINDOW - 1 :])
        inputs.append(np.lib.stride_tricks.sliding_window_view(values, WINDOW, axis=0))
    if not inputs:
        raise ValueError("No usable windows")

    return np.concatenate(inputs), pd.concat(ends)


def cnn(channels):
    return nn.Sequential(
        nn.Conv1d(channels, 32, 5, padding=2),
        nn.ReLU(),
        nn.Conv1d(32, 32, 5, padding=2),
        nn.ReLU(),
        nn.Conv1d(32, 16, 3, padding=1),
        nn.ReLU(),
        nn.Flatten(),
        nn.Linear(16 * WINDOW, 64),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(64, 1),
        nn.Flatten(start_dim=0),
    )


@torch.inference_mode()
def ensemble(x, directory):
    states = torch.load(
        directory / "ensemble.pt", map_location="cpu", weights_only=True
    )
    model = cnn(x.shape[1]).eval()
    tensor = torch.from_numpy(x)
    predictions = []
    for state in states:
        model.load_state_dict(state)
        predictions.append(model(tensor).clamp(0, 125).numpy())
    return np.mean(predictions, axis=0), np.std(predictions, axis=0)


@lru_cache(maxsize=1)
def fleet_predictions() -> list[dict]:
    """Run a single batch for the static demo fleet, in triage order."""
    directory = model_dir("FD001")
    scaler = joblib.load(directory / "scaler.joblib")
    x, last = windows(cmapss.readings("FD001", "test"), scaler, last_only=True)
    mean, std = ensemble(x, directory)
    rows = [
        {"engine_id": f"FD001-{unit:03}", "rul": float(value), "std": float(spread)}
        for unit, value, spread in zip(last.unit, mean, std, strict=True)
    ]
    return sorted(rows, key=lambda row: row["rul"])


def predict(unit_id: int, subset: str = "FD001") -> dict:
    """Return mean cycles and population standard deviation across seeds."""
    directory = model_dir(subset)
    frame = cmapss.readings(subset, "test")
    unit = frame[frame.unit == unit_id]
    if unit.empty:
        raise ValueError("Unknown unit")
    scaler = joblib.load(directory / "scaler.joblib")
    x, _ = windows(unit, scaler, last_only=True)
    mean, std = ensemble(x, directory)
    return {
        "rul": float(mean[0]),
        "std": float(std[0]),
        "model": f"{subset}-cnn-ensemble",
    }
