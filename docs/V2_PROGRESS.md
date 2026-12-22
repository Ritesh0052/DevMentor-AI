# 2.0 checkpoint

Stage 0 audit complete at v1 base 7f4de72. No user modifications present. Branch devmentor-v2. Files changed in this milestone are AGENTS.md, V2_AUDIT, V2_ROADMAP, V2_PROGRESS, V2_TEST_REPORT, V2_PERFORMANCE, FEATURE_MATRIX and SECURITY. Next implement Stage 1 only. Owner acceptance pending. No Stage 2 authorization.

## Stage 1 · USER_ACCEPTED

Stage 0 commit 02d4ecd. Stage 1 provider integration IMPLEMENTED and AUTOMATED_TESTS_PASSED, with LIVE_VERIFIED synthetic chat for both Groq models, a separate JSON probe, independent local embedding and optional offline chat. No credential blocker remains. No application data was migrated. Manual test instructions are in V2_TEST_REPORT. Timings and limitations are in V2_PERFORMANCE.

Files changed in Stage 1 include .env.example, README, backend/{config,groq,llm,api,main,store}.py, backend/tests/{conftest,test_groq}.py, frontend/src/{api.ts,Chat.tsx,main.tsx}, frontend/playwright.config.ts, frontend/tests/groq.spec.ts, scripts/{chain_live,repository_live,studio,tools_live,v2_chat}.py and the current V2 reports, FEATURE_MATRIX and SECURITY. Existing v1 smoke scripts explicitly retain local mode to avoid quota usage. The real .env stays private and ignored.

Observed 78 passing Python tests, 88% coverage, 5 passing frontend units, one passing Groq Edge workflow and two passing local Edge regressions. First visible text sometimes exceeded two seconds. Remaining constraints include per-process usage, live account limits, eight open advisory IDs and v1 UI complexity. Production and later-stage acceptance remain out of scope.

Owner accepted all six final cases after 2dffc08 and authorized Stage 2 only.

Original integration commit 8abd674 on devmentor-v2. main and backup/devmentor-v1 remain at 7f4de72. The staged implementation patch, tracked files, compiled assets and v2 logs were checked for the configured key without printing its value. No matches found. No push.

## Stage 1 Advanced correction · USER_ACCEPTED

The owner passed basic technical questions, DSA and complexity, memory, debugging, interview preparation and persistence. Advanced URL design failed. The old configuration reproduced a length finish. The updated chat budgets, usage capture, persisted warning and manual continuation passed automated verification. Technical accuracy remains variable. See the correction sections in V2_PERFORMANCE and V2_TEST_REPORT before retesting.

Changed .env.example, backend/{api,config,groq,llm,store}.py, backend/tests/test_groq.py, frontend/src/{Chat.tsx,api.ts,api.test.ts}, frontend/tests/groq.spec.ts, scripts/v2_chat.py and the progress, performance, testing, security and feature records. The correction is the local checkpoint following 8c10313. No push. The owner confirmed the Advanced correction.

## Stage 2 · USER_ACCEPTED

IMPLEMENTED and AUTOMATED_TESTS_PASSED. LIVE_VERIFIED for the documented synthetic chat cases only. Technical review found errors in generated examples. No claim of general answer correctness.

Technical Mentor uses the existing chat API with mentor=true. It bypasses agent discovery and calls the selected streaming provider once for plain chat. Legacy API clients retain their tool path. 87 backend tests passed, including a local profile with legacy permissions. The first local milestone is 914ace0. The browser now opens Technical Mentor with five primary destinations and Settings as a utility. Overview, standalone coding and Integrations have left the shell. Legacy code, tools and repository backends remain available. The source picker inserts text for review before Send. Standalone bounded arithmetic can complete locally without model inference.

Frontend changes cover main, Chat, Practice, common, api, style, the three existing page headings and provider permission guidance, Vite grouping, Playwright configuration, unit tests and Edge workflows. Backend changes cover api, groq and their regression tests. See V2_TEST_REPORT for reproduction, V2_PERFORMANCE for measurements and SECURITY for the unresolved advisory identifiers. No data migration, branch switch, dependency installation or push. Owner approved 85c44b2 with the five technical limitations tracked in V2_ROADMAP.

## Stage 3A · baseline

Branch devmentor-v2 was clean at 85c44b2. Audit found semantic-only search, loss of indentation and colon lines, a second inference attempt on abstentions and no persistent failure state. Measure the new Relay set before changing production code. Preserve v1 data and benchmarks. Stage 4 blocked pending owner approval.
Baseline completed with scripts.relay against local Ollama. See RAG_EVALUATION. Next 3B extraction, indexing and lifecycle tests.

### 3B · extraction and persistence

32 targeted tests passed with .venv/Scripts/python.exe -m pytest backend/tests/test_rag.py backend/tests/test_documents.py backend/tests/test_regressions.py -q. Updated config, sample environment, API, lifespan, rag.py and document tests. Preserve old v1 chunk reconstruction until explicit reindex. New uploads retain retry state after model failures. No user data opened. Next compare rankings and chunk sizes in scripts/relay.py.

### 3C · retrieval

33 targeted tests passed. backend/ranking.py and rag.py combine local cosine results with BM25 over the selected verified passages. scripts/relay.py measures both on identical queries, with secondary chunk and identifier probes. Next implement validated streaming and citations.

### 3D · grounded generation

39 targeted tests passed. backend/grounding.py validates streamed evidence commands and renders only extracted statements and bounded local transformations. API and Groq usage now include workflow, timings and input counts. scripts.relay_live verified eight direct API streams, including three refusals, one partial, one contradiction and injection filtering. Removed repeated conflict quotes after review. Next implement library, workflows and clickable evidence in React, then full regressions.

### 3E · Document Intelligence workspace

Shared Chat, common answer renderer, Library, styles, API types, routing, Playwright and frontend tests updated. Edge live document test passed all four workflows using synthetic Relay files, including light/dark and mobile inspection. Fixed a controlled checkbox race found by Edge. 9 frontend unit tests, production build, TypeScript and lint passed with diagnostics. Next run Stage 1/2 regression workflows and full backend tests, investigate any failures and finalize reports.

### Stage 3 · USER_ACCEPTED after Stage 3.1 corrections

IMPLEMENTED. AUTOMATED_TESTS_PASSED for the checks in V2_TEST_REPORT. LIVE_VERIFIED on synthetic data only. Local checkpoints 3A cb1f60e, 3B de438f9, 3C ceec72b, 3D 90d48e9 and 3E cbd65e8. The final checkpoint covers backend/rag.py, grounding.py, document tests, Library, browser test formatting, relay_live.py, README and the evaluation, testing, performance, roadmap, architecture, API, feature and security reports. Use git diff --name-only 85c44b2 HEAD for the complete inventory.

Final checks used the venv Python with -m pytest backend --cov=backend -q --tb=short (99 passed, 89%), pip check, Ruff, scripts.relay, scripts.relay_live and its --remaining-missing subset. Frontend npm.cmd test (9), lint with warnings, strict TypeScript, build, npm audit, six Edge regressions and the four-workflow Edge case passed. Reproduction commands are in V2_TEST_REPORT. Relay recall@5 97.44%, MRR .9744. One shuttle paraphrase miss. Live Groq 12 Ask checks plus four browser workflows. Six of six checked references supported the facts and seven of seven missing cases abstained. Local Qwen sick leave fixed and verified. No universal accuracy claim.

BLOCKED for public release by eight unresolved dependency advisory IDs. No OCR, bounded coverage, fresh-process search latency and a transient simulated continuation failure documented in linked reports. No new dependencies, user data migration or push. Initial manual testing led to the corrections below. No authorization for Stage 4 or later.

## Stage 3.1 · USER_ACCEPTED for personal local use

Owner rejected Stage 3 answer quality. At clean 37e7dcd matched the 12-page original by digest, confirmed existing consent and inspected only the corresponding five turn shapes. Four fresh isolated Advanced reproductions through the API yielded eight FACT selections on the contents page, UNKNOWN, five separate selections of the same passage and five rows including broken comparison cells. Raw commands were faithfully rendered and persisted. No parser errors in the saved cases. Ask was transmitted on all five, without intent routing. No similarity cutoff. The five-hit context and eight-command verbatim selector could neither synthesize nor produce ten questions. Sorted plain PDF extraction interleaved columns. PyMuPDF detected the actual 5 × 3 comparison and fourteen numbered substantive sections were identifiable apart from the overview. Next implement safe PDF refresh, generative routing and validate against these cases. No Stage 4.

### 3.1A · extraction and selection

New pdf_text.py reconstructs detected rectangular tables, identifies prominent headings and removes repeated edges. rag.py and api.py support a digest-checked PDF refresh, with new pages swapped only after replacement indexing. Older stored text lacks original geometry. Library prompts for the same original PDF. evidence.py routes intent, samples across sections when bounded and adds neighboring passages. A synthetic PDF revealed spacer columns and study tests caught an overly aggressive near-duplicate heuristic. Fixed both, then 41 targeted tests passed. Real Advanced summary explained major sections, the Edge study run produced ten questions and Lost in the Middle used one citation. Comparison and follow-up validation still under investigation. Next verify corrected syntax handling, privacy, regressions and full acceptance.

### 3.1B · Implementation verification

Local 0c5d560 covers extraction, refresh and evidence planning. fee5a51 covers synthesis, scope, study parsing, React and regressions. Verified 119 backend tests (89%), 9 Vitest checks, strict test type check, build, Ruff, pip check, six Edge regressions, original PDF and synthetic live browser scenarios. See V2_TEST_REPORT for commands and intermediate failures. RAG_EVALUATION and V2_PERFORMANCE record output review, 14/14 numbered sections on the final Fast summary check, 10 Advanced study answers, scoped follow-up, comparison and the cold/offline limitations. The last synthetic inline-marker correction was verified in pytest. No public release. Existing eight unique dependency advisories remain.

The owner evaluated all ten requested questions on the original AI Fundamentals PDF at the d47e135 checkpoint and accepted Stage 3 and Stage 3.1 for personal local use. Both manual requests received 22/22 eligible passages. The summary cited 13/14 sections and detailed revision notes cited 12/14. See the [manual results](V2_TEST_REPORT.md#owner-acceptance) and [future improvements](V2_ROADMAP.md#document-intelligence-improvement-backlog). Wait for the separate Stage 4 prompt. No change was made to the existing production index or conversations. Full modified file list via git diff --name-only 37e7dcd HEAD. No Stage 4 work or push authorized.

## Stage 4 · Interview Studio · IN_PROGRESS

Authorized after acceptance at 2273951. Clean devmentor-v2 baseline on Windows, 119 backend tests passed in 30.09 s with 89% coverage and nine Vitest cases passed. pip check, Ruff and format passed. The original four-score flow saved answers only after two calls, adjusted fixed difficulty and exposed hints in delayed mode. Reuse SQLite items and owner checks. Add local profile review, validated five-criterion evaluation and retryable session state. Next verify synthetic server tests, then build the Studio interface and exercise live workflows. No Stage 5 or 6.

### Server checkpoint

Implemented versioned sessions, profile and job review, per-step inference, retry, weighted rubrics and delayed disclosure in backend/{studio,rubric,profiles,interview,main,llm,groq}.py. Seven backend/tests/test_studio.py cases passed, Ruff import order fixed. scripts/studio_quality.py found Fast initially underscored correct and alternative answers at 26 and 72. With independent scales and weights removed from input all six nonempty scores were in range. Unrequested criticism remains possible. Next implement the React interface and browser workflows, then verify both providers and rerun all regression checks. No blocker identified yet.

### Interface checkpoint

At b633f47 the server and scoring fixtures were committed locally. UI work in frontend/src/{Studio,StudioSetup,Performance}.tsx, studio.css, playwright.config.ts and tests/{workspace,studio}.spec.ts adds configuration, history, profile correction, role comparison, practice, simulation and report views. Nine Vitest tests passed, build and separate Playwright type check passed, lint exited successfully with diagnostics. Edge initially missed the Questions selector. Added an explicit accessible name. Next inspect Ollama and hosted browser outcomes, address any failed steps and verify the full regression suite.

### Browser checkpoint

Four synthetic live Groq Edge workflows passed with nine requests. Local Edge passed profile and early report checks but exposed a contradictory zero and missing continuation. Strengthened local validation and the browser assertions. Ten targeted server tests passed before this correction. Eleven frontend units including new Studio.test.tsx passed. Production build passed, lint completed with 39 warnings and 37 informational diagnostics. Full Python run during Edge testing found one Chroma query failure in test_verified_stream[study] with 128 other passes. Next run that test and full suite alone, inspect the stricter local run, finalize evidence and status. Additional changes in backend/{studio,rubric,tests/test_studio}.py and docs/{ARCHITECTURE,API_REFERENCE,SECURITY,V2_PERFORMANCE,V2_TEST_REPORT,STUDIO_ACCEPTANCE}.md.

### Verification checkpoint

Interface checkpoint 49fde96. The isolated document-study case passed, then the complete backend suite passed with 131 tests and 90% coverage. The prior Chroma error was not reproduced. No retrieval changes. Seven Edge regressions passed but the stricter local interview failed on conflicting praise. Updated backend/studio.py, rubric.py and tests/test_studio.py to require the local next prompt, redact job topics and handle an all-zero praise conflict explicitly. Evidence in V2_TEST_REPORT and V2_PERFORMANCE. Next inspect the final local run and close Stage 4 only if it verifies report, feedback and continuation.

### Stage 4 · USER_ACCEPTANCE_PENDING

IMPLEMENTED and AUTOMATED_TESTS_PASSED. LIVE_VERIFIED for the representative synthetic scope described in [V2_TEST_REPORT](V2_TEST_REPORT.md#stage-4-interview-studio). Both Groq models, local Ollama, adaptive Practice, Simulation disclosure, resume and job workflows, saved grades and owner isolation checked across live and controlled tests. No schema migration. Existing user data and provider defaults remain in place. No known blocking failure in the verified paths. Local speed, model mistakes, input filtering limits, the intermittent Chroma test failure and outstanding dependency advisories remain documented risks. Public deployment readiness is unestablished.

Checkpoints b633f47 and 49fde96 followed by final local reliability and documentation changes. Full modified file list via git diff --name-only 2273951 HEAD. Next action is owner [manual acceptance](STUDIO_ACCEPTANCE.md). Stop here. No Stage 5 or 6 work or push.

## Stage 4.1 · IN_PROGRESS · USER_ACCEPTANCE_PENDING

Owner reported failures in six scenarios and authorized corrections only. Audit and 30 synthetic cases at f513913. See [audit](STAGE_4_1_AUDIT.md) and [matrix](STAGE_4_1_DEFECT_MATRIX.md). Implemented typed observation checks, provider diagnostics, bounded retries and an explicit unscored continuation. Initial live probes exposed quote failures on both providers, hosted JSON validation failures and rate limiting. Testing server-issued excerpt IDs. Advanced identified seven distinct false assertions after retry. Next complete profiles, planning, reporting and UI recovery and run the full verification. No Stage 5.

## Stage 4.1 · USER_ACCEPTANCE_PENDING

Baseline 7b853f8, audit f513913, scoring efbadfd, profiles and reporting 3fcebbf, named checks and repair a89fdfb. Frontend adds grouped review, visible recovery, evidence and report states. 185 Python and 16 frontend cases passed. Use git diff --name-only 7b853f8 HEAD for scope. Next owner retest only. No push or later stage. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

Stage 4.2 rejected overall. Stage 4.3 FAILED ACCEPTANCE GATES. Base 829e5b3, fixtures ed5826c, implementation 54ca5d9. See STAGE_4_3_PROGRESS and STAGE_4_3_VERIFICATION for bounded evidence. No Stage 5.

Stage 4.3.1 FAILED ACCEPTANCE GATES. See STAGE_4_3_1_PROGRESS and STAGE_4_3_1_VERIFICATION. Keep Stage 4.4 on hold.

## Stage 4.3.2

Hybrid implementation complete for bounded testing. FAILED ACCEPTANCE GATES. Grounding prevents full or reduced readiness. [Pilot checkpoints](STAGE_4_3_2_PROGRESS.md) and [verification](STAGE_4_3_2_VERIFICATION.md). No Stage 5 or 6.

## Stage 4.3.3

READY FOR REDUCED-SCOPE STAGE 4.4 ACCEPTANCE. Formative local scope approved for implementation. Owner acceptance pending. [Checkpoints](STAGE_4_3_3_PROGRESS.md) and [verification](STAGE_4_3_3_VERIFICATION.md).

## Stage 4.5

Frozen local Interview Studio scope includes AI-estimated scores and feedback in both modes, with unavailable results excluded. Owner acceptance remains separate. [Stage 4.5 evidence](STAGE_4_5_VERIFICATION.md).

## Stage 5

Owner accepted Stage 4.5 Structured Practice and deferred manual Exploratory testing. Stage 5 authorized and implemented. Owner smoke test pending. See [checkpoints](STAGE_5_PROGRESS.md) and [verification](STAGE_5_VERIFICATION.md).

## Stage 5.1

[Targeted corrections](STAGE_5_1_PROGRESS.md) implemented with limitations. The Micrograd negative control failed live. Owner review pending. Stage 6 remains unauthorized.

## Stage 6

The owner accepted stages 0–5 for personal local use with limitations. Performance Analytics and the derived study plan are implemented. See [Stage 6 progress](STAGE_6_PROGRESS.md). Stop before Stage 7 and wait for separate authorization.

## Stage 6.5

[Visual refinement](STAGE_6_5_UI_REFINEMENT.md) is ready for owner review. Five workspaces retain their existing routes. Stage 7 has not started.

## Stage 7

Stage 6.5 accepted by the owner. The five workspaces and UI are frozen. See [candidate verification and publication restrictions](STAGE_7_RELEASE_READINESS.md).

## Stage 7.1

See [sanitized candidate status](STAGE_7_1_RELEASE_CLEARANCE.md). Application behavior is unchanged. Distribution and deployment remain blocked.

## Stage 7.3

Only source publication is under consideration. The owner approved an additional AGPL-3.0-only grant for authorized work. Runtime, dependencies and the five workspaces are unchanged. Publication approval is pending. See [current release decision](STAGE_7_3_PUBLIC_SOURCE_READINESS.md).
