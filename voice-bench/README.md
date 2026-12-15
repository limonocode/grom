# Grom Voice Bench

[New paired protocol](PAIRED.md) · [Generate and score a comparison](compare.py) · [Automated checks](test_compare.py)

How long does a listener wait, and what can a developer actually verify? These experiments record different parts of a voice turn. The measurements have separate clocks and should stay separate.

[Device demo](../README.md) · [Live caption data](results/captions.csv) · [Probe data](results/probes.csv) · [30-turn local check](loopback/) · [Scoring tool](score.py)

## Live voice pilot

On December 12, 2026, a virtual board sent five synthetic Russian WAV files to a Grom gateway connected to `grok-voice-3.0` with the Carina voice. The virtual client measured from the end of input to the first returned binary audio packet. No physical speaker was involved.

| Turn | Prompt topic | First packet | Received frames |
|---|---|---:|---:|
| 1 | Greeting | 651.6 ms | 22 |
| 2 | Addition | 711.8 ms | 16 |
| 3 | Capital of France | 533.7 ms | 11 |
| 4 | Color of grass | 573.5 ms | 16 |
| 5 | Word repetition | 904.7 ms | 16 |

**Median 651.6 ms.** The client received final captions matching both transcript streams on all five turns. This checks delivery. Recognition accuracy requires a reference transcript and separate grading.

These rows describe one completed captions run. An earlier exploratory run timed out on turn four. The inputs and time limits changed between runs, so the five completions cannot establish a general success rate or the effect of any single change. The CSV contains a numerical extract. Audio and conversation text are omitted.

## Nine live API probes

The first run used ten connections because V5 opened two. One additional connection repeated V8. The [probe implementation](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/server/tools/voice_bench/probes.py) records time from the start of response capture. For V5 and V6 the client sends a WAV. The other speaking probes start from text. The socket duration includes connected time, which has a different meaning from either response latency or billed usage.

| Probe | What happened | What to investigate |
|---|---|---|
| V1 · Instructions | The two replies contained the requested codewords in sequence. | Test longer contexts after changing instructions. |
| V2 · Delayed result | The original and follow-up replies completed. | Check for repeated delivery after reconnect. |
| V3 · Interruption | Cancellation succeeded and a new reply completed. | Listen for stale audio on a physical speaker. |
| V4 · Transcript | Text arrived before audio. The requested emoji was absent from the transcript. | Check visible text and spoken output independently. |
| V5 · Reasoning | The first audio packet arrived after 1,053.7 ms with reasoning off and 889.2 ms with high reasoning. | One pair gives no reliable speed ranking. |
| V6 · Codec | The returned Opus packets each represented 10 ms. | Confirm repacking for the board. |
| V7 · Voice | The provider acknowledged Eve. A second response completed. | Verify the audible voice separately. |
| V8 · Search | Both attempts produced audio. Neither yielded a verified search marker. | Check tool events and citations independently of speech. |
| V9 · Silence | The socket stayed connected for 91.299 seconds before the client closed it. | Reconcile usage with the provider separately. |

In V8, the client requested a recent NASA release. A spoken answer by itself cannot establish that the tool ran. The first attempt and the more detailed retry both recorded `search_event=false`. Missing evidence also cannot establish that no search occurred. Separate direct API requests returned search events and citations outside this voice path.

The [probe CSV](results/probes.csv) retains both V8 attempts. Blank fields mean the measurement did not apply or was unavailable. The [server guide](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/docs/VOICE-BENCH.md) describes the simulator and opt-in paid probes. The checks in this repository make no paid requests.

## Reproduce the summaries

From the repository root, run the following commands with Python 3.11 or newer.

```sh
python3 voice-bench/score.py
python3 voice-bench/test_score.py
```

The scorer reads both CSVs and [the local run](loopback/sample.json). The [loopback instructions](loopback/) explain how to repeat all 30 turns. That test uses a mock chime and measures local transport only. Hardware and model performance cannot be inferred from its speed.

## Physical turn protocol

**Pending hardware run.** Collect 30 consecutive attempts per device and condition. Use one recording clock for the end of human speech and the first audible response. Preserve failed attempts in order. Separate quiet and noisy rooms and keep intentional interruption tests separate. Record the firmware, voice model, network conditions and room setup alongside each run. Keep personal audio and transcripts private.

Use one CSV per device. The example below is fictional and shows the file format only. Time values are milliseconds from the same recording.

```csv
turn,status,speech_end_ms,audible_start_ms
1,complete,1000,1900
2,timeout,3500,
3,disconnect,,
4,incomplete,6500,7400
```

```sh
python3 voice-bench/score.py --device device-runs/example.csv
```

The scorer checks consecutive numbering and valid endpoints, reports the number of completed attempts out of all attempts and computes the median plus nearest-rank p90 and p95 on completed turns only. With no completions it reports no timing. Packet arrivals do not belong in this file. For server diagnostics use the [five timing marks](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/docs/VOICE-BENCH.md#timing-a-physical-turn).

The separate [Alice pilot](https://github.com/limonocode/grok-builder-skills/tree/main/benchmarks/voice-deadline/results/2026-12-09) compares two text models against a smart-speaker webhook deadline and includes per-request costs. Its results are independent of these Grok Voice trials.
