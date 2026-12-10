# Reference case: a talking-head video before and after editing

The author supplied a source recording and an edited version from the original private workflow. **The edited reference was not rendered by portable v0.1 and does not demonstrate that the current code can recreate every effect.** See the [migration scope](MIGRATION.md).

## One source frame, five edited-reference frames

![Source and selected edited-reference frames](cases/finished-gallery.jpg)

[View the full-resolution gallery](cases/FINISHED_GALLERY.md). The selected frames show leadership profiles, a results card, a speaker label, a chart and a process diagram. Every image is an actual frame, not a generated mockup. The original Chinese on-screen content is preserved.

## Synchronized before/after comparison

![Source and edited reference at 69.3 seconds](cases/before-after.jpg)

[Watch the 24-second comparison](cases/comparison-preview.mp4). Source is on the left; edited reference on the right. The excerpt uses 64–88 seconds from both files and plays only the edited reference's audio to avoid doubling the soundtrack.

| Property | Source | Edited reference |
|---|---|---|
| Author-supplied file | `11月25日 最新上级.mp4` | `英伟达上-中英字幕炫光版-1080p.mp4` |
| Frame size | 1080 × 1920 | 1080 × 1920 |
| Frame rate | 30 fps | 30 fps |
| Video frames | 5725 | 5725 |
| Video-track duration | 190.833 s | 190.833 s |
| File size | 342.2 MiB | 83.1 MiB |

Sampled corresponding timestamps show the same recorded performance. The audio sample rates differ; no claim is made that the audio is byte-identical or that the entire edit has undergone editorial/audio acceptance.

## What the reference shows

| Sampled time | Visible treatment | Portable v0.1 status |
|---|---|---|
| ~17.7 s | Chinese/English captions and a colored chapter navigator | SRT editing and one-language burn-in exist; chapter navigation is not implemented |
| ~34.9 s | Speaker portrait and identity label | Not implemented |
| ~69.3 s | Full-screen process card, speaker inset and bilingual captions | Text storyboarding only; card/PIP composition is not implemented |
| ~86.5 s | An ecosystem relationship card and speaker inset | Graphic composition is not implemented |

![Subtitle and chapter reference](cases/subtitles.jpg)

![Relationship-card reference](cases/cuda-card.jpg)

Still images do not establish animation, glow effects, transitions or full-video subtitle accuracy. A feature in the supplied filename is not treated as a tested portable-app capability.

## Included media

- Three synchronized before/after images.
- One source frame and five edited frames at 1080 × 1920.
- One gallery overview and a 24-second 720 × 700 comparison preview.
- A [case manifest](cases/case-manifest.json) recording file hashes, sampled times and preview bounds, without private directories or server addresses.

The full source and reference videos are not bundled. They are unnecessary to run the application. The separately generated four-second synthetic demo remains the reproducible software example.

Recreating the reference would require the matching editable subtitles, chapter intervals, storyboard, layouts, motion parameters and permitted assets/fonts, plus implementation of the missing composition features. Burned-in subtitles are not editable SRT input.

## Media terms

Case media are author-approved showcase material and **excluded from the code's MIT license**. See [media terms](cases/LICENSE.txt). Do not assume permission to reuse the likeness, voice, portraits or third-party assets. Repository publication is separate from publishing the original full videos or posting to external platforms.
