# Reporting a security issue

This project is intended for personal use on loopback. No public service or supported production version is available. Treat the V2 candidate as under review. See [trust boundaries](docs/SECURITY.md) and [open release findings](docs/STAGE_7_1_RELEASE_CLEARANCE.md).

Use **Security → Report a vulnerability** on the repository if the maintainer has enabled [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/privately-reporting-a-security-vulnerability). If unavailable, request a private channel from the maintainer without describing the issue publicly. Do not post secrets, logs, personal data or exploit details in an issue or pull request.

Provide the revision, affected component, prerequisites, expected and observed behavior, impact and a minimal synthetic reproduction. Do not test on another user's installation. Coordinate disclosure and verification privately. No response SLA is promised.

For accidental disclosure revoke the credential with its provider, update only the local environment and restart. Stop publication, restrict access and investigate all reachable history and distributed copies. Removing the current file cannot remove past commits.
