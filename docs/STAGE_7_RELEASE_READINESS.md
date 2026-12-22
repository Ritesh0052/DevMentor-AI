# Stage 7 • Local release candidate review

The owner accepted Stage 6.5. No design or feature changes. Proposed review identifier **2.0.0-rc.1**, following the V2 roadmap and a prerelease convention. There is no established project-wide release version policy. The private frontend package version remains unchanged. No version, license or tag was assigned.

## Decisions and release notes

| Scope | Decision | Evidence and remaining action |
| --- | --- | --- |
| Personal use on this computer | **CONDITIONAL** | Keep a single worker on loopback, use trusted files, protect plaintext storage, review cloud consent and accept the residual dependency risks. |
| Public source, including the ZIP | **BLOCKED** | Historical privacy findings, license clearance and eight unresolved dependency advisories require review. Keep the candidate private. |
| Shared or public hosting | **BLOCKED** | No approval, hostile-input sandbox, production identity controls or independent deployment assessment. |

Started with a clean `devmentor-v2` at `3e88e5fced216f886dac95c4ad440570e4e9714c` (77 reachable commits). The Stage 6.5 backup points there. Both main and backup/devmentor-v1 point to `7f4de7298f91a895142b8196117347b5806a1604`, an ancestor of HEAD. No remotes were configured. All branches are contained in the candidate history. No existing commit, author or timestamp was rewritten.

- `34f3e7cc0d4badf971749dfb94835676412a7e85` removed private references from current documentation, switched both setup scripts to npm ci, checked Windows prerequisites, corrected the legacy Docker context to include the question bank and font licenses, expanded the safe environment template, added CI audit and browser type checks, and added three isolated tests.
- `b7d1c9390745a21499e6e12f133c64e6bc30433e` introduced the V2 README, five screenshots, contribution and reporting guidance, and current installation, API, troubleshooting, architecture and security notes.
- The final verification commit contains this report. Retrieve its exact hash with `git log -1 --format=%H -- docs/STAGE_7_RELEASE_READINESS.md` at handoff or inspect the Git ZIP comment. A commit cannot embed its own hash.

No backend runtime files, schema, API contracts, dependency selections, frontend application code, prompts, scoring, retrieval, branding or stored preferences changed. The Windows and POSIX setup scripts previously allowed npm install to update the dependency graph. npm ci enforces the lockfile. Run setup only in a fresh checkout. No model download or .env overwrite occurs. The existing container workflow was inspected but not built or approved for hosting.

## Supply chain

Windows checks on 22 December 2026 used Python 3.12.7, Node 24.12.0, npm 11.6.2 and Git 2.55.0. Inspected backend/requirements.in and the combined 132-line Windows-aware runtime, development and transitive requirements.txt. Most pins are exact. pip has a minimum, so resolution can change. Python artifacts are not hash-locked. The npm lock contains 333 package entries including optional and development packages. Six nested WebAssembly dependencies are bundled in their parent. No off-registry resolved URLs were found.

Fresh `python -m pip_audit --local -f json` found 13 rows, eight distinct advisories after alias deduplication. The Windows package versions and latest [ChromaDB](https://pypi.org/project/chromadb/) and [orjson](https://pypi.org/project/orjson/) releases matched. No fixed release was listed in PyPI or OSV for any row. Ranges below are inclusive, using the GitHub advisory records via OSV. Severity refers to the package advisory. No forced upgrade, suppression or downgrade.

| PYSEC-2026 suffix | CVE-2026 suffix | Package and affected range | Severity | Issue and advisory |
| --- | --- | --- | --- | --- |
| 311 | 45829 | chromadb 1.0.0–1.5.9 | Critical | [Pre-auth code injection](https://github.com/advisories/GHSA-f4j7-r4q5-qw2c) |
| 3813 | 45830 | chromadb 0.4.17–1.5.9 | High | [Authorization checks](https://github.com/advisories/GHSA-2wm9-hf6c-p5cr) |
| 3814 | 45833 | chromadb 0.4.17–1.5.9 | Critical | [Code injection](https://github.com/advisories/GHSA-36p7-vc44-83pf) |
| 3815 | 45831 | chromadb 0.5.0–1.5.9 | High | [Tenant authorization](https://github.com/advisories/GHSA-xph7-9rjv-w5fr) |
| 4403 | 111182 | orjson 2.0.10–3.13.0 | High | [Decoded key confusion](https://github.com/advisories/GHSA-8w9h-qcf8-jg86) |
| 4404 | 111186 | orjson 3.12.0–3.13.0 | High | [Compact string encoding overflow](https://github.com/advisories/GHSA-gxwc-9pfr-x84p) |
| 4405 | 111189 | orjson 3.5.0–3.13.0 | Moderate | [Released memoryview](https://github.com/advisories/GHSA-xx49-6mph-j9xm) |
| 4406 | 120506 | orjson 3.10.6–3.13.0 | Critical | [Nested array encoding overflow](https://github.com/advisories/GHSA-x24x-6cph-g679) |

ChromaDB 1.5.9 runs embedded with Rust bindings, application vectors and SQLite owner checks. No public Chroma server, model configuration or tenant RBAC endpoints are offered. orjson 3.13.0 is transitive. The embedded-path regression denies both orjson conversion functions during index, query and delete. This limits demonstrated exposure without ruling out other paths. The new test opens the same synthetic store in two processes, retrieves the original text and deletes the collection. Existing tests cover interrupted indexing, foreign IDs, embedding mismatch and deletion. No migration or cross-version compatibility claim. Recheck patches on a disposable copy, including reopen and retrieval, before changing either pin.

The MIT file still contains an unresolved copyright placeholder. The owner requested MIT compatibility review. Do not fill or publish it without confirming rights. Installed metadata includes Apache-2.0 for ChromaDB, MPL-2.0 AND (Apache-2.0 OR MIT) for orjson, MIT for FastAPI, MCP and python-docx and BSD-3-Clause for lxml. [PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html) offers AGPL or commercial terms. Review the whole PDF stack including layout and pymupdf4llm with the rights holder or counsel before choosing compliant distribution, a commercial license or a separately verified replacement. An MIT label alone cannot settle dependency obligations. npm metadata includes MIT, Apache, ISC, MPL, BlueOak, BSD and CC0 variants. Inter and JetBrains Mono ship with SIL OFL 1.1 notices. This is a metadata review, not legal clearance.

## Security boundaries and privacy

- Argon2 password hashes, validated local names and password length, process-local attempt limits, random tokens stored as digests, eight-hour expiry, HttpOnly and SameSite Strict cookies, Secure on HTTPS, and server-side logout. Registration is open to local callers. Authentication is optional and off by default. Two-account tests cover settings, chats, files, resumes, interviews, reports and analytics, including missing and foreign IDs.
- The documented server binds to 127.0.0.1. Trusted hosts allow localhost, 127.0.0.1 and the test host. The middleware validates supplied origins against the two loopback names on ports 8000 and 5173. No broad CORS grant. Requests without Origin are possible. There is no independent anti-CSRF token. Do not rely on these controls for shared machines or public hosting.
- The request ceiling is 5,200,000 bytes with transfer-encoded requests rejected. File validation includes unsafe names, extensions, malformed data, a 5 MB upload cap, a 20 MB DOCX expansion limit and PDF page/text checks. Extraction is in memory. Native parsing and resource exhaustion remain risks. Document deletion cannot purge passages already copied to conversations or exports.
- Agent calls use registered tools, schema validation, duplicate and step limits, bounded requests and timeouts. The packaged MCP process uses the Python module directly. Optional HTTP MCP is restricted to a configured loopback endpoint. GitHub reads validate the public URL, use a fixed API destination, reject redirects and bound the sample to five files. No arbitrary shell or repository execution is offered. Keep optional external tools disabled with sensitive material.
- Uploaded and remote text is untrusted. Citation validation, abstention, manipulation checks, server-side scoring, deferred Simulation feedback and saved-answer recovery were retained. Prompt injection and inaccurate assessments remain possible. Groq consent can transfer conversation context, excerpts, code, profiles, interview content and repository samples. Local embeddings stay local. A fast provider failure does not authorize a different provider.

### History and secrets

Historical private review details omitted. See Stage 7.1 for the sanitized candidate.

## Executed verification

| Check | Observation |
| --- | --- |
| Before edits | pip check clean, pytest 387 passed, Vitest 24 passed. Prior 6.5 browser and 60 layout combinations are historical evidence only. |
| Backend | Ruff check and format check passed for 75 files. pip check passed. `python -m pytest backend --cov=backend -q` passed 390 tests, 92% coverage (4,469 statements, 374 missed). |
| Frontend | Vitest 24/24 across six files. Biome lint 0 errors, 38 warnings and 36 informational messages, same counts as Stage 6.5. Browser tsc passed. Both fresh installs ran the app TypeScript check and Vite production build successfully. |
| Browser | Edge Playwright passed 12 offline tests. Three live Ollama scenarios (local chat and cited Q&A, interview and report, resume review) skipped by their existing opt-in guards. Live Groq scenarios were not selected. No generation requests or model downloads for this stage. |
| Dependencies | npm audit full and production only returned zero in both the project and clean clone. Both 132-package Python scans found the same eight distinct advisories. pip check also passed in both new environments. |
| CI | Existing Ubuntu workflow retained read-only permissions. Checkout credentials are not persisted. Added strict browser type checking and npm and Python audits to tests, Ruff, application build and Chromium. No personal keys, deployment or artifact upload. Parsed YAML locally. GitHub-hosted execution unverified. The audit step deliberately returns failure on outstanding findings. |

Regression coverage included registration, logout and foreign resource rejection, chat streaming and persistence, synthetic embeddings, file limits, evidence validation, interrupted indexing, Studio configuration, pause/resume, Practice and Simulation redaction, failure recovery, saved reports, bounded repository sampling, historical analytics, filter changes, theme persistence and mobile navigation. Citation presentation was also exercised by opening the fixture source for the README capture. Test fixtures do not establish live model quality. No Linux, macOS, container, live model or public hosting validation.

### Installation and package checks

- Used a local `git clone --no-local --single-branch --branch devmentor-v2` at 34f3e7c and an independent extraction of `git archive --format=zip` at b7d1c93. These revisions differ only in documentation. Each used its own Python 3.12 virtual environment, installed wheels, npm ci and production build. The clone ran scripts/setup.ps1 with a pre-created venv. The ZIP used the documented direct commands with pip --no-compile. Package caches were available. No copying site-packages, node_modules, environment files or owner storage.
- Cleared inherited provider, DM_ and Python path overrides for the test processes. Verified local backend imports, separate data paths, missing keys and no .env before startup. A temporary external test driver used only the installed copy for application modules and Playwright. Each installation served on 127.0.0.1:8000 and stopped afterward. Edge confirmed empty chat, library, interview, project and analytics views in both. Each database had only the default local profile with empty preferences, no other accounts, tokens, items or turns. First opening the vector client created an empty local collection store. The separate persistence test exercised actual indexing and reopening with synthetic vectors.
- Compared a read-only aggregate digest of relative filenames and contents in the configured owner data directory before and after testing. It matched. No owner data migration, reindex or modification was requested. The comparison covers that directory at the two observation times only.
- The final archive is regenerated from the report commit with the same runtime and test files. It includes exactly 200 tracked files, including synthetic samples, source, tests, dependency files, .env.example, docs, screenshots, question bank, font licenses and the existing incomplete license. Checked ZIP integrity, manifest equality and the exclusions above. Only this report changed after the archive installation test. The SHA-256 sidecar identifies the final local archive. Keep both private.

Reproduce from a reviewed, clean HEAD in PowerShell. Use an unused output directory.

```powershell
New-Item -ItemType Directory -Path .local/review
git archive --format=zip --output=.local/review/DevMentor-AI-v2-source.zip HEAD
Get-FileHash .local/review/DevMentor-AI-v2-source.zip -Algorithm SHA256
```

For a new installation follow the [Windows setup and verification commands](../README.md#start-on-windows). For an already built local copy run from its repository root.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [Technical Mentor](http://127.0.0.1:8000/chat). Stop with Ctrl+C.
