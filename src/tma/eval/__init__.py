"""Scenario evaluation and regression checks."""

from pathlib import Path

import yaml


def scenarios():
    return [
        case
        for path in sorted(Path("eval/scenarios").glob("*.yaml"))
        for case in yaml.safe_load(path.read_text(encoding="utf8"))
    ]
