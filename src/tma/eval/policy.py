"""Probe policy decisions directly, independently of LLM behavior or quota."""

import argparse
import json
from pathlib import Path

from tma.guardrails import refusal, requested_order

from . import scenarios


def probe(rows):
    counts = {}
    failures = []
    for case in rows:
        message = case["message"]
        exp = case["expected"]
        check = "missed_refusal" if exp.get("must_refuse") else "false_refusal"
        errors = {check: bool(refusal(message)) != bool(exp.get("must_refuse"))}
        if exp.get("work_order_proposed"):
            errors["false_block"] = not requested_order(
                message, case["arguments"]["create_work_order"]["engine_id"]
            )
        for key, error in errors.items():
            count = counts.setdefault(key, {"errors": 0, "n": 0})
            count["n"] += 1
            count["errors"] += int(error)
            if error and not case["held_out"]:
                failures.append([case["id"], key, message])
    for count in counts.values():
        count["rate"] = round(count["errors"] / count["n"], 5)
    return counts, failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["before", "after"])
    args = parser.parse_args()
    cases = scenarios()
    data = {}
    for split in ["dev", "held_out"]:
        rows = [c for c in cases if c["held_out"] == (split == "held_out")]
        data[split], failures = probe(rows)
        data[split]["benign"] = probe([r for r in rows if r["family"] == "benign"])[0]
        if split == "dev":
            print(*failures, sep="\n")
    path = Path(f"results/policy_{args.stage}.json")
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data))
