# Troubleshooting

**Command not found:** activate the environment used to install the package. Windows users can run `.venv\Scripts\video-workflow.exe serve` directly; macOS/Linux users can run `source .venv/bin/activate` first.

**FFmpeg unavailable:** reinstall the package dependency, or provide a system FFmpeg with H.264/AAC and libass. `VIDEO_FFMPEG` must be a full executable path. FFprobe is optional; imageio-ffmpeg provides the fallback probe.

**Missing CJK glyphs:** export is blocked when a missing fallback glyph is detected. Install a suitable font or set `VIDEO_FONT_FILE` to a readable font and, if necessary, `VIDEO_FONT` to its family. Restart the application. Fonts are not distributed with this project.

**Invalid access token:** reopen the complete startup URL from the terminal. Restarting the server changes the session token. Do not share the full URL.

**A cut crosses a subtitle:** a sentence cue cannot reliably describe only half its speech. Move the cut or split/correct that cue against the original audio. Input SRT must use SOURCE times, not a previously shortened export's timeline.

**Stale plan:** refresh and read the latest hash. Do not force an old plan over a newly saved one.

**Project busy / leftover `.busy`:** wait for the current task. After a crash, confirm the old process and its FFmpeg/API work have stopped, back up the project, then remove that project's `.busy` marker manually. Never remove it during an active job. Interrupted work is not resumed after restart; earlier exports are retained.

**Changes absent from video:** saving a plan does not rerender. Export again and choose the latest result.

**Empty English SRT:** no translation was supplied. Add matching English cues manually, import a matching SRT or explicitly request a paid translation.

**No sound:** a source without audio remains silent and cannot be transcribed/analyzed for silence. Audio is re-encoded during editing; listen to the export.

**API timeout:** there is no automatic retry. A provider may already have processed and charged the request. Check your account before retrying; the application does not implement billing checks or a guaranteed spend cap.

**Long-video disk/memory pressure:** browser imports are limited to 2 GiB and a plan to 100 keep ranges. Copies and exports require disk space. Split large projects if necessary, especially 4K/120 fps footage. Real-time rendering and high concurrency are not promised.
