"""Load NASA C-MAPSS trajectories and cycle-level remaining useful life."""

from pathlib import Path

import pandas as pd

ROOT = Path("data/raw/cmapss")
COLUMNS = [
    "unit",
    "cycle",
    *(f"setting_{i}" for i in range(1, 4)),
    *(f"sensor_{i}" for i in range(1, 22)),
]


def load_rul(subset: str, root: Path = ROOT) -> pd.Series:
    """Uncapped remaining cycles at test cutoff, indexed by one-based unit."""
    values = pd.read_csv(root / f"RUL_{subset}.txt", sep=r"\s+", header=None)[0]
    values.index = pd.RangeIndex(1, len(values) + 1, name="unit")
    return values.rename("rul")


def readings(subset: str, split: str = "train", root: Path = ROOT) -> pd.DataFrame:
    """Read telemetry without opening the ground-truth file."""
    if subset not in {"FD001", "FD002", "FD003", "FD004"} or split not in {
        "train",
        "test",
    }:
        raise ValueError("Expected FD001-FD004 and train or test")
    frame = pd.read_csv(root / f"{split}_{subset}.txt", sep=r"\s+", header=None)
    frame.columns = COLUMNS
    return frame


def load(subset: str, split: str = "train", root: Path = ROOT) -> pd.DataFrame:
    """Add capped targets to train or test trajectories for FD001 through FD004."""
    frame = readings(subset, split, root)
    remaining = frame.groupby("unit")["cycle"].transform("max") - frame["cycle"]
    if split == "test":
        offsets = frame["unit"].map(load_rul(subset, root))
        if offsets.isna().any():
            raise ValueError("Missing test RUL for one or more units")
        remaining += offsets
    frame["rul"] = remaining.clip(upper=125)
    return frame
