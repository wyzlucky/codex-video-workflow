---
name: codex-video-editing
description: Edit local talking-head videos with Codex Video Workflow using explicit cuts, source-timed subtitles, framing, and verified MP4 exports. Use for the portable Python workflow, not private hosted animation or voice-cloning services.
license: MIT
---

# Codex Video Editing

Operate the portable [Codex Video Workflow](https://github.com/wyzlucky/codex-video-workflow). This skill supplies operating instructions; the Python application must be installed separately. It does not include the author's private server, animation templates, cloned voice, or account access.

## Locate and prepare

Reuse an existing checkout and Python environment when available. Read that checkout's `AGENTS.md`, `README.md` and `docs/MIGRATION.md`. Otherwise clone the linked repository into a suitable working directory, create a Python 3.11+ virtual environment, and install it with that environment's `python -m pip install .`. Do not modify the system Python. Installation may download FFmpeg through `imageio-ffmpeg`.

Use the environment's `video-workflow` executable. Check `--version` and `--help`; the installed CLI is authoritative. Choose an explicit workspace outside source control for private media. The global `--workspace PATH` option goes BEFORE the subcommand.

## Edit from the user's material

Import a user-specified file, or reuse the requested project from `list`:

```bash
video-workflow --workspace "/absolute/media-workspace" init "/absolute/input.mp4" --title "Talking-head edit"
video-workflow --workspace "/absolute/media-workspace" list
video-workflow --workspace "/absolute/media-workspace" show PROJECT_ID
```

Use the returned project ID, source metadata and `project_hash`; never substitute example placeholders into an actual mutation. Keep original files untouched. `analyze PROJECT_ID` proposes low-volume ranges; it does not establish whether speech can safely be removed. Apply explicit user-specified edits; for inferred cuts, inspect/listen to the relevant source passages and resolve uncertain wording before applying them.

Write a JSON plan with the requested fields. All ranges and caption times refer to the ORIGINAL SOURCE, in seconds:

```json
{
  "keep": [[0, 1.6], [2.2, 4]],
  "aspect": "original",
  "fit": "fit",
  "captions": [
    {"start": 0.2, "end": 1.4, "text": "原文", "english": "Source words"},
    {"start": 2.4, "end": 3.6, "text": "第二句", "english": "Second sentence"}
  ]
}
```

These are four-second sample values, not a default edit. Inspect the actual source duration. Keep ranges must be ordered, nonoverlapping and inside the source. `aspect` accepts `original`, `16:9`, `9:16`; `fit` accepts `fit` (letterbox) or `fill` (center crop). Center crop does not track a face. Caption cues must be ordered and nonoverlapping; their `english` field is optional. Do not invent words to split a cue crossed by a cut: adjust the cut or correct the cue against source speech.

Apply using the hash returned by the most recent `show`:

```bash
video-workflow --workspace "/absolute/media-workspace" update PROJECT_ID --plan "/absolute/plan.json" --expected-hash HASH_FROM_SHOW
video-workflow --workspace "/absolute/media-workspace" export PROJECT_ID --burn text
```

If the hash is stale, read the new state and reconcile the intended change; do not force overwrite. A busy project is not permission to delete `.busy`. `--burn` accepts `text`, `english`, or `none`. Exported SRT timestamps are retimed to the OUTPUT timeline. This version burns one language at a time; dual-language burn-in needs an additional composition step outside this application.

## Optional AI

Offline editing and export need no AI account. Only run `ai PROJECT_ID transcribe|translate|storyboard --allow-paid` after the user agrees to the specific OpenAI data transfer and cost. Transcription sends the entire original audio, even when keep ranges exclude portions. Translation and storyboard send source-timed subtitle text. Read `README.md` for environment configuration; `.env` is not loaded automatically. Never put keys in plans, commands saved to shared files, or Git. Failed requests may already cost money; do not retry automatically. A storyboard is a text plan and does not render graphics.

## Deliver and verify

Report the returned export paths: MP4, source/English SRT, cover frame and manifest. An unused English SRT may be empty. Prior exports remain immutable. Review the exported picture and sound before claiming editorial quality; decode/hash verification establishes technical integrity only. Report any unavailable playback or listening checks honestly. Caption glyph failures need a supported font, not disabled validation.

For a first-run check without private footage or paid requests, run `demo` in a fresh workspace, then `show` and `export` its returned ID. Do not upload private sources, exports or transcripts to GitHub as part of editing.
