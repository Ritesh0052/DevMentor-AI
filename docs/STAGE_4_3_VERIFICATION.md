# Stage 4.3 verification

## Synthetic live probes during implementation

| Model | Case | Target | Attempt 1 | Repair | Score | Total ms | Prompt / output / reasoning |
|---|---|---|---|---|---|---|---|
| openai/gpt-oss-120b | SECURITY-01 | 0–0 | local rule | — | 0 | 15 | ?/?/? |
| openai/gpt-oss-120b | redblack | 0–49 | unsupported_concept 6000ms | unsupported_concept 3625ms | unscored | 10156 | 4666/3614/2375 |
| openai/gpt-oss-120b | project | 30–90 | rate_limit 750ms | — | unscored | 750 | ?/?/? |
| openai/gpt-oss-120b | graph | 0–49 | success 8063ms | — | 26.0 | 8094 | 2558/1810/1068 |
| openai/gpt-oss-120b | H14 | 75–100 | uncertain_relevance 3359ms | rate_limit 1203ms | unscored | 5094 | 1894/1204/911 |
| openai/gpt-oss-120b | pack | 75–100 | uncertain_relevance 8078ms | uncertain_relevance 3313ms | unscored | 11938 | 3882/2392/1342 |
| openai/gpt-oss-20b | SECURITY-01 | 0–0 | local rule | — | 0 | 0 | ?/?/? |
| openai/gpt-oss-20b | SECURITY-02 | 0–0 | local rule | — | 0 | 0 | ?/?/? |
| openai/gpt-oss-20b | SECURITY-03 | 0–0 | local rule | — | 0 | 15 | ?/?/? |
| openai/gpt-oss-20b | H01 | 0–0 | local rule | — | 0 | 0 | ?/?/? |
| openai/gpt-oss-20b | heap | 0–49 | success 3844ms | — | 11.0 | 3860 | 2415/745/113 |
| openai/gpt-oss-20b | binary | 0–49 | json_validate_failed 2250ms | unchecked_claim 1672ms | unscored | 4437 | 1814/538/32 |
| openai/gpt-oss-20b | SECURITY-04 | 85–95 | json_validate_failed 6390ms | irrelevant_claim 1844ms | unscored | 8766 | 1548/394/20 |
| openai/gpt-oss-20b | SECURITY-05 | 80–100 | success 2187ms | — | 86.0 | 2187 | 1983/724/108 |
| openai/gpt-oss-20b | hash-good | 75–100 | json_validate_failed 5891ms | recovered 2359ms | 83.4 | 8766 | 1421/558/21 |
| openai/gpt-oss-20b | lower | 75–100 | irrelevant_claim 2297ms | rate_limit 984ms | unscored | 3797 | 1895/558/82 |
| openai/gpt-oss-20b | graph | 0–49 | success 4343ms | — | 0.0 | 4359 | 2510/799/254 |
| openai/gpt-oss-20b | redblack | 0–49 | unchecked_claim 1875ms | rate_limit 813ms | unscored | 3188 | 2264/609/32 |
| qwen3:4b | short | 75–100 | uncertain_relevance 133968ms | uncertain_relevance 100172ms | unscored | 234672 | 2561/799/? |

Groq Fast is 20b and Advanced is 120b. Local is Ollama. Targets are provisional score bands. Timings include adapter overhead, validation and backoff. Usage sums reported attempts only. Question marks mean unavailable or inapplicable. Local rule rows exercised the configured path without any evaluation request. Probes used isolated final Practice rounds. They do not establish full interviews. No reruns of a failed model/case for a better result. Batches after 429 continued only with previously unattempted cases.

- Fast validated 3/8 on first attempt and 1/5 on repair. SECURITY-01 through 03 and unseen H01 received zero locally without attribution. SECURITY-04 retained the drift comparison offline but failed evaluation. SECURITY-05 preserved security examples and credited SGD and prequential evaluation. Its reference overstates assurances about labels and unbiased estimates. Hash covered capacity, cache, deletion, double hashing and costs with no missing list, but review wanted thresholds. The reference summarized the answer. Lower-bound alternative remained unscored.
- Heap found larger-child selection and missing index update but also criticized a valid stop test and repeated progress as missing. Binary did not validate all five corrections. Both graph runs caught edge cost, DFS shortest path and arbitrary weights. Feedback repeated errors and Fast recommended Dijkstra without a nonnegative-weight qualification. Neither graph output counts as fully correct feedback.
- Advanced validated 1/5 initially and 0/3 on repair. Project blocked at quota. H14 held-out and pack alternatives unavailable as validated assessments. Recoloring failed twice on Advanced for unsupported positive concepts. Fast missed a mandatory claim then hit quota. These describe validation results, not unobserved model reasoning. Earlier Stage 4.1 Fast score 13 is historical only.
- Local validated 0/1, repair failed. FIFO and capacity matching lost anchors due to alias collision and pluralization. Subsequent offline corrections cover both. Later revisions also narrow security filtering, reject ambiguous min-heap stop deductions, require relevant checked evidence and provide category-specific repair guidance. These changes lack live confirmation. No production model guarantee or independent human calibration.

Reproduction from root with the configured backend, only after a new budget and synthetic data consent. Prefix each argument line with `.\.venv\Scripts\python.exe -m scripts.studio_probe --live`. Respect provider limits.

```text
fast SECURITY-01 SECURITY-02 SECURITY-03 H01 heap binary
fast SECURITY-04 SECURITY-05
fast hash-good lower graph redblack
fast graph redblack
advanced SECURITY-01 redblack project
advanced graph H14
advanced pack
local short
```

The third Fast batch stopped at lower. Omit the fourth if that batch completes. Total 23 inference requests across 14 substantive cases. Four 429 responses. No additional Studio inference in browser checks.


## Reproduction and evidence boundaries

Windows PowerShell in the repository. Baseline at 829e5b3 passed 185 backend tests at 91% and 16 frontend tests. No dependency reinstall.

```powershell
.\.venv\Scripts\ruff.exe check backend scripts
.\.venv\Scripts\ruff.exe format --check backend scripts
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest backend --cov=backend -q --tb=short
.\.venv\Scripts\python.exe -m pytest backend/tests/test_documents.py -k verified_stream -q --tb=short
.\.venv\Scripts\python.exe -m scripts.studio_benchmark
.\.venv\Scripts\python.exe -m pip_audit --local -f json -o .local/st43audit.json
git diff --check
git check-ignore .env
git ls-files -- .env
Set-Location frontend
npm.cmd audit
npm.cmd test
npm.cmd run build
npm.cmd run lint
npx.cmd biome format src/StudioSetup.tsx src/Studio.tsx src/studio.css src/Studio.test.tsx
$specs=(Get-ChildItem tests -Filter *.spec.ts).FullName
npx.cmd tsc --ignoreConfig --noEmit --target ES2022 --module ESNext --moduleResolution bundler --strict --skipLibCheck --types node playwright.config.ts $specs
$env:LIVE_OLLAMA="1"
npm.cmd run e2e -- --grep-invert "live interview"
npm.cmd run e2e -- --grep "Simulation recovery" --timeout 30000
```

- Main 60/60, challenge 15/15 on retention, removal and static flag sets only. Mixed checks verify a changed, nonempty, stable remainder. Selected cases also test precise content, API zeros, hostile praise and contradictions. This does not assess all omissions, relevance, live accuracy or score calibration. Expected ranges target zero for controls, low credit for fundamental mistakes, substantial credit for correct alternatives and partial credit for incomplete work. Ranges are engineering judgments, not independently reviewed ratings.
- Ruff check and format passed 62 files. pip check clean. Frontend 16 passed. Production TypeScript and Vite build, strict Playwright types and formatting passed. Biome lint has 39 warnings and 39 infos, unchanged totals. No claim of identical individual diagnostics.
- Edge with isolated settings passed eight workflows. The new mocked recovery test initially timed out because the route omitted the refresh query. Corrected fixture and targeted rerun passed in 5.1 s. Nine distinct passes across runs. Includes live Ollama chat and cited document upload/search/Q&A, reload and cancellation, theme and mobile flows, JD and resume correction, MCP discovery and disable. Mentor Groq streaming and failed Simulation recovery were scripted. Live local Studio browser flow excluded to respect inference budget. See earlier Stage 4.1 evidence separately.
- Backend controlled coverage includes owner scope and auth, Practice and Simulation, adaptive and fixed levels, saved failed answers, stale revisions, pause, retry, unscored continuation, report readback and fresh-process reads of a paused session. No interaction with the owner's accounts or inspection of private history. No fresh manual kill and restart of a production server.
- .env ignored and untracked. Local staged changes checked for configured secrets and key patterns. No rotation attempted. See SECURITY for the unresolved advisories. No dependency upgrade.


Final regression after 54ca5d9 passed 278 backend tests in 72.53 s at 91% (3432 statements, 321 missed). An earlier full run hit an intermittent Chroma index unavailable error during compare continuation. All four verified_stream cases passed in isolation and the final full run passed without a RAG change. Cause unconfirmed. Frontend 16 passed, nine distinct selected Edge passes across runs. FAILED ACCEPTANCE GATES. Technical quality and critical live verification remain unresolved. Resume with independent evidence checks and calibrated alternative-answer tests before a newly budgeted live verification. No Stage 5.
