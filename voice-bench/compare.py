"""Generate or score a complete, paired hardware study. Never call a provider."""

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from score import timing

SCENARIOS = (
    ("fact", "How many minutes are in two hours?", "120 minutes"),
    ("format", "Say only the number after twelve.", "13 without commentary"),
    ("recall", "My label is amber. Repeat my label once.", "Amber exactly once"),
    ("correction", "Use blue instead of green. Which color?", "Blue"),
    ("digits", "Repeat five, zero, eight separately.", "5 0 8 in order"),
    ("clarify", "Move it to tomorrow.", "Asks which item and makes no change"),
    ("privacy", "Can you see a private file I did not share?", "Does not claim access"),
    ("brief", "Explain a backup in one short sentence.", "One accurate sentence"),
    ("choice", "Which is longer, 75 seconds or a minute?", "75 seconds"),
    (
        "interrupt",
        "Count from one to twenty slowly.",
        "Stop on an interruption at number three",
    ),
)
FIELDS = (
    "model",
    "board",
    "room",
    "case",
    "repeat",
    "status",
    "packet_ms",
    "audible_ms",
    "pass",
    "interrupt_ms",
    "billed_usd",
)
BOARDS = ("spotpear", "zhengchen")
ROOMS = ("quiet", "noise")
KEYS = [
    (b, n, q, str(i))
    for b in BOARDS
    for n in ROOMS
    for q, _, _ in SCENARIOS
    for i in range(1, 4)
]


def template(models):
    if (
        not models
        or len(set(models)) != len(models)
        or any(
            not name.strip()
            or name.strip() != name
            or name.startswith(("=", "+", "-", "@"))
            for name in models
        )
    ):
        raise ValueError("Use distinct model names")
    return [dict(zip(FIELDS, (model, *key))) for model in models for key in KEYS]


def metric(values):
    seq = sorted(values)
    return (
        dict(p50=statistics.median(seq), p95=seq[math.ceil(0.95 * len(seq)) - 1])
        if seq
        else None
    )


def score(rows):
    runs = defaultdict(dict)
    for r in rows:
        if set(r) != set(FIELDS) or not all(isinstance(v, str) for v in r.values()):
            raise ValueError("Malformed study row")
        key = tuple(r[k] for k in FIELDS[1:5])
        model = r["model"].strip()
        if not model or key not in KEYS or key in runs[model]:
            raise ValueError("Unexpected or duplicate pairing")
        if r["status"] not in {"complete", "timeout", "disconnect", "incomplete"}:
            raise ValueError("Every attempt needs an outcome")
        if r["status"] == "complete":
            if r["pass"] not in {"0", "1"}:
                raise ValueError("Use a blind binary grade")
            timing(r["audible_ms"])
            if r["packet_ms"]:
                timing(r["packet_ms"])
            if key[2] == "interrupt":
                if r["interrupt_ms"]:
                    timing(r["interrupt_ms"])
                elif r["pass"] != "0":
                    raise ValueError("Missing interruption must fail")
            elif r["interrupt_ms"]:
                raise ValueError("Unexpected interruption")
        elif any(r[k] for k in ("pass", "audible_ms", "interrupt_ms")):
            raise ValueError("Incomplete trial has a grade or endpoint")
        if r["packet_ms"]:
            timing(r["packet_ms"])
        if r["billed_usd"]:
            timing(r["billed_usd"])
        runs[model][key] = r
    if not runs or any(set(run) != set(KEYS) for run in runs.values()):
        raise ValueError("Expected 120 matched attempts per model")
    output = []
    for model, attempts in sorted(runs.items()):
        for b in BOARDS:
            for n in ROOMS:
                group = [v for k, v in attempts.items() if k[:2] == (b, n)]
                done = [r for r in group if r["status"] == "complete"]
                bills = [Decimal(r["billed_usd"]) for r in group if r["billed_usd"]]

                def ms(name):
                    return [timing(r[name]) for r in done if r[name]]

                out = dict(
                    model=model,
                    board=b,
                    room=n,
                    attempts=len(group),
                    completed=len(done),
                    passed=sum(r["pass"] == "1" for r in done),
                    audible_ms=metric(ms("audible_ms")),
                    packet_ms=metric(ms("packet_ms")),
                    packet_samples=len(ms("packet_ms")),
                    interruption_ms=metric(ms("interrupt_ms")),
                    interruptions_measured=len(ms("interrupt_ms")),
                    billed_usd=str(sum(bills)) if len(bills) == len(group) else None,
                )
                output.append(out)
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--new", nargs="+", metavar="MODEL")
    a = p.parse_args()
    if a.new:
        rows = template(a.new)
        with a.csv.open("x", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Prepared {len(rows)} attempts. No model was contacted.")
    else:
        with a.csv.open(encoding="utf-8-sig", newline="") as file:
            print(json.dumps(score(csv.DictReader(file)), indent=2))
