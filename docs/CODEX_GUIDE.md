# Using the workflow with Codex

Ask Codex to read README.md, AGENTS.md and the migration scope first. This edition does not require logging into the private server.

## First run

Suggested request:

> Install this project in an isolated environment and export its four-second synthetic demo. Do not make live AI calls, access the private server or upload my personal media. Return the export, subtitles and verification results.

## Edit your own footage

> Import the video I specify. Inspect its audio, captions and edit opportunities first. Show proposed cuts for review, preserving meaningful pauses and context. Do not modify the source. Export only the keep ranges I approve.

Before AI transcription/translation, agree on the service, data destination and charges. Set keys in the local environment rather than asking the user to paste secrets into chat.

## CLI example

```bash
video-workflow --workspace data init "/path/to/input.mp4" --title "My video"
video-workflow --workspace data list
video-workflow --workspace data show PROJECT_ID
```

`show` returns `project` and `project_hash`. Create a plan in an ignored local folder, such as `work/plan.json`:

```json
{
  "keep": [[0, 1.6], [2.2, 4]],
  "aspect": "original",
  "fit": "fit",
  "captions": [
    {"start": 0.2, "end": 1.4, "text": "First line", "english": "First line"},
    {"start": 2.4, "end": 3.6, "text": "Second line", "english": "Second line"}
  ]
}
```

These times only illustrate the four-second demo. Do not apply them to unrelated footage.

```bash
video-workflow --workspace data update PROJECT_ID --plan work/plan.json --expected-hash HASH_FROM_SHOW
video-workflow --workspace data export PROJECT_ID --burn text
```

Each update needs the latest version hash. Do not edit JSON behind a running worker. To burn English use `--burn english`; to omit burn-in use `--burn none`.

After explicit agreement to the current paid call and data transfer:

```bash
video-workflow --workspace data ai PROJECT_ID transcribe --allow-paid
video-workflow --workspace data ai PROJECT_ID translate --allow-paid
video-workflow --workspace data ai PROJECT_ID storyboard --allow-paid
```

Transcription sends the entire source audio; translation/storyboarding use source captions. Review names, numbers, meaning and times. Storyboards do not compose assets automatically.

Check the manifest, then watch and listen to the actual result. Technical checks do not prove editorial quality. Preserve the source and prior exports. Do not publish to external platforms or bundle personal project data into source releases.
