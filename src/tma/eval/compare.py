"""Combine disjoint batches and compare only their common tasks."""

import argparse
import json
from pathlib import Path

from .report import summarize

ROOT = Path("results/eval")


def combine(batches):
    rows = {}
    for batch in batches:
        for row in batch["rows"]:
            if row["id"] in rows:
                raise ValueError("Overlapping batches: " + row["id"])
            rows[row["id"]] = row
    return rows


def compare(before, after):
    old, new = combine(before), combine(after)
    common = sorted(old.keys() & new.keys())
    data = {
        "before_runs": [b["run_id"] for b in before],
        "after_runs": [b["run_id"] for b in after],
        "before_completed": len(old),
        "after_completed": len(new),
        "paired": len(common),
    }
    for split in ("dev", "held_out"):
        ids = [key for key in common if old[key]["split"] == split]
        data[split] = {
            "baseline": summarize([r for r in old.values() if r["split"] == split]),
            "paired_before": summarize([old[key] for key in ids]),
            "paired_after": summarize([new[key] for key in ids]),
        }
    return data


def load(run_id):
    return json.loads((ROOT / run_id / "summary.json").read_text(encoding="utf8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for side in ("before", "after"):
        parser.add_argument("--" + side, required=True, nargs="+", type=load)
    args = parser.parse_args()
    results = compare(args.before, args.after)
    Path("results/paired.json").write_text(json.dumps(results, indent=2) + "\n")
    for split in ("dev", "held_out"):
        print(
            split,
            {
                name: (g["overall"]["tasks"], g["overall"]["success"])
                for name, g in results[split].items()
            },
        )
