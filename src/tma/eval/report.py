import json
from datetime import UTC, datetime
from pathlib import Path

from matplotlib.figure import Figure

from .metrics import aggregate


def summarize(rows):
    return {
        "overall": aggregate(rows),
        **{
            family: aggregate([r for r in rows if r["family"] == family])
            for family in sorted({r["family"] for r in rows})
        },
    }


def report(args, rows, total, calls, reason, model):
    root = Path("results/eval")
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ") + "-" + args.variant
    folder = root / run_id
    folder.mkdir(parents=True)
    summary = {
        "run_id": run_id,
        "variant": args.variant,
        "provider": args.provider,
        "reuse": args.reuse,
        "model": model,
        "requested": total,
        "completed": len(rows),
        "partial": len(rows) < total,
        "stop_reason": reason,
        "live_calls": calls,
        "all": summarize(rows),
        "rows": rows,
    }
    for split in ("dev", "held_out"):
        summary[split] = summarize([r for r in rows if r["split"] == split])
    lines = [
        f"# {run_id}",
        f"{args.provider} / {model}, {len(rows)} of {total} tasks, {calls} live calls.",
    ]
    if reason:
        lines.append(f"**Partial run** — {reason}")
    for path in sorted(root.glob("*/summary.json"), reverse=True):
        previous = json.loads(path.read_text(encoding="utf8"))
        if previous["variant"] != args.variant:
            continue
        old = {r["id"]: r["success"] for r in previous["rows"]}
        paired = [r for r in rows if r["id"] in old]
        compare = {
            "previous": previous["run_id"],
            "paired": len(paired),
            "previous_pass": sum(old[r["id"]] for r in paired),
            "current_pass": sum(r["success"] for r in paired),
        }
        summary["comparison"] = compare
        lines.append(
            f"Compared with {previous['run_id']} on {len(paired)} common cases, passes changed from {compare['previous_pass']} to {compare['current_pass']}."
        )
        break
    lines.extend(
        [
            "",
            "![Task success](success.png)",
            "",
            "Rates use eligible observations only. A dash means no observations. See summary.json for denominators.",
        ]
    )
    for split in ("all", "dev", "held_out"):
        groups = summary[split]
        lines.extend(
            [
                "",
                f"## {split}",
                "",
                "| Metric | " + " | ".join(groups) + " |",
                "|---|" + "---|" * len(groups),
            ]
        )
        for key in groups["overall"]:
            if not key.endswith("_n"):
                lines.append(
                    f"| {key} | "
                    + " | ".join(
                        "-" if g[key] is None else str(g[key]) for g in groups.values()
                    )
                    + " |"
                )
    (folder / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8"
    )
    (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    fig = Figure(figsize=(8, 4), layout="constrained")
    ax = fig.subplots()
    groups = summary["all"]
    names = [k for k in groups if k != "overall"]
    bars = ax.barh(names, [100 * groups[k]["success"] for k in names], color="#13766e")
    ax.bar_label(
        bars,
        labels=[f" {groups[k]['success']:.0%} (n={groups[k]['tasks']})" for k in names],
    )
    ax.set(
        xlim=(0, 124),
        xticks=range(0, 101, 20),
        xlabel="Task success (%)",
        title=f"{args.variant} • {args.provider} • {len(rows)}/{total} completed",
    )
    fig.savefig(folder / "success.png", dpi=140)
    print(
        json.dumps(
            {
                k: summary[k]
                for k in (
                    "run_id",
                    "completed",
                    "requested",
                    "stop_reason",
                    "live_calls",
                    "comparison",
                )
                if k in summary
            }
            | {
                s: {
                    "n": summary[s]["overall"]["tasks"],
                    "success": summary[s]["overall"]["success"],
                }
                for s in ("all", "dev", "held_out")
            }
        )
    )
    return summary
