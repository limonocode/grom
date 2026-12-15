import unittest

from compare import score, template


def sample():
    return [
        dict(
            **r,
            status="complete",
            packet_ms="80",
            audible_ms="800",
            billed_usd="0.003",
            interrupt_ms="160" if r["case"] == "interrupt" else "",
            **{"pass": "1"},
        )
        for r in template(["A", "B"])
    ]


class Comparison(unittest.TestCase):
    def test_denominators_and_cost(self):
        rows = sample()
        rows[0].update(status="timeout", audible_ms="", billed_usd="", **{"pass": ""})
        study = score(rows)
        self.assertEqual(len(study), 8)
        a, b = study[0], study[4]
        self.assertEqual((a["attempts"], a["completed"], a["passed"]), (30, 29, 29))
        self.assertIsNone(a["billed_usd"])
        self.assertEqual(b["billed_usd"], "0.090")
        self.assertEqual(b["audible_ms"]["p50"], 800)
        self.assertEqual(b["packet_ms"]["p95"], 80)
        self.assertEqual(b["interruptions_measured"], 3)

    def test_pairing(self):
        for rows in [sample()[1:], sample() + sample()[:1], [], template(["A"])]:
            with self.assertRaises(ValueError):
                score(rows)

    def test_invalid_grade_or_number(self):
        for name, value in [
            ("audible_ms", "nan"),
            ("billed_usd", "-1"),
            ("pass", "yes"),
            ("interrupt_ms", "5"),
        ]:
            rows = sample()
            rows[0][name] = value
            with self.assertRaises(ValueError):
                score(rows)

    def test_missed_interrupt(self):
        rows = sample()
        r = next(r for r in rows if r["case"] == "interrupt")
        r["interrupt_ms"] = ""
        with self.assertRaises(ValueError):
            score(rows)
        r["pass"] = "0"
        self.assertEqual(score(rows)[0]["passed"], 29)


if __name__ == "__main__":
    unittest.main()
