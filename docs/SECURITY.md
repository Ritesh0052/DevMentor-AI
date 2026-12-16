# Trust boundary
Run locally on loopback only. Keep .env and data private.

## Development threat model

Default local mode trusts anyone able to access the loopback server. Do not forward ports or expose Vite. Host and Origin checks support the documented loopback addresses. Local account mode uses Argon2, random 8-hour session cookies, server-side SHA-256 token digests and a process-wide attempt limit. Cookies are SameSite Strict and HttpOnly, Secure on HTTPS only. Separate accounts by browser profile. This is not production identity management. There is no password recovery, administrator approval, per-user billing, TLS termination or distributed rate limiter.

Passwords, keys, cookie values and model reasoning are excluded from application response records. Inference still depends on providers separating private reasoning correctly. Stored text, profile corrections, vectors, history and tool results are plaintext. Deleting a document removes its active vectors. Previous excerpts and exported chats remain independent copies. Delete associated conversations separately. Back up the whole data directory with the process stopped. Avoid logging prompts or uploading personal documents during tests.

Use a trusted local Ollama installation and local-only model tags. DM_LOCAL_URL and DM_HOSTED_URL are operator-controlled. All authenticated users can use configured hosted services, so leave keys unset on shared machines. Selecting hosted inference transmits content. External queries, MCP and agent tools require separate opt-ins. Never configure an untrusted loopback MCP service. The only executable launched is the packaged Python module. No shell, filesystem tool or repository execution. Tool permission is a session preference, not per-call consent. External content can manipulate model behavior. Keep integrations off with sensitive data.

File extraction uses memory, filename checks, a 5 MB limit, DOCX expansion guard, PDF page limits and text limits. Native parsers are not sandboxed. Avoid hostile uploads. Rendered Markdown skips raw HTML and suppresses images. Links still require judgment. Search results, code interpretations, inferred expertise and suggestions may be wrong.

## Audit

Windows pip-audit --local initially reported 21 rows including duplicates. Updating only the project venv pip from 24.2 to 26.3.1 removed pip findings. The rerun reported 9 rows, 8 distinct advisory IDs. ChromaDB 1.5.9 had PYSEC-2026-311 (duplicated), 3813, 3814 and 3815. orjson 3.13.0 had PYSEC-2026-4403 through 4406. The audit listed no fixed versions. Applicability has not been adjudicated. npm audit reported zero findings at this check. Review advisories before distribution. Report issues privately to the maintainer with redacted synthetic reproduction steps.

The installed PyMuPDF metadata specifies GNU Affero GPL 3.0 or an Artifex commercial license. Review applicable terms for the intended distribution with the maintainer. The proposed MIT text does not license third-party dependencies.
