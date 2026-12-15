# Grom

**Talk to Grok on an ESP32-S3.** A self-hosted gateway streams microphone audio to the Grok Voice API and sends speech and captions back to the round SpotPear or square Zhengchen. The API key stays on your server.

[Server](https://github.com/limonocode/grom-server) · [Firmware](https://github.com/limonocode/grom-firmware) · [Voice measurements](voice-bench/) · [Run the checks without a board](#try-it-locally) · [Test runs](https://github.com/limonocode/grom/actions/workflows/checks.yml)

Both physical prototypes played replies in individual sessions. In a [five-turn test](voice-bench/#live-voice-pilot) with Grok Voice, a virtual client received the first audio packet a median of **651.6 ms** after the input file ended. We still need to measure when sound reaches the listener.

## Ask in one room, pick up the answer in another

You ask when an exhibit opens and leave the room before the answer is ready. In this simulation, the first board disconnects. The server finishes the lookup and saves the answer with its source. You can ask for it on the second board.

[![Simulation of a round device asking when an exhibit opens and a square device retrieving the answer after a disconnect](media/demo.gif)](media/demo.mp4)

*14-second silent simulation. The displays use the [firmware renderer](https://github.com/limonocode/grom-firmware/blob/v0.2.0-alpha.2/firmware/test/host/render.c). The example uses a scripted lookup. Physical testing of this two-device sequence is still pending.*

## What has been tested

| Setting | Observation | How to check it |
|---|---|---|
| Physical prototypes | Both boards produced audible replies in separate sessions. A voice command lowered the SpotPear volume. Some connections ended early. | Owner observations on localized builds, December 13, 2026. The public releases contain English source code. |
| Live Grok Voice with a virtual client | Five synthetic Russian turns completed. The median time from the end of the input file to the first audio packet was **651.6 ms**. | [Five measurements](voice-bench/results/captions.csv) · [Method and limits](voice-bench/#live-voice-pilot) |
| Server handoff with simulated devices | Both directions passed. A repeated tool call produced one lookup. Revoking the originating device before completion blocked delivery. | [Run the handoff check](check_handoff.py) |
| Local voice gateway | One virtual client completed **30/30** turns and decoded 600 Opus frames from the mock server. | [Loopback test and timings](voice-bench/loopback/) |

Live sessions send audio to the voice provider and can incur charges. The checks below run without a key, a microphone or a device.

## Try it locally

Use Python 3.11 or newer to recompute the timings from the recorded data. The first line should read `Live pilot | 5/5 captions matched | median 651.6 ms`.

```sh
git clone https://github.com/limonocode/grom.git
cd grom
python3 voice-bench/score.py
python3 voice-bench/test_score.py
```

To run the two device checks, install the system Opus library (`libopus0` on Debian or Ubuntu, `opus` with Homebrew). Continue from the same directory on macOS or Linux.

```sh
git clone --branch v0.2.0-alpha.1 --depth 1 https://github.com/limonocode/grom-server.git
python3 -m venv .venv
. .venv/bin/activate
cd grom-server/server
python -m pip install ".[dev]"
python -B - < ../../check_handoff.py
python -B - < ../../voice-bench/loopback/check_loopback.py
```

The first check prints two PASS lines. It pairs two profiles to one test owner and a control device to another. Each direction runs once with normal access and once with access revoked while the lookup is pending. The second check starts a local WebSocket server and prints one JSON report after about 40 seconds.

For a visual walkthrough, [run the dashboard demo](https://github.com/limonocode/grom-server/tree/v0.2.0-alpha.1#run-the-offline-demo). For hardware, read the [board profiles and recovery instructions](https://github.com/limonocode/grom-firmware) before flashing.

## Start with your own setup

| Goal | Start here |
|---|---|
| Review agent updates or prepare a draft in an existing Grok Bot chat on a Mac | [Grom Desk](https://github.com/limonocode/grom-desk) · [Voice Dock](https://github.com/limonocode/grom-desk#voice-dock) |
| Set up the experimental Primary Bot return path | [MCP guide](https://github.com/limonocode/grom-desk/blob/main/docs/MCP.md) |
| Hear a daily agent briefing or try a phone first | [Standup](https://github.com/limonocode/grok-builder-skills/tree/main/skills/grom-standup) · [Pocket](https://github.com/limonocode/grom-desk#pocket) |
| Preview custom expressions and check an image before hardware work | [Faces](https://github.com/limonocode/grom-desk#faces) · [Grom Doctor](https://github.com/limonocode/grom-doctor) |
| Design a matched study for two boards | [Voice Bench protocol](voice-bench/PAIRED.md) |

The ESP32-S3 USB companion for existing Grok Bot chats is a separate, host-tested Desk build. The standard Grom gateway uses the Voice API. The two paths have different session histories and testing requirements.

## How the handoff works

The originating device needs memory enabled. The server keeps an opted-in job running after the session closes, checks permission again before saving and stores the answer with its source. Another device on the same account can ask for the last result from the past 24 hours. An unrelated account cannot retrieve it. A device with memory turned off cannot call the retrieval tool.

Two limits matter. A server restart interrupts work in progress. Native Realtime search bypasses the inbox, so the demo uses the [server-managed tool path](https://github.com/limonocode/grom-server/blob/v0.2.0-alpha.1/docs/TOOLS.md#L49-L52).

## Next experiment

Measure the time from the end of a spoken question to the first audible sound on each board. Compare that with packet timing, then repeat the handoff with a real source and an independent account. [Voice Bench](voice-bench/) includes a scoring tool and the test protocol.

[Earlier work on 100 Grok requests for Yandex Alice](https://github.com/limonocode/grok-builder-skills/tree/main/benchmarks/voice-deadline/results/2026-12-09) · [Alice integration](https://github.com/limonocode/alice-grok-selfhost/blob/main/BUILDERS.md) · [MIT license](LICENSE)
