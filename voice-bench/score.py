"""Recompute the published voice observations or score one physical device run."""

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def read_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def timing(value):
    ms = float(value)
    if not math.isfinite(ms) or ms < 0:
        raise ValueError("Expected finite nonnegative milliseconds")
    return ms


def summary(samples):
    if not samples:
        return "No completed turns"
    ordered = sorted(samples)
    n = len(ordered)
    p90 = ordered[math.ceil(0.90 * n) - 1]
    p95 = ordered[math.ceil(0.95 * n) - 1]
    return f"median {median(ordered):g} ms, p90 {p90:g} ms, p95 {p95:g} ms"


def score_device(rows):
    if not rows:
        raise ValueError("Empty run")
    samples = []
    for index, row in enumerate(rows, start=1):
        if row["turn"] != str(index):
            raise ValueError("Use consecutive turn numbers starting at 1")
        start, end = row["speech_end_ms"], row["audible_start_ms"]
        if row["status"] in {"timeout", "disconnect", "incomplete"}:
            if start:
                timing(start)
            if end:
                timing(end)
            continue
        if row["status"] != "complete":
            raise ValueError(f"Unknown status at turn {index}")
        elapsed = timing(end) - timing(start)
        if elapsed < 0:
            raise ValueError(f"First sound precedes end of input at turn {index}")
        samples.append(round(elapsed, 3))
    return f"Device | {len(samples)}/{len(rows)} complete | {summary(samples)}"


def published():
    rows = read_rows(ROOT / "results/captions.csv")
    samples = [timing(r["first_packet_ms"]) for r in rows if r["status"] == "complete"]
    matches = sum(r["captions_match"] == "true" for r in rows)
    print(
        f"Live pilot | {matches}/{len(rows)} captions matched | median {median(samples):g} ms"
    )
    probes = read_rows(ROOT / "results/probes.csv")
    searches = [r for r in probes if r["case"] == "V8"]
    hits = sum(r["search_event"] == "true" for r in searches)
    print(
        f"Voice probes | {len(probes)} connections | {hits}/{len(searches)} search markers"
    )
    data = json.loads((ROOT / "loopback/sample.json").read_text(encoding="utf-8"))
    times = [timing(v) for v in data["first_packet_ms"]]
    print(f"Local mock | {len(times)} turns | {summary(times)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--device", type=Path, help="One device and one recording protocol"
    )
    args = parser.parse_args()
    if args.device:
        try:
            print(score_device(read_rows(args.device)))
        except (OSError, KeyError, TypeError, ValueError) as error:
            parser.error(str(error))
    else:
        published()
