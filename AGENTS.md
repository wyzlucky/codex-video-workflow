# Working on this project

Read README.md and docs/MIGRATION.md before changes. This is a local portable edition, not the private hosted service. Never infer access to that service or add real accounts/credentials to examples.

- Default to offline media work. Paid network calls require the user's specific agreement; never run live AI calls as a test without permission.
- All source inputs are copied into a workspace. Never modify an original video or overwrite a prior export.
- Caption, storyboard and edit decisions use SOURCE timestamps. Exported SRT uses OUTPUT timestamps. Keep these distinct.
- Use `video-workflow show ID` and `update ... --expected-hash HASH` rather than editing state behind a running job. Do not remove `.busy` unless the owner confirms the process has stopped.
- Silence detections are suggestions, not proof that speech is safe to delete. Do not invent words for a caption split.
- Inspect and listen to rendered media before claiming editorial quality. Decode/hash checks establish technical integrity only.
- Keep real material, logs, transcripts, generated exports, tokens, keys and environment values out of Git. The only approved media exception is the explicit case showcase under docs/cases (user-selected images and the 24-second comparison preview); its separate media terms must stay intact.
- Preserve loopback binding, Origin/Host checks and the per-session token. This is not an authenticated public service.
- Run `python -m unittest discover -s tests -v` after relevant changes. Use synthetic fixtures and mocked external responses.
