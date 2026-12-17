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
