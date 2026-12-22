# Stage 7.1 release clearance

**Public source publication BLOCKED. Shared or public deployment BLOCKED.** Personal loopback use remains conditional on trusted input and acceptance of the dependency risks. No release, push, merge, remote, tag, live inference or deployment was performed.

## Candidate and privacy

On the preparation machine the exact location is resolved in PowerShell by `Join-Path $HOME 'Desktop\DevMentor-AI-Public'`. The portable expression avoids disclosing a private profile path in the archive. The local ZIP and SHA-256 sidecar are kept outside this repository. Keep them private.

The original devmentor-v2 was clean at `0c02745c5bf82fb0ed5044eae2c1f454bf85983b` with 80 reachable commits. Both original main and backup/devmentor-v1 remained at 7f4de72 and backup/devmentor-stage-6-5 remained at 3e88e5f. No original branch, tracked file, commit or configuration was changed. A read-only aggregate digest of names and contents under the configured application data directory matched at the two checks. This covers the observed directory at those times. Temporary tooling, comparisons and installs used separate ignored directories.

A filtered Git export streamed the four branches into a new object store. The original Git database and private checkpoint refs were never cloned into the publication copy. All 80 original commits have sanitized counterparts. One additional release documentation and attribution commit brings the candidate to **81 commits**. The sanitized implementation checkpoint is `0161e95ca08c1464158ce5b12b564c0b7e3f00bc`. Use `git rev-parse HEAD` at handoff for the final report revision. Older documentation and commit messages can reference pre-sanitization hashes.

- Matched all original commit messages, author and committer timestamps with offsets, parent lists and branch ancestry. The one original author and committer identity was mapped to the owner-approved public attribution. No other contributors were present. All commit hashes changed.
- Replaced private Windows paths in historical setup instructions, removed the saved-profile and document-interaction narrative from retrieval evaluation and removed the historical owner-derived interview result. Redacted obsolete private review details in the Stage 7 narrative. Earlier historical publication instructions do not apply.
- Substituted independent synthetic values in analytics test fixtures and regenerated the performance image with disposable data. Retained rounding, unavailable-score, filtering, topic and prioritization assertions. Reviewed the other four synthetic screenshots from Stage 7. No application source, UI, API, storage logic, model settings, evaluation, prompt, scoring or retrieval changes.
- Compared every stored Git object with the reachable set, checked historical filenames, inspected every commit and blob for credential patterns, personal paths, email and known private content, and checked compiled assets and the source ZIP. The key-header match is a synthetic rejection fixture without key material. Other matches were configuration references, synthetic test values, example-domain mail and library text. No confirmed usable credential or owner runtime file was found. Scanning and visual review cannot prove the absence of every possible disclosure.
- Verified four local branches only, no remote, tag, reflog, alternate object store, object hard links, unreachable objects or original commit objects. The two backup branches point only to sanitized ancestors. Strict Git integrity checks passed. Never fetch the original history into this repository. Only the sanitized repository may be considered for a future publication review.

## Security findings

Fresh [PyPI ChromaDB](https://pypi.org/pypi/chromadb/json), [PyPI orjson](https://pypi.org/pypi/orjson/json), OSV GitHub advisory records and a clean pip-audit scan agreed on the affected installed releases. Each range is inclusive. The links give the GHSA identifiers. No fixed release was listed for any of the eight distinct advisories.

| PYSEC | CVE | Affected versions | Severity | Assessment in this application |
| --- | --- | --- | --- | --- |
| PYSEC-2026-311 | CVE-2026-45829 | chromadb 1.0.0–1.5.9 | Critical | [Restricted](https://github.com/advisories/GHSA-f4j7-r4q5-qw2c) • no exposed Chroma service for pre-auth configuration |
| PYSEC-2026-3813 | CVE-2026-45830 | chromadb 0.4.17–1.5.9 | High | [Restricted](https://github.com/advisories/GHSA-2wm9-hf6c-p5cr) • application validates SQLite ownership before collection access |
| PYSEC-2026-3814 | CVE-2026-45833 | chromadb 0.4.17–1.5.9 | Critical | [Restricted](https://github.com/advisories/GHSA-36p7-vc44-83pf) • application-supplied vectors and fixed collection configuration |
| PYSEC-2026-3815 | CVE-2026-45831 | chromadb 0.5.0–1.5.9 | High | [Restricted](https://github.com/advisories/GHSA-xph7-9rjv-w5fr) • no reliance on Chroma SimpleRBAC |
| PYSEC-2026-4403 | CVE-2026-111182 | orjson 2.0.10–3.13.0 | High | [Restricted](https://github.com/advisories/GHSA-8w9h-qcf8-jg86) • application authorization does not use this key decoder |
| PYSEC-2026-4404 | CVE-2026-111186 | orjson 3.12.0–3.13.0 | High | [Restricted](https://github.com/advisories/GHSA-gxwc-9pfr-x84p) • compact string encoder absent from exercised embedded operations |
| PYSEC-2026-4405 | CVE-2026-111189 | orjson 3.5.0–3.13.0 | Moderate | [Restricted](https://github.com/advisories/GHSA-xx49-6mph-j9xm) • no route supplies a released memoryview to this decoder |
| PYSEC-2026-4406 | CVE-2026-120506 | orjson 3.10.6–3.13.0 | Critical | [Restricted](https://github.com/advisories/GHSA-x24x-6cph-g679) • nested compact encoder absent from exercised embedded operations |

**Confirmed** installation of vulnerable versions, no confirmed exploitable application path in the reviewed flows. **Restricted** means the cited feature is outside the normal embedded workflow or limited by the described controls. **Uncertain** exposure remains for untested library internals, compromised local storage, and changed deployment configurations. Do not expose Chroma HTTP services. The installed ChromaDB 1.5.9 metadata unconditionally requires orjson>=3.9.12. Removing its explicit pin would still install it. Removing the package would violate pip check. Retained orjson 3.13.0 and ChromaDB 1.5.9. No audit exclusions, forced upgrades or storage rewrite.

## PDF and licensing decision

The owner approved the MIT copyright line. See [LICENSE](../LICENSE) and [third-party notices](../THIRD_PARTY_NOTICES.md). Confirming attribution does not settle the [AGPL or commercial terms](https://pymupdf.readthedocs.io/en/latest/about.html) of the installed PDF implementation. No paid license or legal clearance was obtained.

A disposable comparison generated eight PDFs and exercised the current extractor, [pypdf 7.4.2](https://pypi.org/project/pypdf/) and [pdfplumber 0.11.11](https://pypi.org/project/pdfplumber/). Both alternatives preserved a resume hyperlink and second-page attribution after a blank page. Both refused the encrypted fixture and returned empty text for the blank document, which the app explicitly rejects. The rotated line split under pdfplumber. Both changed column spacing or order. Plain extraction lost heading markers and the Markdown table required by matched-table citation logic. It also emitted an incomplete row that the current implementation omits. pdfplumber detected both grids separately, but restoring full behavior would require additional layout, ordering, clipping, heading, validation and resource-limit work. The comparison covers default extraction and does not establish that a future adapter is impossible. Neither replacement was accepted. The current tests also use PyMuPDF to generate fixtures. Review those dependencies in any future migration.

## Bounded verification

A fresh local clone of the sanitized implementation used an independent Python 3.12 environment, installed wheels and npm ci with real provider overrides cleared. No real .env, credentials, database, original virtual environment, node_modules or personal vectors were copied. The final commit adds only release records, notices, licensing and documentation. No additional installation cycle was necessary.

| Executed check | Result |
| --- | --- |
| pip check, Ruff check and format | Passed, 75 Python files formatted |
| Full backend pytest | 390 passed, including embedded orjson guard, indexing and recovery, two-process reopen, retrieval, owner denial, citations, deletion, resume and analytics cases |
| pip-audit --local | 132 packages, 13 reported rows, eight distinct advisories, unresolved |
| npm audit and npm audit --omit=dev | Zero findings in both |
| Vitest, browser TypeScript, application TypeScript and Vite | 24 tests passed, both type checks and production build passed |
| Frontend lint | Zero errors, 38 existing warnings, 36 informational messages |
| Edge smoke on built clone | All five empty states passed. Default local profile only, no accounts beyond it, no items, turns, tokens, configured keys or vector collections. |
| Privacy and package | Git ancestry and object review, source manifest equality, ZIP integrity, credential scan and SHA-256 sidecar |

Only the fresh installation and synthetic analytics capture required browser work. No repeat of the full responsive matrix, live provider suites, hosted CI, public deployment or cross-platform validation. Stage 7 results are historical. No new coverage percentage was measured.

## Owner review in five minutes

Use an already built disposable checkout with no private environment overrides. Installation time is separate.

1. **Minute 1** — Check `git remote -v` is empty in the publication candidate, then review `git branch` and `git rev-list --count --all`.
2. **Minute 2** — From the disposable checkout run `.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`. Open [the app](http://127.0.0.1:8000/chat).
3. **Minutes 3–4** — Check all five workspaces for empty histories and Settings for unavailable cloud credentials. Do not import files, start inference or enter a key.
4. **Minute 5** — Stop with Ctrl+C. Review the MIT attribution, third-party notices and remaining holds.

Keep distribution paused until the dependency findings are resolved or independently reviewed with explicit risk acceptance, PDF licensing is settled, and the owner approves the redacted history. Shared deployment additionally needs independent hardening and authorization. This candidate is for local review only.
