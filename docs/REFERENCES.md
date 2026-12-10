# Reference projects and positioning

Reviewed on 2026-12-10. These projects were selected for their relevance to talking-head editing, subtitles and automation, not as an exhaustive ranking. This release borrows presentation and workflow ideas only: no source, fonts, models or demo assets were copied or added as dependencies.

| Project | Focus shown in its official repository | What informed this release |
|---|---|---|
| [FunClip](https://github.com/modelscope/FunClip) | Local speech recognition, text/speaker-based clipping, resulting videos and subtitles | A clear import/review/export path, examples and explicit source-vs-output caption timing |
| [VideoLingo](https://github.com/Huanshere/VideoLingo) | Transcription, translation, segmentation, subtitle layout and optional dubbing | Visible demonstrations, bilingual documentation, and explicit model/cost/alignment limitations |
| [Auto-Editor](https://github.com/WyattBlue/auto-editor) | Audio-loudness and other signal-based rough editing, margins and export options | Short CLI examples, explicit boundaries and reviewable silence candidates |

## This project's focus

Codex Video Workflow v0.1 is for creators who want to keep their footage locally, review each edit, and work through a browser or Codex-compatible CLI. Basic use does not need the original private server or a GPU. AI calls are optional and require explicit opt-in.

It provides keep ranges, static framing, SRT management, timeline mapping and verified exports. It does not include FunClip's full text/speaker selection, VideoLingo's full alignment/dubbing workflow, or all graphics shown in the reference case.

## Two different kinds of demo

- The **four-second synthetic demo** is produced by this code and can validate installation without an account.
- The **talking-head reference case** was supplied by the author from the original private workflow. It shows a visual direction; v0.1 does not automatically recreate its cards, stickers and chapter navigation.

Each reference project retains its own license. Referring to documentation does not grant rights to reuse its media. This new implementation is MIT licensed; author-supplied case media have separate terms.

Sources: [FunClip README](https://github.com/modelscope/FunClip/blob/main/README_zh.md), [VideoLingo README](https://github.com/Huanshere/VideoLingo/blob/main/README.md), [Auto-Editor README](https://github.com/WyattBlue/auto-editor/blob/master/README.md).
