# Trust boundary
Run locally on loopback only. Keep .env and data private.

## Development threat model

Default local mode trusts anyone able to access the loopback server. Do not forward ports or expose Vite. Host and Origin checks support the documented loopback addresses. Local account mode uses Argon2, random 8-hour session cookies, server-side SHA-256 token digests and a process-wide attempt limit. Cookies are SameSite Strict and HttpOnly, Secure on HTTPS only. Separate accounts by browser profile. This is not production identity management. There is no password recovery, administrator approval, per-user billing, TLS termination or distributed rate limiter.

Passwords, keys, cookie values and model reasoning are excluded from application response records. Inference still depends on providers separating private reasoning correctly. Stored text, profile corrections, vectors, history and tool results are plaintext. Deleting a document removes its active vectors. Previous excerpts and exported chats remain independent copies. Delete associated conversations separately. Back up the whole data directory with the process stopped. Avoid logging prompts or uploading personal documents during tests.

Use a trusted local Ollama installation and local-only model tags. DM_LOCAL_URL and DM_HOSTED_URL are operator-controlled. All authenticated users can use configured hosted services, so leave keys unset on shared machines. Selecting hosted inference transmits content. External queries, MCP and agent tools require separate opt-ins. Never configure an untrusted loopback MCP service. The only executable launched is the packaged Python module. No shell, filesystem tool or repository execution. Tool permission is a session preference, not per-call consent. External content can manipulate model behavior. Keep integrations off with sensitive data.

File extraction uses memory, filename checks, a 5 MB limit, DOCX expansion guard, PDF page limits and text limits. Native parsers are not sandboxed. Avoid hostile uploads. Rendered Markdown skips raw HTML and suppresses images. Links still require judgment. Search results, code interpretations, inferred expertise and suggestions may be wrong.

## Audit

Windows pip-audit --local initially reported 21 rows including duplicates. Updating only the project venv pip from 24.2 to 26.3.1 removed pip findings. The rerun reported 9 rows, 8 distinct advisory IDs. ChromaDB 1.5.9 had PYSEC-2026-311 (duplicated), 3813, 3814 and 3815. orjson 3.13.0 had PYSEC-2026-4403 through 4406. The audit listed no fixed versions. See the follow-up assessment below. npm audit reported zero findings at this check. Review advisories before distribution. Report issues privately to the maintainer with redacted synthetic reproduction steps.

The installed PyMuPDF metadata specifies GNU Affero GPL 3.0 or an Artifex commercial license. Review applicable terms for the intended distribution with the maintainer. The proposed MIT text does not license third-party dependencies.

## Follow-up advisory review · 2026-12-16

A second pip-audit scan and pip index versions check reproduced the same eight IDs, with no newer stable version listed for either dependency. The lock stays pinned. Do not suppress the advisories or run the Chroma server. The mitigations below reduce exposure in this architecture. They do not patch upstream packages.

| Advisory records | Scope and local assessment |
|---|---|
| [PYSEC-2026-311](https://osv.dev/vulnerability/PYSEC-2026-311), [3814](https://osv.dev/vulnerability/PYSEC-2026-3814) | Chroma server collection configuration can allow remote model code execution. DevMentor forces the embedded Rust API, supplies its own vectors and disables default embedding functions. No Chroma server or user-supplied collection configuration is exposed. |
| [3813](https://osv.dev/vulnerability/PYSEC-2026-3813), [3815](https://osv.dev/vulnerability/PYSEC-2026-3815) | Chroma server authorization and tenant isolation. DevMentor checks the authenticated SQLite owner before resolving any collection or requesting embeddings. The application does not delegate authorization to Chroma RBAC. |
| [4403](https://osv.dev/vulnerability/PYSEC-2026-4403), [4405](https://osv.dev/vulnerability/PYSEC-2026-4405) | orjson decoder key confusion and released memoryview handling. Application JSON and authorization do not call this decoder. |
| [4404](https://osv.dev/vulnerability/PYSEC-2026-4404), [4406](https://osv.dev/vulnerability/PYSEC-2026-4406) | orjson encoder buffer safety. The local dependency tree includes orjson through ChromaDB. Inspected Python calls are in its HTTP client/server code. Do not switch storage to a remote client or select ORJSONResponse without reassessment. |

test_embedded_only in backend/tests/test_rag.py exercises indexing, query and deletion with both public orjson conversion functions set to fail, checks the Chroma implementation even with a conflicting environment setting, and denies another owner before embedding. This verifies the exercised path only. Review future versions against the advisory records, run pip's resolver and repeat isolation and persistence checks before upgrading. Keep data directories private to the OS user.

## 17 December release check

The fresh Windows venv audit (`python -m pip_audit --local -f json`) still exits 1. Nine rows, eight unique IDs, all fix_versions arrays empty. The package index returned ChromaDB 1.5.9 and orjson 3.13.0 as the latest stable releases. No supported patched upgrade was identified for **any** row. npm audit found zero issues. No exclusions or dependency downgrades.

| PYSEC-2026 ID | Installed | Personal loopback use | Authenticated use and residual risk |
|---|---|---|---|
| 311 (twice) | chromadb 1.5.9 | Server collection creation absent | No client model configuration. Exposing a Chroma server could enable unauthenticated code execution. |
| 3814 | chromadb 1.5.9 | No server collection update | No update permission offered. A server accepting model overrides could execute remote code. |
| 3813 | chromadb 1.5.9 | No server tenants | Owner lookup precedes collection access. Server tenant checks would be unsafe. |
| 3815 | chromadb 1.5.9 | SimpleRBAC disabled | No reliance on its resource permissions. Switching to it risks cross-tenant access. |
| 4403 | orjson 3.13.0 | No loads key cache in app JSON parsing | No authorization based on its decoded keys. Future use risks field confusion across requests. |
| 4404 | orjson 3.13.0 | No compact sequence encoding via dumps observed | Untrusted sequences could cause memory corruption or data disclosure if enabled. |
| 4405 | orjson 3.13.0 | No released memoryview passed to loads | No such request path identified. Unsafe views could leak other users' data. |
| 4406 | orjson 3.13.0 | Nested arrays avoid this encoder on tested paths | Shared processes amplify the consequences of heap corruption if this serializer becomes reachable. |

Advisory descriptions and upstream records are linked above. Shared deployments remain blocked pending dependency remediation and security review. Recheck the full environment after every provider, storage or serialization change.

Fresh Python 3.12.7 environments can start with pip 24.2. Both Python requirement files now include a pip floor of 26.3.1 to avoid restoring the previously identified installer findings on new installs. Use only the project interpreter for installation. A newer existing pip need not be downgraded.

## Version 2 branch audit

Fresh pip-audit --local reproduced the nine rows and the same eight IDs in the table above with no listed fixes. pip index versions reported chromadb 1.5.9 and orjson 3.13.0. Retain embedded-only restrictions, owner authorization and regression tests. No replacement or upgrade in Stage 1. Public deployment remains blocked.

## Groq trust boundary · Stage 1

The only Groq secret is the backend GROQ_API_KEY read from the environment or ignored root .env. Its fixed HTTPS base is https://api.groq.com/openai/v1. No redirect following, environment proxies, SDK automatic retries, provider error body reflection, or frontend credential entry. The old DM_KEY and DM_HOSTED_URL remain separate for legacy hosted profiles. Do not put secrets in VITE variables, screenshots, prompts or debug logs. Restart after changing a key.

Saved Groq chat turns may include partial answers, a finish reason and numeric token counts. Manual continuation sends bounded history including the available tail of a partial answer under the same consent rules. No extra call occurs on reload.

New profiles default to Fast with generation disabled until acknowledgment. A saved account preference allows messages, bounded history (including earlier private answers), style, document evidence, resume fields, interviews, code and repository content to leave the machine. Clear the checkbox and save to revoke future calls. Changing away from Groq clears this permission. Already submitted calls cannot be recalled. Keep private content offline if transmission is inappropriate. Local mode trusts all loopback clients. The consent flag is per profile, not a separate security identity. Legacy generic hosted mode retains its v1 warning and separate key. Use only trusted endpoints.

Per-model rolling request caps, 429 cooldowns and counters are in process memory and shared across local requests. They reset on restart. Usage snapshots contain numeric counters and last provider-reported remaining values only. The usage endpoint is disabled in authenticated mode. No automatic provider fallback. No changes to vector format or authorization.

## Stage 2 · Technical Mentor

The source picker inserts reviewed UTF-8 text into an editable draft. It performs no upload until Send. Only attach code you can share. Remove credentials, tokens and private data first. Source text becomes ordinary conversation content, including stored history, exports and any subsequent bounded context. The extension and size checks are usability limits, not secret detection. Drafts live in browser memory within Mentor. No execution environment was added.

The Mentor client sets the direct chat flag for all providers. Plain chat excludes tool traces and skips tool discovery. The public GitHub permission in Settings controls both pre-existing MCP and external-query flags. Those flags also affect compatible legacy API clients. Existing API tools and their security boundaries remain in place. The eight advisory identifiers above remain unresolved. Use loopback only.

## Stage 3 · 18 December 2026

Rechecked the project environment with pip-audit --local -f json. Nine rows, the same eight identifiers above affecting ChromaDB 1.5.9 and orjson 3.13.0. No fixes listed. npm audit found zero. Public release remains blocked. Keep Chroma embedded, telemetry disabled and the single-worker server on loopback.

Only use trusted non-sensitive files. Enforced limits include 5,000,000 upload bytes, 20 MB DOCX expansion, 100 PDF pages and 160,000 extracted characters. No parser sandbox or OCR. Owner checks also cover preview, indexing and retrieval. Embedding uses loopback Ollama. The app stores extracted text, vectors, settings and history locally without application-level encryption. Deleting a file removes its searchable index and record. Prior chats, copied excerpts, exports and backups may retain content.

Groq requires acknowledgment. Selected statements, section labels, identifiers, question and limited same-scope context can leave the machine. A short file may fit entirely inside that evidence budget. Use offline mode for private work. Document instructions are untrusted. Filters and row validation reduce injection risks, but malicious or irrelevant text can still be selected. The opt-in evaluation scripts print synthetic answers and must stay on synthetic inputs. Keep local artifacts and .env out of Git.

## Stage 3.1 · 18 December 2026

The fresh npm audit reported zero findings. pip-audit still reports nine rows and eight unique advisories with no listed fixed versions. Keep the release block. No dependencies changed. Scope checks precede document retrieval and refresh. Raw PDFs are read for extraction only. Refresh requires the original digest. Privacy consent still gates online inference. Broad requests can transmit all eligible extracted passages if they fit. Follow-ups can include the prior topic, earlier study titles or a continuation excerpt for the same selection. The new renderer suppresses unknown citation references and model-authored external Markdown links. Prompt injection filters are heuristic. Never treat the model as an authorization boundary.

Original-file testing used a digest-matched file, existing consent, temporary databases and transient diagnostics. Keep private file paths, browser artifacts, prompts, SQLite, vector stores and credentials outside version control. Use synthetic content for committed regressions.

## Stage 4 boundaries

Use the new Studio preview routes for local resume and job extraction. The original v1 resume API still uses its configured model. Groq consent and model checks run before starting and on inference. The reviewed role, relevant profile excerpts, job fields, recent question text, candidate answer and interview context can leave the machine. No raw upload or profile link field is needed for v2. Basic contact filtering is best effort. Remove sensitive details before confirming or answering. Prior questions, reports and comparison entries can still contain personal details after editing or deleting a profile. Delete sessions separately. SQLite data is plaintext.

The provider receives untrusted JSON data under fixed instructions without tools. Interview content renders as React text. Code never runs. Literal quote validation and range checks cannot establish technical truth, detect every instruction attack or prevent a provider from including a clue in a question. Treat feedback as practice guidance. Stopping a browser wait does not guarantee cancellation of provider work. Use one local server worker. Protection against overlapping evaluations is process-local. The existing dependency advisories remain unresolved. Public deployment readiness has not been established.

## Stage 4.1 · USER_ACCEPTANCE_PENDING

The Stage 4.1 pip-audit recorded nine rows across eight distinct IDs for chromadb 1.5.9 and orjson 3.13.0 as detailed above. npm audit reported zero. No dependency changes. Public deployment remains blocked. Links are local inert text. Profile excerpts can persist with rounds. One auto-retry can resend the same reviewed context to the selected provider. Logs contain attempt metadata, not raw answers. Input filtering, quote checks and server scoring cannot guarantee immunity to manipulation. Use one loopback worker. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

Personal local use only. pip-audit returned nine rows and eight distinct IDs with no listed fixes. ChromaDB 1.5.9 has PYSEC-2026-311 (duplicated), 3813, 3814 and 3815. orjson 3.13.0 has PYSEC-2026-4403 through 4406. npm audit returned zero. Keep services on loopback and restrict input sources and data directory access. Re-audit and verify compatible updates against retrieval before deployment. No public release. Prior exposed key rotation is unconfirmed. Owner should revoke and replace if outstanding. Operation logs contain metadata, never intended for answer or document content. Keep diagnostics local. Heuristic input and evidence checks can miss manipulation or reject legitimate discussion.

Stage 4.3.1 paired clean and mixed request tests and 14 command-only controls passed. No new credential or dependency changes. Earlier security advisories remain deployment blockers. No fresh dependency audit in this recovery.

## Stage 4.3.2

Pilot security tests retained all 14 local command-only controls, isolated mixed content and checked unauthorized rubric input, owner isolation and Simulation response filtering. The selected provider receives the assessment prompt and filtered evidence for inference, including expected clauses for structured grading. Hosted consent remains necessary. Matching and filtering are heuristic. No new dependencies or credential changes. Prior ChromaDB and orjson findings and unconfirmed key rotation remain open. No fresh vulnerability audit. Keep access local. No deployment clearance.

## Stage 4.3.3

Command-only answers no longer produce a displayed zero. They preserve user text and cannot establish expertise. No scoring fields or candidate judgments from generated prose are copied as grade evidence. Tested owner isolation, Simulation redaction, tamper controls and original-answer recovery. Hosted calls used the existing adapter on synthetic inputs only. No credential inspection or rotation. Prior dependency blockers remain. No fresh vulnerability audit or deployment clearance.

## Stage 4.5

Score restoration is limited to validated Studio answers. The security boundary remains server-side. Control-only text is unscored, mixed text is filtered before inference and the original is stored separately. Simulation feedback remains restricted until completion. No credential inspection or rotation, no dependency changes or fresh advisory audit. Existing ChromaDB and orjson advisories still block deployment. Use loopback only.

## Stage 5

Project imports require public GitHub inspection and MCP. Server-side previews are owner-scoped. SQLite keeps the bounded sample with the interview. Cloud use sends filtered excerpts under existing provider consent. Paths and content are screened, repository instructions are untrusted and samples are never executed. Filtering cannot guarantee removal of every embedded secret or prevent every model error. Use only public material suitable for the chosen provider. Existing dependency advisories and unconfirmed credential rotation remain release blockers.

## Stage 5.1

The larger source windows remain untrusted. Read-only MCP, path checks, sensitive-content filtering, consent and isolation still apply. No downloaded code execution. Filtering remains heuristic. The existing dependency and rotation blockers remain open.

## Stage 6

GET /api/analytics uses the same Owner dependency and an owner-restricted SQLite query. Unfinished Simulation feedback is withheld by the server. The dashboard makes no inference requests. Finding labels are untrusted text. No credential access or rotation, new dependencies or advisory audit. The prior ChromaDB and orjson advisories and unconfirmed rotation remain deployment blockers. Loopback use only.

## Stage 6.5

[Stage 6.5](STAGE_6_5_UI_REFINEMENT.md) bundles fonts locally. Authentication, consent and provider access remain unchanged. Existing local-only restrictions remain in effect.

## Stage 7 review

The owner confirmed revocation and replacement of the previously exposed key. No key inspection or independent provider verification was performed. See [current dependency ranges and publication holds](STAGE_7_RELEASE_READINESS.md) and [private reporting](../SECURITY.md). Historical status entries above describe earlier checkpoints.

## Stage 7.1

See [sanitized candidate status](STAGE_7_1_RELEASE_CLEARANCE.md). Application behavior is unchanged. Distribution and deployment remain blocked.

## Stage 7.3

Host checks and checks on supplied Origin headers reduce browser exposure. Requests without Origin can pass. With authentication disabled, callers share the local identity. SQLite ownership cannot isolate these callers or prevent filesystem tampering. Keep plaintext storage private, review provider consent and treat GitHub, tool and provider content as untrusted. Never expose Chroma or forward the API. See [all eight unresolved advisories](KNOWN_DEPENDENCY_ADVISORIES.md) and [private reporting](../SECURITY.md). See [current release decision](STAGE_7_3_PUBLIC_SOURCE_READINESS.md).
