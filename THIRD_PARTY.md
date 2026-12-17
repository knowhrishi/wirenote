# Third-party components

Wirenote is licensed under the AGPL-3.0-or-later. It uses the following components, which keep their own licenses. Versions are those in `uv.lock` at release time.

## Python packages (direct dependencies)

| Package | License |
| --- | --- |
| [anthropic](https://github.com/anthropics/anthropic-sdk-python) | Apache-2.0 |
| [dbus-fast](https://github.com/Bluetooth-Devices/dbus-fast) | MIT |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT |
| [icalendar](https://github.com/collective/icalendar) | BSD-2-Clause |
| [recurring-ical-events](https://github.com/niccokunzmann/python-recurring-ical-events) | LGPL-3.0-or-later |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Apache-2.0 |

## Notable indirect dependencies

| Package | License |
| --- | --- |
| [x-wr-timezone](https://github.com/niccokunzmann/x-wr-timezone) | LGPL-3.0-or-later |
| [CTranslate2](https://github.com/OpenNMT/CTranslate2) | MIT |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) | MIT |
| [PyAV](https://github.com/PyAV-Org/PyAV) | BSD-3-Clause; its wheels include FFmpeg libraries under the LGPL-2.1-or-later |
| [huggingface_hub](https://github.com/huggingface/huggingface_hub), [tokenizers](https://github.com/huggingface/tokenizers) | Apache-2.0 |
| [NumPy](https://numpy.org) | BSD-3-Clause and others |

`uv tree` lists the full set; each installed package's license is in its metadata.

## Models

Downloaded from Hugging Face on first use, at fixed revisions; not included in the package.

| Model | Used for | License |
| --- | --- | --- |
| [Whisper large-v3-turbo](https://huggingface.co/openai/whisper-large-v3-turbo) by OpenAI, in the [CTranslate2 conversion](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo) | transcription | MIT |
| [pyannote segmentation 3.0](https://huggingface.co/pyannote/segmentation-3.0), in the [sherpa-onnx conversion](https://huggingface.co/csukuangfj/sherpa-onnx-pyannote-segmentation-3-0) | finding where speakers change | MIT |
| [NVIDIA NeMo TitaNet-S](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/nemo/models/titanet_small), in the [sherpa-onnx conversion](https://huggingface.co/csukuangfj/speaker-embedding-models) | telling speakers apart | covered by the [NeMo Toolkit license](https://github.com/NVIDIA/NeMo/blob/main/LICENSE) (Apache-2.0), per its model card |

The local summary model (default `qwen3:4b`) is installed by you through Ollama and is not part of Wirenote.

## Fonts

| Font | License |
| --- | --- |
| [Inter](https://rsms.me/inter/) by Rasmus Andersson | SIL Open Font License 1.1 (`src/wirenote/ui/static/fonts/OFL.txt`) |

## Adapted from other projects

### Meetily

[Meetily](https://github.com/Zackriya-Solutions/meetily), a meeting recorder for the desktop, is licensed under the MIT license. Wirenote adapts these parts of it:

| Wirenote | Adapted from Meetily |
| --- | --- |
| Leaving out a reasoning model's `<think>`, `<thinking>` and `<reasoning>` blocks before reading a summary (`process/summarize.py`) | The reasoning tags its summary processor strips |
| Writing a local model's notes in English first and translating them (`process/summarize.py`) | Its English-first summary with a translation pass |
| Dropping phrases Whisper invents on silence and collapsing words or phrases repeated over and over (`process/cleanup.py`) | Its repetition cleanup and list of meaningless Whisper output |
| The sections of the retrospective, project sync and sales call templates (`process/templates.py`) | Its `retrospective`, `project_sync` and `sales_marketing_client_call` templates |

Meetily's license notice:

```text
MIT License

Copyright (c) 2024 Zackriya Solutions

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## External programs

Wirenote runs these if they are installed; they are not distributed with it: PipeWire tools (`pw-dump`, `pw-record`), FFmpeg, `xdg-open`, and for the clipboard `wl-copy`, `xclip` or `xsel`.
