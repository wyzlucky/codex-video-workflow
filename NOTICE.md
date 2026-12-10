# Provenance and third-party components

This is a newly written portable implementation. Private workflow handoff material informed the processing steps, review needs and migration boundaries. The original handoff's source, tests, deployment configuration, fonts, icons, accounts, media archive and Git history are not redistributed here.

MIT applies to this repository's new code and documentation. It does not grant rights to the private upstream project, hosted services, accounts, models, source videos, voices or likenesses. This is not an official distribution of the private service.

The runtime uses [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) (BSD-2-Clause) and either its bundled FFmpeg or a system FFmpeg. FFmpeg's build/components can carry different licenses: see [FFmpeg legal information](https://ffmpeg.org/legal.html). Source ZIPs and this project's wheel do not embed FFmpeg binaries. Redistributors must check and retain the applicable dependency notices.

Optional OpenAI API use is subject to its service/data terms and potential charges. A key is not permission for an automatic call; each action requires explicit opt-in.

The runnable demo is synthetic pictures and a sine wave. Separately approved reference media under `docs/cases` demonstrate the original private workflow and are not portable-v0.1 output. Those images and preview video have their own [media terms](docs/cases/LICENSE.txt), excluded from the code's MIT license. Third-party portraits, trademarks, fonts and other content retain their owners' rights.
