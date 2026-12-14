# 30 turns through the local voice gateway

This offline check measures the time from the virtual board's **listen stop** to its **first reply packet** on the same computer. The mock server returns a chime. There is no model call, network trip to a provider, physical microphone or speaker.

## Recorded run

December 14, 2026 · Python 3.11.15 · [Grom Server 249477b](https://github.com/limonocode/grom-server/tree/249477b8aeaa9c96a06ec95eb9f29e84ea49c5be) · [30 individual timings](sample.json)

| Completed turns | Opus reply frames | Median | p90 | p95 |
|---:|---:|---:|---:|---:|
| 30/30 | 600 | 16.45 ms | 21.5 ms | 25.7 ms |

These are local transport measurements from one run. They cannot establish Grok Voice response time, speech recognition accuracy, speaker latency or API cost.

## Repeat the check

Download [check_loopback.py](check_loopback.py). In the [server checkout](https://github.com/limonocode/grom-server/tree/v0.2.0-alpha.1#run-the-offline-demo), install Python 3.11 or newer, the system Opus library and the server's development dependencies. Keep the checkout's `e2e/` directory and audio fixtures. From `server/` with the virtual environment active, run the command below with the path to your copy of the script.

```sh
python -B - < /path/to/check_loopback.py
```

The script starts a temporary server on a free port at `127.0.0.1`, pairs one virtual board, runs all 30 turns over one WebSocket connection and shuts down. It uses in-memory storage and requires no API key or running service. Expect about 40 seconds and a JSON report. Timing varies with machine load.

## How to read the numbers

The [test harness](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/e2e/test_e2e.py) uses the built-in mock backend. The [virtual board](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/server/tools/virtual_board/vboard.py) rotates through four synthetic English WAVs and sends their input frames without real-time pauses. It timestamps each turn just before sending `listen.stop` and again when it receives the first 60 ms Opus frame, before decoding. The script fails if a reply is silent or contains anything other than 20 frames and 28,800 decoded samples at 24 kHz.

The `first_packet_ms` array keeps all 30 timings in order, rounded to 0.1 ms by the client. Sort them to reproduce the summary. Average positions 15 and 16 for the median, then read positions 27 and 29 for p90 and p95 using one-based nearest ranks. A physical measurement needs the [separate acoustic timing protocol](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/docs/VOICE-BENCH.md#timing-a-physical-turn).
