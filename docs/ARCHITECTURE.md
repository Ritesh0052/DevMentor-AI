React → /api (FastAPI) → Python services → SQLite, persistent Chroma and OpenAI-compatible endpoints. Target a single worker with serialized inference.

## Boundaries

```mermaid
flowchart TB
 UI[React Router] -->|fetch /api| API[FastAPI middleware and owner dependency]
 API --> Chat[api.py]
 API --> Interview[interview.py]
 API --> Work[workbench.py]
 Chat --> Agent[agent.py]
 Chat --> RAG[rag.py]
 Agent --> Bridge[bridge.py]
 Bridge -->|stdio| Server[server.py]
 Server --> GitHub
 Bridge -->|optional HTTP| Loopback
 RAG --> Chroma
 RAG --> LLM[llm.py]
 Agent --> LLM
 Interview --> LLM
 Work --> Bridge
 Work --> LLM
 LLM --> Ollama
 LLM -->|explicit opt-in| Hosted
 API --> Store[store.py]
 Store --> SQLite
```

Run one worker. Development uses Vite's same-origin proxy. Production assets come from frontend/dist. Browser state is temporary. A request carries an opaque session cookie in authenticated mode. The identity dependency resolves the owner, never a request-supplied user ID.

## Storage and consistency

SQLite schema v1 uses WAL, foreign keys, indexes and a five-second lock timeout. Users own preferences, expiring token digests and typed items. Items hold chat metadata, extracted document pages and index manifests, editable resume fields or whole interview aggregates. Questions, answers, evaluations and reports live in one versioned interview JSON payload to make transitions atomic. Turns have ordered integer keys and unique request IDs per chat. A turn includes both messages, full tool exchanges and validated excerpts. Updates compare the previous timestamp before committing. Removing a chat cascades to turns.

Each document gets a random persistent Chroma collection. Upload hashes are unique per owner and kind. Re-index builds a replacement and swaps the SQLite pointer before retiring the old collection. Failure cleanup is best effort across two independent stores. Abrupt process termination can leave orphan collections. The backend never accepts a collection name from the browser.

## Inference

A semaphore serializes model calls. Chat retains the system prompt and a bounded suffix of complete turns. Ordinary local Fast Qwen3 chat streams a native JSON object. The incremental decoder releases only extensions of the answer string and requires a completed response before persistence. Tool histories retain the SDK message format. Streaming SDK deltas supply content or tool fragments on the other paths. Local Fast Qwen3 tool requests use one native schema decision at a time with separate history, request and completed steps. Only extraction prompts treat the entire input as untrusted. Tool data stays untrusted in both paths. Tools are off by default. A tool-enabled turn buffers a step, accumulates indexed arguments, validates against permitted schemas, enforces limits and appends results before the next step. Dynamic MCP discovery opens a bounded SDK session and gives each transport a distinct prefix. Executing a tool checks the name and schema again. GitHub access uses a fixed public API host. Repository explanations validate the cited line range, not semantic correctness.

## Document Intelligence

The single worker validates uploads, extracts text locally and stores pages and an owner-scoped digest in SQLite. PDF text follows sorted page order with soft hyphens removed. Heading text survives where readable, but native font hierarchy and complex reading order are unreliable. DOCX headings become section markers and simple table cells stay in row order. Markdown fences preserve short code. Text accepts UTF-8, BOM-marked UTF-16 and a CP1252 fallback. V2 splits by page and marked section with paragraph, sentence and whitespace preferences and best-effort overlap. Very long code blocks or words can split. V1 manifests remain readable at their original settings.

Pending → Processing → Ready or Failed. Startup reconciles interrupted jobs without re-embedding. Reindex can reuse a matching multi-passage collection after a first-vector probe. Use a new model tag and rebuild when replacing weights. Tag and dimension checks alone cannot detect every same-tag model change. The loopback client belongs to the application event loop. Batches contain up to 24 inputs. Each index has at most 1,000 chunks.

Selected files bypass agent and MCP. Verify ownership, model, dimension, configuration, counts, metadata and text against reconstructed passages. Merge cosine and BM25 ranks with reciprocal weights 1/(10 + rank), protect the leading prose match and balance multiple files. Deduplicate within file and section. No confidence cutoff. Work scales with selected passages. Ask and Compare use ranked evidence. Summary and Study sample spaced positions across files and disclose partial coverage.

Stage 3.1 supersedes the original row selector. The library offers a digest-checked refresh for older PDFs. Detected tables use geometry and rectangular cell validation. No cells are inferred. Heading recognition uses large text spans. Repeated first or last lines, contents lists and some short author covers are excluded from generation. Legacy PDFs need their original bytes again because v2 stored pages without geometry.

A lightweight intent classifier resolves default Ask. Explicit workflow buttons override it. Topical questions use hybrid rankings, per-file balance, matching headings and nearby continuations within 9,500 characters including estimated row metadata. Summary and study instead group passages per section, spread candidates across the document and interleave files. Order is restored before generation. The broad budget is 20,000 characters, reduced to 9,500 locally. Eligibility and input coverage differ from how much the answer explains. Long files use bounded section sampling in one pass. There is no recursive summarizer or automatic provider retry.

The provider receives the question, bounded topic hints for scoped follow-ups, and numbered untrusted evidence. The model produces prose. Validation buffers one logical line, checks allowed references and evidence anchors, numbers, units, quotation text and some negations. Valid paragraphs stream with local links. Verified matching comparison tables can be displayed directly with a source. Study asks for up to two reserve candidates within the same request, limits displayed results to 15, and reports shortfalls. Retained sources are immutable original chunk snapshots. These checks cannot establish semantic entailment. Older local API callers without workflow or mentor flags retain the legacy structured path.

## Interview lifecycle

Review exact resume spans → choose configuration → active question → hint, pause, skip or answer → validated scores → deterministic weighted total → next question or completed report. Resume returns a paused session to active. Early termination excludes the unanswered question. Technical dimensions are correctness, depth, relevance and clarity. HR uses example, contribution, impact and clarity. Design uses architecture, tradeoffs, scalability and clarity. Weights in order are 40%, 25%, 20%, 15%. Scores below 50 lower the next level, 80 or above raise it. Follow-ups count toward the question limit. Dashboard topics average question scores across completed sessions.

## Stage 4 Interview Studio

New interviews use version 2 JSON bodies in existing SQLite items. No DDL, user_version change, migration or history rewrite. Legacy sessions keep the original action and report contract. Shared performance reads only completed rounds with numeric grades. A trend requires two scored interviews. The React Studio dashboard, setup and review reuse the app shell, permissions, appearance and data hooks.

- profiles.py extracts known headings and limited job phrases locally, retaining empty lists for missing fields. The candidate edits a preview before saving. A selected profile must match its owner and last saved revision. A later edit or deletion excludes the old profile from subsequent generation. Exact skill mentions are evidence of text only.
- rubric.py rotates selected subjects and question goals, alternating technical and behavioral slots in mixed plans. Each private slot holds topic, objective, expected concepts, rubric and level. Adaptive starts at Intermediate. At 80 or higher move up one level, below 50 move down one, bounded by Beginner and Advanced. Fixed levels stay fixed. A partial score from 50 to below 80 with a missing concept can use a proposed probe in a previously covered slot of the same rubric. Never follow a probe with another probe. A skip, probe or scored answer uses one slot. Only one prompt is active. Normalized string similarity above 90% is rejected. Semantic repetition can escape this check.
- studio.py creates an owner-scoped session with a unique request digest before generation. Active sessions can pause and resume. Each action checks the item revision. Save the candidate answer first, then attempt one structured grade and next prompt together. The single-process guard rejects overlapping requests and SQLite compare-and-swap checks stale writes. A retry resumes the saved step. When a validated grade survives rejection of the next prompt, only a new question is needed. A malformed combined response leaves the whole evaluation pending. End early after resolving pending grades. Reports derive locally from saved rounds, including the final grade committed with the report. No inference on report reads, hints, pause, resume or end.
- Simulation uses an API allowlist for question history until completion. Never return the plan or current private concepts. Completed sessions expose criterion observations and the reference answer. Reported scores use independent integer ratings from 0 to 100. Technical weights are correctness 40%, completeness 20%, reasoning 20%, communication 10% and depth 10%. Behavioral weights are relevance 25%, specificity 25%, structure 20%, communication 15% and reflection 15%. Round to two decimals per answer, then average scored answers equally to one decimal. Topic and criterion means use only applicable graded entries. No grades yields a null score. Strengths start at 75. Hints carry no penalty. Skips and unanswered slots are separate. Version 1 grades retain their original semantics.

Local Ollama uses a non-null next-question grammar when slots remain. If all five ratings are zero and a local model also supplies positive claims, remove the conflicting claims before scoring, preserve all five ratings and show an uncertainty notice. The normal evidence, consistency and gap checks still apply. Any remaining conflict stays retryable.

## Stage 4.1 · USER_ACCEPTANCE_PENDING

Studio now isolates controls, checks excerpt identifiers and named technical claims, validates weighted grades and permits one automatic regeneration. Failed saved answers can continue explicitly without scoring. Additive item fields require no DDL. See the linked reference for superseding behavior. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

Persist the original answer first. Partition control clauses and grade-shaped JSON locally. Ambiguous content can remain pending. Pass redacted excerpts and named static checks to a single bounded review with one possible regeneration. Reconcile quotes, question anchors, concepts, omissions and ratings before server weighting. Static rules do not execute code or prove entailment. Versions separate new knowledge from legacy summaries without rewriting stored items. Preserve single-worker revision checks.

## Stage 4.3.1 technical assessment

The technical request uses the stored question, difficulty, topic and concept cues separately from locally isolated candidate statements. Core returns status, credit IDs, corrections tied to evidence, absent requirements, five ratings and optional reference text. WithNext also accepts the next question and probe. The provider receives explicit empty values for optional content under strict decoding. Bad supplemental content returned to the application can be discarded. A provider rejecting an entire object before transmission may still force regeneration. The prior Review contract remains for HR and compatibility. No new provider, changed token budgets or per-claim requests.

- Fatal failures include absent or invalid scores, uncertain grades, control evidence, conflicting credit, unknown spans, missing mandatory checks and fundamental score conflicts. One fresh assessment can be attempted. Quota and configuration errors stop immediately. Then the saved answer can be retried explicitly or kept unscored.
- Component repair normalizes an unambiguous complete excerpt, merges exact duplicates and reconciles a renamed check with a unique local flag. A disputed omission freezes credit and deductions. Reconsider requests only missing requirements and all ratings again. The merged assessment is fully revalidated before applying the same 40/20/20/10/10 weights. One shared repair limit applies.
- Invalid or unavailable references are omitted and marked unavailable. Project references are still server-generated hypothetical approaches. An invalid continuation can require a question retry after saving the grade. Revision control and historical version eligibility are unchanged. Contract identity is in operation metadata.

Server-derived source text replaces free-form positive descriptions. This removes the need for exact overlap between generated praise and a second generated concept. Whole-response topic anchors, excerpt checks and static counterchecks can still miss a wrong causal inference or reject a valid alternative. Independent criterion explanations were traded for shared evidence. The server cannot verify every model judgment. See STAGE_4_3_1_VERIFICATION.

### Recovery refinement

When all essential deductions validate but a credited span conflicts with a deduction, withhold that credit and require fresh ratings. Treat an apparent downstream result following a fundamental error as disputed. The same bounded Reconsider path handles critical score conflicts. No score survives without revalidation. Unchecked claims still require fresh assessment or abstention. The lexical dependency test is conservative, not a proof of causality. Omit obvious reference headings. Paired clean and mixed request tests cover the JSON-mode repair path.

## Stage 4.3.2

The existing Studio transaction path branches on setup.assessment. Exploratory technical prompts retain the compact 4.3.1 review, with targeted omission reassessment and optional reference. HR keeps behavioral criteria. Structured Technical uses a private shuffled JSON snapshot of [eligible questions](QUESTION_BANK.md) in the same interview body. A least-used eligible subject wins, then nearest available difficulty. Adaptive targets move one level up from 80 and down below 50, staying put on skips, unscored or control rounds. No silent switch to generation. All selection is without replacement.

Before inference the original answer is saved. Structured generation requests bounded evidence states and constructs [scores](ASSESSMENT_RUBRICS.md) locally. Retry uses the pinned question. Neither assessment path executes submissions. Practice releases finished turns, Simulation strips evidence on the server until completion. Existing reports keep their saved values. No table migration. Keep future analyses partitioned by assessment, source, evaluator, question and rubric versions and show coverage. Treat historical and provisional scores separately. This pilot does not establish mastery.

## Stage 4.3.3

The owner approved formative practice after Stage 4.3.2 missed its numerical gates. The hybrid evaluators and pinned rubrics remain internal. studio.practice_feedback builds an allowlisted turn before persistence. Verified source excerpts can be compared with bank clauses. Only locally checked critical observations can be flagged as potential misconceptions. Other classifications become neutral prompts. Disputed findings are withheld. Exploratory guidance filters generated examples and uses separate hypothetical project references. Unavailable evaluations retain the existing explicit recovery flow.

Practice reports count attempts, completions including skips, feedback availability and topics. Existing records remain unchanged. History no longer averages AI estimates. Legacy actions also withhold scores. Adaptive interviews retain the current level where available, balance subjects, use checked issues to break ties and permit nonrepeating follow-ups. No score controls progression. See [scope and evidence](STAGE_4_3_3_VERIFICATION.md).

## Stage 4.5

The owner restored AI-estimated scores in Structured Practice and AI Exploratory Practice. The original 7b853f8 Studio path calculated criterion totals and session means on the server, adapted difficulty and selected probes. The 4.3.3 release filter hid those outcomes. Stage 4.5 reuses the existing evaluation contracts and restores the scored path after validation. No new provider, table, question bank or evaluator.

The answer is saved first. Controls and nonresponses remain unscored. A failed response may be repaired once. The owner can explicitly retry a pending answer or continue without a score. Structured practice uses the pinned reference. Personal project feedback uses submitted evidence, confirmed profile excerpts and a separate hypothetical reference. Active Simulation turns still exclude grading details on the server. The existing report reducer receives only current estimates, keeping original turn positions for study advice. Stored reports are never recomputed. [Verification](STAGE_4_5_VERIFICATION.md).

## Stage 5

Workbench imports one default-branch sample through the packaged GitHub MCP. backend/projects.py selects and summarizes files locally. The process holds up to 32 owner-keyed previews. Studio resolves a preview ID once, copies the sample into the interview body and supplies selected evidence to Exploratory turns. Reopening uses the saved snapshot. No schema migration or new evaluator.

## Stage 6

[Analytics architecture and metric rules](STAGE_6_ANALYTICS.md) describe backend/analytics.py and the Performance workspace. One SQLite read derives aggregates and activities. A score_policy marker on new Studio sessions records numerical intent even when no score is available. No migration, historical writes or evaluator changes.

## Stage 7 distribution boundary

A single Uvicorn worker initializes SQLite and recovers unfinished indexing jobs on startup. The embedded Rust Chroma client opens the vectors subdirectory lazily. Build frontend/dist before importing backend.main for the static UI mount. Serve the SPA and API together over loopback. The source ZIP contains no build output, model weights, account records or database. See the [current diagram](../README.md#how-it-works).
