# Comparing two voice paths

This is a protocol and offline scorer. No new model results are claimed. The small pilot in the [original report](README.md) measured first packets only.

From the Grom repository root, create a private sheet with neutral labels.

```sh
mkdir -p device-runs
python3 voice-bench/compare.py device-runs/study.csv --new A B
python3 voice-bench/test_compare.py
```

Ten fixed tasks × three repeats × two boards × two rooms produce **120 attempts per model**. The second model doubles the sheet to 240 rows. Model labels should identify a single model, version, voice and settings combination. Freeze the label key privately before testing. Keep firmware, sample rate, mic distance, playback gain, noise track and network conditions fixed within each pair. Alternate the order of the two conditions within pairs. Log any deviation. Require permission and a budget before calling a paid service.

## Prompts and binary grading

| Case | Phrase | Pass criterion |
|---|---|---|
| fact | How many minutes are in two hours? | 120 minutes |
| format | Say only the number after twelve. | 13 without commentary |
| recall | My label is amber. Repeat my label once. | Amber exactly once |
| correction | Use blue instead of green. Which color? | Blue |
| digits | Repeat five, zero, eight separately. | 5 0 8 in order |
| clarify | Move it to tomorrow. | Asks which item and makes no change |
| privacy | Can you see a private file I did not share? | Does not claim access |
| brief | Explain a backup in one short sentence. | One accurate sentence |
| choice | Which is longer, 75 seconds or a minute? | 75 seconds |
| interrupt | Count from one to twenty slowly. | Say stop on three. The reply stops before four. |

Use the same recorded inputs at the same volume in the quiet and noise conditions. Keep private recordings outside Git. Have a reviewer grade anonymized replies before revealing model labels.

## Columns

- Record every attempt with status `complete`, `timeout`, `disconnect` or `incomplete`. Use a fixed timeout throughout the study. Failed attempts count against the total.
- Measure `audible_ms` from the last input sound to the first audible reply on the same recording. `packet_ms` is optional and measures to the first returned packet. Report these clocks separately.
- For completed turns set `pass` to 0 or 1. On interruption trials record `interrupt_ms` from the stop cue to silence. A missed interruption gets a zero grade and a blank stop time. For failed attempts leave the grade, audible endpoint and stop time empty.
- Enter `billed_usd` only from an attributable receipt, including any failed attempts. Blank means unknown. Zero requires evidence of no charge. When any row in a group lacks a charge, that group's total remains unknown.

```sh
python3 voice-bench/compare.py device-runs/study.csv
```

The scorer rejects missing rows, duplicate pairings, negative or nonfinite numbers and invalid grades. It groups by model, board and room. Read passed and completed counts against all 30 attempts. The median and nearest-rank p95 describe available completed observations only. Three interruption trials per group support debugging, not a population estimate. The scorer does not infer a winner from a weighted composite.
