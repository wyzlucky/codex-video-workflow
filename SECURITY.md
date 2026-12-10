# Security and privacy

This is a single-machine tool bound to 127.0.0.1. The startup URL includes a temporary access token: do not share it or expose the application publicly. API keys are read only from the local process environment.

Project folders may contain private media, captions and logs. Keep them out of Git. `.gitignore` does not remove information already committed.

If a credential is exposed, revoke/rotate it at the provider before cleaning the repository and its history. Deleting the current file does not revoke the secret.

There is no dedicated private security-report address yet. Do not paste sensitive details into a public issue. Use sanitized reproduction steps and non-private fixtures.
