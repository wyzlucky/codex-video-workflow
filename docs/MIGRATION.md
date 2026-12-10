# Migration scope

This is a runnable portable first edition, not a backup or full port of the original private service. The handoff omitted the complete identity, storage and job-host bridges. Uploading that reference archive alone would not produce a deployable application. This release implements a new local workflow instead of removing authentication from private service code.

| Original workflow area | Portable v0.1 | Future work |
|---|---|---|
| Import | Local copy and source hash; 2 GiB browser limit | Resume and batch import |
| Speech cleanup | Silence suggestions, listening, explicit keep ranges; optional transcription | Word alignment, repetition/mistake proposals, boundary review |
| Framing | Original/landscape/portrait; fit or center crop | Face measurements and tracking |
| Bilingual subtitles | Source SRT editing, optional English translation, retimed output; one-language burn-in | Word highlighting and layout measurement |
| Storyboards/assets | Optional source-timeline text plan | Permission-aware assets and visual composition |
| Export | MP4, two SRT files, a cover frame and verification manifest | Mixing, animation and localized revisions |
| Review/history | Manual-save snapshots, immutable prior exports, version hashes | Multi-user discussion and fine-grained review |
| Cover/publishing | Ordinary frame capture | Editable covers, platform copy and separately authorized publishing |
| Infrastructure | No original account/server/GPU dependency | Local ASR and additional provider adapters |

## Private upstream material

The handoff is private reference material with incomplete host/identity/storage code and no confirmed repository-wide public-distribution license. Its tests target its original environment. The archive and original deployment details are not included here.

New code in this repository is MIT licensed. Importing an upstream module later requires its own rights review, attribution and adaptation tests. Sanitizing a file does not by itself grant permission to publish it.

## Validation limits

Synthetic media verifies local rendering, caption retiming, source hashes, audio presence, duration and dimensions. HTTP checks cover the loopback token, Host/Origin checks and media range reads. AI uses fixtures rather than live paid calls. Windows, long-video performance, all codec combinations and private-service production status are not established by these tests.
