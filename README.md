<p align="center">
  <img src="https://raw.githubusercontent.com/knowhrishi/wirenote/main/src/wirenote/ui/static/icon.svg" width="88" alt="Wirenote icon">
</p>

<h1 align="center">Wirenote</h1>

<p align="center">
  <b>Private meeting notes for Linux.</b><br>
  It notices your calls, records them, and writes the notes on your own computer.<br>
  No bot joins the call, no account, no cloud.
</p>

<p align="center">
  <a href="https://pypi.org/project/wirenote/"><img alt="PyPI" src="https://img.shields.io/pypi/v/wirenote"></a>
  <a href="https://pypi.org/project/wirenote/"><img alt="Python 3.11 to 3.14" src="https://img.shields.io/pypi/pyversions/wirenote"></a>
  <a href="https://github.com/knowhrishi/wirenote/blob/main/LICENSE"><img alt="License: AGPL-3.0-or-later" src="https://img.shields.io/badge/license-AGPL--3.0--or--later-blue"></a>
  <a href="https://github.com/knowhrishi/wirenote/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/knowhrishi/wirenote/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Linux with PipeWire" src="https://img.shields.io/badge/Linux-PipeWire-1f8a5b">
</p>

When an app starts using your microphone for a call, Wirenote asks whether to record. After the call it writes a Markdown note with a transcript, who said what, a summary, decisions and action items. By default nothing leaves your computer: transcription runs with [Parakeet](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) or [Whisper](https://github.com/SYSTRAN/faster-whisper), speakers are told apart with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), and summaries come from a local model through [Ollama](https://ollama.com).

![Wirenote's meetings app](https://raw.githubusercontent.com/knowhrishi/wirenote/main/docs/screenshot.png)

## Why Wirenote

- **Nothing to remember.** It watches PipeWire for apps that open the mic: Jitsi or any web call in Chrome, Brave or Firefox, Discord, Rocket.Chat, and whatever you add to `apps.toml`. You click **Record**, and the rest happens by itself.
- **No bot in your call.** Nobody sees an extra participant. Wirenote records your own computer's audio.
- **Your words stay with you.** Speech recognition, speaker separation and summaries run on your laptop. Sending anything to a cloud model is opt-in, and every call shows where its summary was made.
- **Notes you own.** Plain Markdown files in `~/Meetings`, ready for Obsidian, git or grep. No database to export from.
- **Free software, all of it.** AGPL-3.0-or-later, no account, no subscription, no telemetry. Speaker names, summary templates, Word and PDF export and every other feature are in the one free version.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/knowhrishi/wirenote/main/docs/images/how-it-works-dark.png">
  <img alt="How Wirenote works: a call app opens the mic, Wirenote asks whether to record, records your mic and the others as two tracks, and after the call writes a transcript, tells speakers apart and summarizes with a local model into a Markdown note shown in the meetings app. Everything runs on your computer; only an opt-in cloud model gets transcript text, never audio." src="https://raw.githubusercontent.com/knowhrishi/wirenote/main/docs/images/how-it-works.png">
</picture>

Your mic and the system audio are recorded as separate tracks, so "Me" and the others are never mixed up. The note is written in the background after the call; a 30-minute call takes a few minutes on a laptop CPU.

## Features

**Recording**
- Detects calls on PipeWire and asks before it records. Never records without your click.
- Two clean tracks; follows your headset when you switch devices mid-call.
- **Record a meeting** without a call app: a meeting room, a phone on speaker.
- Copies a consent line to the clipboard for the call chat.

**Transcripts**
- Three speech engines: **Parakeet** (fast on a CPU, 25 European languages), **Whisper** (99 languages and your own vocabulary of names and terms), and **whisper.cpp** for a GPU, for example AMD or Intel through Vulkan.
- Tells speakers apart, names them from the call or the calendar invite, and remembers voices you teach it.
- Leaves out words Whisper makes up on silence, and loops of the same phrase.
- Optional live transcript while you record.

**Notes and summaries**
- Summary, decisions, action items with owners and dates, and open questions, with links that jump to the moment.
- **Templates** for standups, 1:1s, interviews, lectures, retrospectives, project syncs and sales calls, picked from the meeting title, or your own.
- **Flag a moment** with `F` while you record, and the summary pays attention to it.
- Your own notes, typed during the call, shape the summary.
- Summaries by a local model through **Ollama**, any OpenAI-compatible server (LM Studio, llama.cpp, vLLM, OpenRouter), or Claude. Small local models write in English first and translate, for better notes in other languages.

**The meetings app**
- A local web app: search every call, play back moments, name speakers, tick off action items.
- **Ask** questions about one call or all of them, with links to the moments.
- **People:** a page per person with the calls you had together and the action items they own.
- **Meeting prep:** 5 minutes before a meeting, what was said and agreed last time.
- **Import** a recording from your phone or another app; **export** a call to Word or PDF; a follow-up email from the notes.
- Calendars (ICS) for titles and invitees.

## Requirements

- Linux on **x86_64 or ARM64** with **PipeWire** (most current distributions), and a desktop with notifications. Tested on **KDE Plasma 6 (Wayland)**; GNOME and others should work but are not tested yet. macOS and Windows are not supported.
- **Python 3.11 to 3.14**, and [uv](https://docs.astral.sh/uv/). uv downloads a matching Python if yours is newer or older.
- **ffmpeg** (for playback in the web app).
- About 2 GB of disk for the speech models, downloaded once on the first note.
- Optional: [Ollama](https://ollama.com) for local summaries, or an Anthropic API key for summaries by Claude.

## Install

```sh
uv tool install wirenote
wirenote setup install     # systemd user services and an app-menu entry; no root needed
wirenote doctor            # checks PipeWire, notifications, models, summaries
```

To install from source instead: `uv tool install git+https://github.com/knowhrishi/wirenote`.

For local summaries, install Ollama and pull the default model:

```sh
ollama pull qwen3:4b
```

## Your first note

1. Join a call. After a few seconds a notification asks **Record** or **Ignore**.
2. Click **Record** and tell the others. If you set a consent line in Settings, it is now on your clipboard, ready to paste into the call chat.
3. Leave the call. The call opens in the meetings app in your browser, and the note fills in a few minutes later, when "Meeting note ready" appears.
4. To come back to it later, click **Open note**, or open **Wirenote** from the app menu.

Everything else, from calendars to commands to files, is in [docs/usage.md](https://github.com/knowhrishi/wirenote/blob/main/docs/usage.md).

## Recording law

**You are responsible for getting consent; in many countries (for example Germany, §201 StGB) recording without it is a crime.** Wirenote never records without your click, shows a notification for as long as it records, and can copy a consent line for the call chat. Set it in the app's Settings.

## Privacy in brief

- Audio, transcripts, notes, voice prints and settings stay on your computer, readable only by your user.
- The meetings app listens on 127.0.0.1 and only lets your own user in.
- Speech models are downloaded once from Hugging Face. There is no telemetry.
- **Claude is opt-in.** If you choose it, transcripts and notes are sent to Anthropic; the app shows exactly what before you switch, and marks each call "Local" or "Sent to Claude".

Details: [PRIVACY.md](https://github.com/knowhrishi/wirenote/blob/main/PRIVACY.md). Security reports: [SECURITY.md](https://github.com/knowhrishi/wirenote/blob/main/SECURITY.md).

## Update

```sh
wirenote update            # newest version from PyPI; restarts Wirenote, never during a call
```

After an update, the meetings app shows what is new. To hear about new versions, turn on update checks in Settings (off by default; see [PRIVACY.md](PRIVACY.md)).

## Uninstall

```sh
wirenote setup uninstall           # services and app-menu entry; your data stays
wirenote setup uninstall --purge   # also recordings, transcripts and settings (asks first); notes stay
uv tool uninstall wirenote
```

## Contributing

Bug reports and pull requests are welcome; see [CONTRIBUTING.md](https://github.com/knowhrishi/wirenote/blob/main/CONTRIBUTING.md). Pull requests need a one-time [Contributor License Agreement](https://github.com/knowhrishi/wirenote/blob/main/CLA.md), so that the project can later offer a supported edition for companies; your contributions stay available as open source. Please follow the [code of conduct](https://github.com/knowhrishi/wirenote/blob/main/CODE_OF_CONDUCT.md).

## License

Wirenote is free software under the [GNU Affero General Public License v3.0 or later](https://github.com/knowhrishi/wirenote/blob/main/LICENSE). Third-party components and models are listed in [THIRD_PARTY.md](https://github.com/knowhrishi/wirenote/blob/main/THIRD_PARTY.md).
