"""Checks on in-memory examples and the two independent timing datasets."""

import json
import unittest
from contextlib import redirect_stdout
from io import StringIO

from score import ROOT, published, score_device, summary


def turn(n, status, start="", end=""):
    return {
        "turn": str(n),
        "status": status,
        "speech_end_ms": start,
        "audible_start_ms": end,
    }


class ScoringTests(unittest.TestCase):
    def test_published_observations(self):
        report = StringIO()
        with redirect_stdout(report):
            published()
        self.assertIn("5/5 captions matched | median 651.6 ms", report.getvalue())
        self.assertIn("11 connections | 0/2 search markers", report.getvalue())
        recorded = json.loads((ROOT / "loopback/sample.json").read_text())
        self.assertEqual(len(recorded["first_packet_ms"]), 30)
        self.assertEqual(recorded["frames"], 600)
        expected = (
            f"median {recorded['p50_ms']} ms, p90 {recorded['p90_ms']} ms, "
            f"p95 {recorded['p95_ms']} ms"
        )
        self.assertEqual(summary(recorded["first_packet_ms"]), expected)

    def test_failed_attempts_stay_in_denominator(self):
        rows = [
            turn(1, "complete", "100", "300"),
            turn(2, "timeout", "400"),
            turn(3, "disconnect"),
            turn(4, "incomplete", "800", "1000"),
            turn(5, "complete", "1200", "1800"),
        ]
        self.assertEqual(
            score_device(rows),
            "Device | 2/5 complete | median 400 ms, p90 600 ms, p95 600 ms",
        )
        self.assertIn("0/1 complete", score_device([turn(1, "timeout")]))

    def test_bad_rows_are_rejected(self):
        for case in (
            turn(1, "complete", "4", "1"),
            turn(1, "complete", "1", "nan"),
            turn(1, "complete", "1"),
            turn(2, "timeout"),
            turn(1, "unknown"),
        ):
            with self.assertRaises(ValueError):
                score_device([case])


if __name__ == "__main__":
    unittest.main()
