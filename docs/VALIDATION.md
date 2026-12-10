# Validation notes

Local baseline: macOS / Apple Silicon, Python 3.12.13 and imageio-ffmpeg 0.8.2's FFmpeg 9.0. Fifteen checks were rerun successfully before publication on 2026-12-10.

Verified locally:

- Clean wheel installation with only this package and imageio-ffmpeg at runtime.
- Real synthetic-media exports with and without audio; caption retiming, source integrity, stale edits/history and explicit paid-call opt-in.
- Mocked translation contracts and local HTTP token, Host/Origin and range-read boundaries.
- Browser creation of the four-second demo, subtitle editing/saving, export links and preview selection.
- A 360 × 640, 25 fps, 3.4-second demo using source keep ranges [0,1.6] and [2.2,4]. The second cue maps from 2.4–3.6 source seconds to 1.8–3.0 output seconds.
- Full output decoding, source/output hashes, audio presence and cover capture.
- Visual inspection and correction of macOS CJK font fallback; detected missing glyphs now block export, and font binaries are removed from output folders.
- JavaScript syntax and Python packaging.

Not established:

- Live paid OpenAI behavior, current model access, cost or output quality.
- Windows-machine behavior and every long-video/codec/variable-rate/rotation combination.
- Full reproduction of the private reference workflow or production-grade multi-user hosting.

Local tests use synthetic media and mocked AI responses, not private footage or real account credentials. GitHub Actions results are verified independently after upload.
