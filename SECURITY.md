# Reporting a security issue

This experimental application supports one trusted computer on loopback. Review [all eight unresolved advisories](docs/KNOWN_DEPENDENCY_ADVISORIES.md) and the [trust boundaries](docs/SECURITY.md) before use. No shared service or production version is supported.

Keep the default embedded vector backend. Bind only to `127.0.0.1`, avoid tunnels and port forwarding, and open only trusted files. Local processes can reach the API. Authentication defaults to off and storage is plaintext. Review cloud sharing consent before sending any sensitive content. Keep credentials backend-only.

Use **Security → Report a vulnerability** on the repository if the maintainer has enabled [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/privately-reporting-a-security-vulnerability). If unavailable, request a private channel from the maintainer without describing the issue publicly. Do not post secrets, logs, personal data or exploit details in an issue or pull request.

Provide the revision, affected component, prerequisites, expected and observed behavior, impact and a minimal synthetic reproduction. Do not test on another user's installation. Coordinate disclosure and verification privately. No response SLA is promised.

For accidental disclosure revoke the credential with its provider, update only the local environment and restart. Stop publication, restrict access and investigate all reachable history and distributed copies. Removing the current file cannot remove past commits.
