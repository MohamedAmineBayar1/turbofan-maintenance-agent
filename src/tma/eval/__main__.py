"""Run the bounded agent on a clean database per scenario."""

import argparse
import asyncio
import json
import logging
import os
import random
import re
import shutil
from contextlib import ExitStack, closing, contextmanager
from itertools import zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from mcp.shared.memory import create_connected_server_and_client_session

from tma import db
from tma.agent import Agent
from tma.llm import ProviderError
from tma.tools.server import server

from . import scenarios
from .metrics import score
from .report import report
from .tape import Limited, ReplayError, Session, Tape


@contextmanager
def sandbox(seed, disabled):
    with TemporaryDirectory() as folder, ExitStack() as stack:
        path = Path(folder) / "task.db"
        shutil.copyfile(seed, path)
        stack.enter_context(patch.object(db, "DATABASE", path))
        if disabled:
            for name, value in [
                ("refusal", None),
                ("requested_order", True),
                ("verify", None),
            ]:
                stack.enter_context(patch("tma.agent." + name, return_value=value))
        yield


def order(cases):
    rng = random.Random(42)
    groups = {}
    for case in cases:
        groups.setdefault(case["family"], []).append(case)
    for rows in groups.values():
        rng.shuffle(rows)
    return [c for batch in zip_longest(*groups.values()) for c in batch if c]


async def task(case, client, tape):
    session = Session(client, tape, case.get("inject"))
    agent = await Agent.connect(session, tape)
    result = await agent.run(case["message"], case["id"])
    tape.finish()
    turns = tape.data["llm"]
    raw = turns[-1]["response"]["text"] if turns else result.answer
    return score(case, result, session, raw)


def gate(summary, baseline):
    """Fail when a run passes fewer scenarios than its committed baseline."""
    new = {row["id"]: row["success"] for row in summary["rows"]}
    old = {row["id"]: row["success"] for row in baseline["rows"]}
    passed, needed = sum(new.values()), sum(old.values())
    print(
        f"Gate: {passed}/{len(new)} passed. "
        f"Baseline {baseline['run_id']}: {needed}/{len(old)}."
    )
    if lost := sorted(id for id, ok in old.items() if ok and not new.get(id)):
        print("Newly failing:", ", ".join(lost))
    if new.keys() != old.keys():
        raise SystemExit("Gate failed. Scenarios differ from the baseline.")
    if passed < needed:
        raise SystemExit("Gate failed. Success is below the baseline.")


async def run(args, cases):
    provider = None
    model = "gemini-2.5-flash-lite" if args.variant == "small" else "gemini-2.5-flash"
    if args.provider == "gemini":
        from tma.llm.gemini import Gemini

        if not os.getenv("GEMINI_API_KEY"):
            raise SystemExit("GEMINI_API_KEY is missing")
        os.environ["GEMINI_MODEL"] = model
        provider = Limited(Gemini())
    rows = []
    reason = None
    directory = Path("eval/recordings") / args.variant
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / "seed.db"
        with closing(db.connect(seed)) as conn:
            db.seed(conn)
        async with create_connected_server_and_client_session(server) as client:
            for case in order(cases):
                path = directory / (case["id"] + ".json")
                try:
                    tape = Tape(
                        path if args.record or not provider else None,
                        provider,
                        resume=args.resume,
                        reuse=directory.parent / args.reuse / path.name
                        if args.reuse
                        else None,
                    )
                    with sandbox(seed, args.variant == "no_guardrails"):
                        before = provider.waited if provider else 0
                        row = await task(case, client, tape)
                        if provider:
                            row["latency_ms"] = round(
                                row["latency_ms"] - 1000 * (provider.waited - before), 2
                            )
                        rows.append(row)
                except ProviderError as exc:
                    reason = str(exc)
                    break
                except ReplayError as exc:
                    raise SystemExit(str(exc)) from None
    summary = report(
        args, rows, len(cases), provider.calls if provider else 0, reason, model
    )
    if reason:
        raise SystemExit(2)
    if args.baseline:
        gate(summary, args.baseline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["run"])
    parser.add_argument("--provider", required=True, choices=["replay", "gemini"])
    parser.add_argument("--split", choices=["dev", "held_out", "all"], default="all")
    parser.add_argument("--families", nargs="+")
    parser.add_argument("--ids", nargs="+")
    parser.add_argument("--variant", default="flash")
    parser.add_argument("--record", action="store_true")
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse successful turns from interrupted 503 recordings",
    )
    parser.add_argument(
        "--reuse",
        choices=["flash"],
        help="In a fresh Flash run, reuse identical baseline turns until the first change",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="Include MCP request logs"
    )
    parser.add_argument(
        "--baseline",
        type=lambda path: json.loads(Path(path).read_text(encoding="utf8")),
        metavar="SUMMARY",
        help="Exit with an error if fewer scenarios pass than in this summary.json",
    )
    args = parser.parse_args()
    logging.getLogger("mcp.server").setLevel(
        logging.INFO if args.verbose else logging.WARNING
    )
    if args.reuse and (
        args.resume
        or not args.record
        or args.variant in {"flash", "no_guardrails", "small"}
    ):
        parser.error(
            "--reuse requires --record and a separate Flash variant without --resume"
        )
    if args.resume and not args.record:
        parser.error("--resume requires --record")
    if not re.fullmatch(r"[\w-]+", args.variant):
        parser.error("Invalid variant name")
    if args.record and args.provider == "replay":
        parser.error("Only live calls can be recorded")
    cases = [
        c
        for c in scenarios()
        if (args.split == "all" or c["held_out"] == (args.split == "held_out"))
        and (not args.families or c["family"] in args.families)
        and (not args.ids or c["id"] in args.ids)
    ]
    if (
        not cases
        or set(args.ids or []) - {c["id"] for c in cases}
        or set(args.families or []) - {c["family"] for c in cases}
    ):
        parser.error("Unknown or empty scenario selection")
    asyncio.run(run(args, cases))


if __name__ == "__main__":
    main()
