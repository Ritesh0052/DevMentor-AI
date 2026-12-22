# Version 2.0

Stage 0 audited. Stage 1 provider slice IMPLEMENTED and LIVE_VERIFIED for synthetic Groq chat on both models, a Fast JSON probe and local embedding. USER_ACCEPTED at 2dffc08. See V2_TEST_REPORT and V2_PERFORMANCE for evidence. Separate chat budgets and saved length-limited replies verified live in Edge. Continuation and regeneration covered with simulated provider responses.

| Target area | Current scope |
|---|---|
| Technical Mentor | Stage 2 USER_ACCEPTED with documented accuracy limitations. Default chat, coding and source input, history, model selection and manual recovery. |
| Document Intelligence | Stage 3 USER_ACCEPTED and Stage 3.1 USER_ACCEPTED for personal local use. [Owner results](V2_TEST_REPORT.md#owner-acceptance) and [backlog](V2_ROADMAP.md#document-intelligence-improvement-backlog). Generative Ask, section summary, cited study pairs, concept and multi-file comparisons, unique evidence panels. Verified on original and synthetic files. Older PDFs require a matching original to refresh. No OCR. |
| Interview Studio | Stage 4 USER_ACCEPTANCE_PENDING. Editable local profiles and job requirements, five interview types, adaptive or fixed plans, Practice, Simulation, saved answers, retry and scored reports. [Verification](V2_TEST_REPORT.md#stage-4-interview-studio) and [manual checklist](STUDIO_ACCEPTANCE.md). Legacy interviews retained. AI grading is fallible. |
| GitHub Project Interviewer | V1 read-only repository tools preserved. Stage 5 pending. |
| Performance Analytics | Legacy history retained. New skips excluded and charts require two scored sessions. Stage 6 pending. |

# Version 1 traceability
IDs reference module letters and sections in PROJECT_SPECIFICATION.md. Paths under backend and frontend/src. IMPLEMENTED means code exists, including when verification remains incomplete. VERIFIED applies only to the named checks. IN_PROGRESS rows list the remaining gaps.

| Requirement | Implementation | Implementation status | Verification and tests | Known limitations |
|---|---|---|---|---|
| A chat creation, rename, delete, search, restore, stop, regenerate, Markdown, code copy and export | api.py, Chat.tsx, common.tsx | IMPLEMENTED | VERIFIED API CRUD and mock regeneration test_api, test_regressions. Live chat and reload workspace.spec.ts. Component safety common.test.tsx | Search titles only. Clipboard and export not exercised in browser |
| B fast/deep, error and structured responses | llm.py | IMPLEMENTED | VERIFIED local scripts.live, SDK fixture errors test_llm and test_regressions | Deep only local Qwen3. Native Fast answer stream and SDK replay differ. Hosted NOT_RUN |
| C independent durable ordered memory and bounded tool context | store.py | IMPLEMENTED | VERIFIED test_store, test_api | Complete turns only. Interrupted answers discarded |
| D PDF/TXT/DOCX/MD, sections, hash, overlap, model and dimension checks, vector replacement, search and deletion | rag.py, Chat.tsx | IMPLEMENTED | VERIFIED formats, duplicate refusal, reindex, deletion and ownership test_rag and test_regressions, live scripts.evaluate | Per-owner chunk progress and semantic search in the UI. No OCR. Chunk overlap is approximate. No automated orphan sweep |
| E citations, abstention, calculations, relevance and untrusted text | rag.py | IMPLEMENTED | Original 9/9, new set 6/10 then 10/10, invalid index, dimension, metadata and conflict fixtures, see RAG_EVALUATION | Extractive answers. No guarantee of general relevance. Prompt injection and headings beyond recognized syntax require more testing |
| F resume fields, empty sections, GitHub links, review and privacy | interview.py, Studio.tsx | IMPLEMENTED | VERIFIED synthetic profile scripts.studio and mocked hallucination filtering test_interview | Span presence does not establish experience. Review correction persisted after reload in live Edge |
| G interview types, topics, adaptive difficulty, follow-up, hint, pause, skip, resume, early exit | interview.py, Studio.tsx | IMPLEMENTED | VERIFIED sample technical and resume workflows, test_interview, scripts.studio, workspace.spec.ts | Nine types share a generator. Follow-up quality depends on model. Exact duplicate check only |
| H weighted rubrics, reports, feedback timing, recommendations | interview.py | IMPLEMENTED | VERIFIED score boundaries, hidden feedback, report persistence test_interview and scripts.studio | Scores are practice feedback. Alternatives need calibration |
| I performance trends, misses, strengths, topic scores, recent activity | Performance.tsx, interview.py | IMPLEMENTED | VERIFIED aggregate tests and live chart navigation | Misses grouped by generated topic name |
| J agent loop, parallel fragments, schema, timeout, repeated calls and tools | agent.py | IMPLEMENTED | VERIFIED mocked call chains test_agent and calculator negative tests | One read-only connection retry. Live calculator and dependent chain passed after correction. Weather live, Brave mocked only. Documentation search uses Brave. Tool-enabled final responses buffered |
| K dynamic MCP, permissions, transport, status | bridge.py, server.py, main.tsx | IMPLEMENTED | VERIFIED real stdio test_bridge and scripts.github_live | Live loopback HTTP discovery, restriction and execution via scripts.transports_live. Only packaged stdio and configured loopback text_metrics. Per-server status, global toggles and tool list, no arbitrary server editor |
| L GitHub tree, metadata, source viewer, grounded Q&A | github.py, workbench.py, Workbench.tsx | IMPLEMENTED | VERIFIED public tree and README retrieval via scripts.github_live. Mocked 429, path and range tests | Public tree, one file or 1–3 selected files. Live line 1 README interpretation and two-file HTML/CSS review. Last six selection questions shown per selection, no durable repository thread or whole-project scan |
| M code generation, explanation, review, tests, conversion, debugging, optimization, hints | Workbench.tsx, workbench.py | IMPLEMENTED | Mocked route test_regressions | Prompts only, no execution. Live Fast complexity answer passed after structured generation fix. Other prompts NOT_RUN |
| N local and authenticated profiles, preferences, data removal | auth.py, store.py, main.tsx | IMPLEMENTED | VERIFIED registration, login, session revocation and cross-user checks test_auth and test_rag | Loopback only. Open local registration. No bulk purge or account deletion |
| 8 responsive UI, navigation, status, themes, empty states | main.tsx, style.css | IMPLEMENTED | VERIFIED five combined Edge workflows including navigation, theme persistence, stop, citations, interviews, profile edits and MCP | No complete accessibility audit. Lint and bundle-size warnings remain |
| 9–10 REST, SSE, database integrity, migration | main.py, api.py, store.py | IMPLEMENTED | VERIFIED test_api, test_store, test_regressions | Some responses use generic dicts. JSON aggregates replace separate child tables |
| 11–12 error and security boundaries | main.py, auth.py, llm.py, github.py | IN_PROGRESS | test_auth, test_agent, test_regressions, audits in SECURITY | Advisory findings unresolved. No full security review or hostile parser isolation |
| 13–17 lint, integration, regression, performance | backend/tests, frontend/tests, scripts | IN_PROGRESS | See TEST_REPORT | No long-run memory or load benchmark. Browser runtime varies |
| 18–25 recovery, distribution, CI, documentation | AGENTS.md, docs, scripts, Dockerfile, .github | IN_PROGRESS | Git log and TEST_REPORT. Final Windows archive 2ec2877 passed 64 Python tests, Vitest, build and all five live browser scenarios. Earlier archive verified server restart and post-restart vector search | Docker BLOCKED, CI NOT_RUN. No remote published |
| 26–28 release gate | README, TEST_REPORT | IN_PROGRESS | See RELEASE_REPORT | Local testing only |

## Stage 4.1 · USER_ACCEPTANCE_PENDING

Studio v2 adds claim validation, local profile links, canonical labels, progress-aware reports and continue_unscored. Older records remain readable. Model errors and quota failures remain possible. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

Studio adds control partition, named algorithm checks, versioned report eligibility and editable JD eligibility. Failed live gates prevent acceptance. See STAGE_4_3_DEFECT_MATRIX.

Stage 4.3.1 uses compact technical scoring and bounded partial reassessment. Verification remains incomplete for heap, recoloring and project evidence. See STAGE_4_3_1_VERIFICATION.

## Stage 4.3.2

Local pilot available for technical bank assessment and dynamic exploratory practice in both timing modes. Setup shows eligible inventory. Reports distinguish rubric, provisional, qualitative and unavailable grades. No validated mastery or deployment claim. [Failed gates](STAGE_4_3_2_VERIFICATION.md).

## Stage 4.3.3

Local Structured Practice and AI Exploratory Practice support formative feedback and timing controls. No new numerical grades. Historical reports retained individually. Practice history shows counts and sessions. [Revised gates](STAGE_4_3_3_VERIFICATION.md).

## Stage 4.5

Structured and exploratory Studio scoring, feedback, adaptive difficulty, personalized follow-ups and estimated session reports restored for local practice. Historical and unassessed answers excluded. [Verification](STAGE_4_5_VERIFICATION.md).

## Stage 5

GitHub Project Interviewer supports public default-branch samples, revision-linked summaries and Exploratory interviews with saved reports. Owner smoke pending. Private access, branch selection, execution and write operations excluded.

## Stage 5.1

Repository interviews show contiguous filtered evidence and technology roles, with source-specific questions and study plans. AI estimates can credit incorrect claims. See [live limitations](STAGE_5_1_VERIFICATION.md).

## Stage 6

Performance Analytics includes current answer-weighted estimates, dated session bars, rubric and type comparisons, evaluation coverage, repository-aware topic evidence, deterministic study activities and searchable history. Historical grades stay separate. No task completion tracking.

## Stage 6.5

[Obsidian and Violet](STAGE_6_5_UI_REFINEMENT.md) covers all five workspaces, settings and authentication with a shared Neural Code mark, local fonts and responsive navigation.

## Stage 7

Stage 6.5 accepted by the owner. The five workspaces and UI are frozen. See [candidate verification and publication restrictions](STAGE_7_RELEASE_READINESS.md).

## Stage 7.1

See [sanitized candidate status](STAGE_7_1_RELEASE_CLEARANCE.md). Application behavior is unchanged. Distribution and deployment remain blocked.

## Stage 7.3

Only source publication is under consideration. The owner approved an additional AGPL-3.0-only grant for authorized work. Runtime, dependencies and the five workspaces are unchanged. Publication approval is pending. See [current release decision](STAGE_7_3_PUBLIC_SOURCE_READINESS.md).
