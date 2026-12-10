# GitHub release guide

Repository: [wyzlucky/codex-video-workflow](https://github.com/wyzlucky/codex-video-workflow).

## Release contents

Include source, tests, documentation, examples, CI configuration and license notices. Case media are limited to the explicit files under `docs/cases`: three comparison images, one source frame, five edited frames, a gallery and a 24-second preview. Case media have separate terms and are excluded from the code MIT license.

Exclude `data/`, virtual environments, original full videos, private transcripts/logs, keys, sessions, the private handoff archive and production configuration. `.gitignore` does not protect secrets committed previously; inspect the staged file list and history.

## Publish a version

1. Run the local tests and media example.
2. Check the English README, Chinese manual, images and relative documentation links.
3. Push the complete matching source tree, including hidden `.github` and `.gitignore` files.
4. Wait for Actions on that exact commit; configuration alone is not evidence of a passing run.
5. Tag a verified version, attach source/install artifacts if needed and describe the actual capabilities and limitations.
6. Do not claim the original private reference graphics are automatically produced by portable v0.1.

Keep customer footage private. Report/reproduce issues with synthetic media. Installation, subtitle review, custom workflows and maintenance can be separate services with explicit scope; a public source repository is not a customer-asset store.

Official references: [GitHub introduction](https://docs.github.com/en/get-started/using-github/hello-world), [uploading files](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository).
