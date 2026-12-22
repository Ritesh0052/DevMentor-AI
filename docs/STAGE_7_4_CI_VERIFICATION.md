# Stage 7.4 • Independent CI checks

**Remote CI PENDING. Release security gate BLOCKED.** GitHub source distribution remains conditional on review of the exact revision, the [source-only risk decision](STAGE_7_3_PUBLIC_SOURCE_READINESS.md) and separate owner approval. Public or shared hosting, binaries and containers remain blocked. No visibility change or push in this stage.

## What failed

The owner reported that [run 51097065453](https://github.com/Ritesh0052/DevMentor-AI/actions/runs/51097065453) failed on pip-audit with 13 rows for eight IDs. Installation, 24 frontend tests and npm audit reportedly passed. The available browser returned a signed-out 404 and no authenticated GitHub connector or CLI was available. Original step logs, backend counts, coverage and individual browser outcomes remain unverified.

At 7a9a699 the single tests job ran setup, backend checks through pytest, frontend checks through Playwright, npm audit and finally Python audit. Only the final step explicitly ran after either success or failure. A successful npm audit implies earlier application steps exited successfully under normal GitHub step conditions. The final audit could fail the job but could not skip earlier commands. No skipped application step is established by the evidence. The Node warning was separate from the audit exit.

## Updated Verify workflow

Push and pull request still trigger [check.yml](../.github/workflows/check.yml). Three Ubuntu jobs have no dependencies or shared failure condition.

| Check | Scope |
| --- | --- |
| Application Verification | Python 3.12 installation, pip check, Ruff lint and format, pytest with backend coverage, npm ci, lint, Vitest, application TypeScript and Vite build, browser TypeScript, Chromium installation and Playwright |
| Dependency Security Audit (npm) | Node 24, npm audit directly against the frontend lockfile |
| Dependency Security Audit (Python) | Fresh Python 3.12 environment, same backend requirements, pip-audit --local |

Failures propagate directly. Either audit can fail Verify while the other jobs finish. No exclusions, failure overrides, reduced coverage or CI permission expansion. If branch rules require the old tests check, review them after the first run and require all three new checks. No remote rules were edited.

[GitHub's Node 20 retirement](https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/) affects the actions' own runtime. Replaced checkout v4, setup-python v5 and setup-node v4 with full commit pins for [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1), [setup-python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0) and [setup-node v7.2.0](https://github.com/actions/setup-node/releases/tag/v7.2.0). All three official action manifests declare node24. The application already used Node 24. Checkout persists no credentials and permissions remain contents read only.

## Local verification • Windows, 22 December 2026

Used a fresh ignored Python 3.12.7 environment, Node 24.12.0 and synthetic temporary storage with provider overrides and live switches cleared. Sandbox installation attempts failed before verification. Retried the unchanged manifests with network access. A Windows log path containing a colon prevented the browser type command from starting, so it ran separately.

| Check | Result |
| --- | --- |
| Backend dependencies and Ruff | Installed, pip check passed, lint passed, 75 files formatted correctly |
| Backend pytest with coverage | 390 passed, zero failed or skipped in 135.48 seconds. Coverage 92% (4,469 statements, 373 missed) |
| Frontend | npm ci passed. Biome exited 0 with 38 warnings and 36 informational messages. Vitest passed 24/24 across six files. Both TypeScript checks and Vite production build passed |
| Playwright | 12 passed, zero failed, three opt-in live Ollama scenarios skipped. Windows uses Edge. Hosted Linux Chromium remains pending |
| npm audit | Exit 0, zero reported vulnerabilities |
| Python audit | Exit 1, 13 rows, eight distinct IDs, no fixes listed |
| Workflow | Parsed YAML and compared all 13 functional commands and working directories to baseline. Verified separate audit commands, triggers, no job dependencies, no conditional or error overrides, read-only permissions, immutable pins and disabled checkout credential persistence |

ChromaDB 1.5.9 reported PYSEC-2026-311, PYSEC-2026-3813, PYSEC-2026-3814 and PYSEC-2026-3815. orjson 3.13.0 reported PYSEC-2026-4403, PYSEC-2026-4404, PYSEC-2026-4405 and PYSEC-2026-4406. See [exposure and limits](KNOWN_DEPENDENCY_ADVISORIES.md). No live inference was requested.

## Checkpoint and owner handoff

The clean main baseline was `7a9a6999056a64ec174ebf9df599d47386994bb7` with 83 commits. The single Stage 7.4 commit brings main to 84. Its full hash is resolved below from the addition of this report, since a literal self-hash would change the commit. Expected final working tree is clean. Only check.yml, README.md, the historical runbook warning in STAGE_7_3_PUBLIC_SOURCE_READINESS.md and this report changed. Application code, manifests, lockfiles, tests and backup refs are unchanged. The original repository was not accessed. Reachable text and filename screening found only the previously reviewed synthetic key header, no confirmed private data or credential. Pattern screening cannot guarantee absence.

After review, run in the sanitized checkout using PowerShell. Confirm the printed SHA against the handoff before pushing only main to the existing private origin.

```powershell
$tip = git log -1 --format=%H --diff-filter=A -- docs/STAGE_7_4_CI_VERIFICATION.md
$tip
if (!$tip -or (git rev-parse HEAD) -ne $tip -or (git branch --show-current) -ne 'main' -or (git status --porcelain)) { throw 'Check revision and working tree' }
if ((git remote get-url --push origin) -ne 'https://github.com/Ritesh0052/DevMentor-AI.git') { throw 'Check destination' }
git -c push.followTags=false push origin refs/heads/main:refs/heads/main
if ($LASTEXITCODE) { throw 'Stop and inspect push failure' }
git ls-remote --heads origin refs/heads/main
Start-Process "https://github.com/Ritesh0052/DevMentor-AI/actions/workflows/check.yml?query=branch%3Amain"
```

Match the remote SHA to $tip and open the push run for that commit. Wait for all three jobs to finish. Verify backend counts and coverage, browser counts, both audit summaries and any action warnings. Retain the run URL and conclusions. A missing, skipped or cancelled check is not a pass. Expect the overall run to fail while the Python findings persist.
