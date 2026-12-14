"""Run from grom-server 249477b, inside server/, with development dependencies."""

import asyncio
import json
import statistics
import sys
from pathlib import Path


async def check():
    suite = Path.cwd().parent / "e2e"
    if not (suite / "test_e2e.py").is_file() or not Path("grokboard").is_dir():
        raise SystemExit("Run inside the server/ directory of the Grom Server checkout.")
    sys.path.insert(0, str(suite))
    from test_e2e import running

    fixtures = ("hello", "weather", "remember", "stop")
    timings = []
    frames = 0
    async with running(backend="mock") as board, board.talk():
        for i in range(30):
            await board.speak(fixtures[i % len(fixtures)], pace=False)
            reply = await board.listen()
            if not reply["nonzero"] or reply["frames"] != 20 or reply["samples"] != 28800:
                raise RuntimeError(f"Turn {i + 1} returned silent or incomplete audio")
            timings.append(reply["first_ms"])
            frames += reply["frames"]
    ordered = sorted(timings)
    return {
        "scope": "loopback mock, listen stop to first packet",
        "clients": 1,
        "turns": len(timings),
        "fixture_cycle": fixtures,
        "paced_input": False,
        "frames": frames,
        "p50_ms": round(statistics.median(ordered), 2),
        "p90_ms": ordered[(len(ordered) * 90 - 1) // 100],
        "p95_ms": ordered[(len(ordered) * 95 - 1) // 100],
        "first_packet_ms": timings,
    }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(check()), indent=2))
