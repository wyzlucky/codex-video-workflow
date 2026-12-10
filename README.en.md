# Codex Video Workflow

[中文](README.md) · [Reference case](docs/CASES.md) · [Roadmap](ROADMAP.md) · [Related projects](docs/REFERENCES.md)

A local, review-first video editing workflow with a Chinese browser UI and a CLI.

This v0.1 is a new portable implementation inspired by an existing private workflow. It is **not** a complete migration of the private service. It contains no original private source archive, accounts, production material, server access or model weights.

## Install

Python 3.11+ is required.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
video-workflow serve
```

On Windows, use `.venv\Scripts\python.exe -m pip install .` and `.venv\Scripts\video-workflow.exe serve`.

Click **体验四秒示例** (try the four-second demo), then **6 导出** (export). No account or API key is required. FFmpeg is supplied through `imageio-ffmpeg` unless a system installation or `VIDEO_FFMPEG` override is available.

## Reference case

[Source vs. edited reference](docs/CASES.md) · [24-second synchronized preview](docs/cases/comparison-preview.mp4)

The supplied videos demonstrate the original private workflow, **not output produced by the portable v0.1 app**. Chapter navigation, graphic cards, picture-in-picture and some subtitle effects are not implemented in this release. Case media are excluded from the code's MIT license; see [media terms](docs/cases/LICENSE.txt).

## Included

- Local video import with a preserved source copy and SHA-256 validation.
- Silence candidates for human review, explicit keep ranges, synchronized audio/video editing.
- Original, landscape or portrait output; letterbox or explicit center crop.
- Source-timeline SRT import/editing; output-timeline subtitles after edits.
- MP4, source-language and English SRT, cover frame and reproducibility manifest.
- Optional paid OpenAI transcription (`whisper-1`), translation and text-only storyboard planning. Each action requires opt-in; keys stay in the local process environment.

No automatic semantic removal, word-level forced alignment, tracking, generated graphics, voice cloning, publishing, account management or public hosting is included. Live paid APIs have not been validated; their contracts are tested with fixtures. English subtitle files may be empty if no translation is supplied.

All edit and input-caption timestamps refer to the original source. A cut crossing a subtitle cue is rejected; split the cue or adjust the cut instead of guessing text for partially retained speech.

The server binds only to loopback and uses a session token, Host and Origin checks. Do not expose it publicly. Data stays under `data/`, except audio/text explicitly sent during a paid API action. Transcription sends the full original audio, regardless of current keep ranges.

```sh
video-workflow demo
video-workflow list
video-workflow export PROJECT_ID --burn text
python -m unittest discover -s tests -v
```

See the [Chinese manual](README.md), [migration scope](docs/MIGRATION.md), and [release guide](docs/GITHUB_RELEASE.md). New project code is MIT licensed; private upstream code is not included or relicensed. Dependencies retain their own licenses.

## Related projects

The release documentation draws inspiration from [FunClip](https://github.com/modelscope/FunClip), [VideoLingo](https://github.com/Huanshere/VideoLingo), and [Auto-Editor](https://github.com/WyattBlue/auto-editor): clear examples, explicit input/output boundaries and reproducible setup. Their code and demo assets are not bundled or added as dependencies. See [reference notes](docs/REFERENCES.md).
