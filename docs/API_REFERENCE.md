# HTTP API
FastAPI exposes interactive schemas at /docs and /openapi.json.

Use the same origin as the web client. JSON unless indicated. Open [interactive schemas](http://127.0.0.1:8000/docs) on the locally running API for field types and request examples. In authenticated mode use the cookie returned by login. Validation errors return 422, missing or foreign items 404, stale updates 409, request size violations 413 and provider failures generally 502/503. Handled failures use an object with a detail string.

| Method and path under /api | Input → response |
|---|---|
| GET /health, /ready | Status, or Ollama model inventory and availability flags |
| POST /auth/register, /auth/login | username and password → user and HttpOnly cookie |
| POST /auth/logout | Revoke cookie → ok |
| GET, PUT /settings | Read or replace Preferences including model, embed, provider, deep, style, k, theme and permissions |
| GET /items/{kind} | Newest first items for chat, doc, resume or interview |
| DELETE /items/{kind}/{uid} | Remove owned item → deleted ID |
| POST /chat, PATCH /chat/{uid} | name → item |
| GET /chat/{uid} | Ordered turns including question, answer, model, trace, ids and sources |
| POST /chat/{uid}/stream | question, request UUID, model, provider, deep, optional ids, workflow, resume, mentor and regenerate → SSE |
| GET /documents/progress | Current owner's active indexing jobs with id, name, done and total chunk counts |
| POST /repository/analysis | Public url, commit, paths (1–3), question → commit and validated findings with source excerpts |
| POST /documents, /resumes | multipart file → indexed document or reviewable profile |
| GET /documents/{uid}/preview | Owner only → extracted pages array under pages |
| POST /documents/{uid}/index | Replace index from saved pages → metadata |
| POST /search | ids and question → ranked chunks with validated owner |
| GET /integrations | Per-server status, tool schemas and search availability |
| GET /tools | Enabled built-ins and discovered MCP schemas keyed by name |
| PUT /resumes/{uid} | Profile of string lists → saved profile |
| POST /interviews | role, kind, level, count, optional resume ID, topics, description and immediate → session |
| POST /interviews/{uid} | revision equal to last updated value, action and optional answer → session. Actions include answer, skip, hint, pause, resume, end |
| GET /interviews/{uid}/report | Completed overall, topics, strengths, weaknesses and recommendations |
| GET /performance | Cross-session metrics, misses and trend |
| POST /repository | url → summary, or url, path and commit → text. Include question for one line-referenced finding |
| POST /code | language, task and code → answer |

SSE uses UTF-8 records separated by a blank line. Example record follows.

```
data: {"type":"token","value":"Hello"}

```

The type is status, tool, token, sources, incomplete, done or error. Append tokens. Sources hold excerpts. Only done confirms persistence. Abort fetch to cancel. On interruption reload the conversation before retrying. A committed request ID cannot be appended twice.

Technical Mentor sets `mentor: true` on the existing stream request. With no document IDs the server skips MCP and the legacy agent loop. Simple numeric expressions can use the bounded local calculator. Document IDs retain the existing grounded path. Omitting the flag preserves legacy clients. Groq ordinary chat always takes the direct path and requires consent.

A length-limited Groq answer with visible text emits `incomplete` before `done`. Saved records include the model and, when reported, finish_reason, completion_tokens and reasoning_tokens. Continuation is an explicit new turn. Regeneration replaces only the latest matching turn.

### Stage 3 document streams

Pass one to ten ready owned IDs and workflow `ask`, `summary`, `compare` (two distinct IDs minimum) or `study`. Include question, unique request, selected provider and model. Groq requires saved consent. Set resume true only for the last length-limited document turn with matching IDs. The server restores its workflow. An SSE error after opening a 200 response is a failed generation. Read through done before assuming a saved answer.

Document list entries expose body fields such as state, size in bytes, page_count for PDFs, chunks, model, dimension, config and processing timings when available. Older records may omit fields. Preview returns extracted text. Upload one multipart file per request. Reindex uses stored pages. Delete via DELETE /api/items/doc/{uid}.

Source links are one-based within a turn. Each source contains doc, filename, chunk (zero-based string), source_id, page (0 when unavailable), section and text. The stable ID hashes document ID, position and passage. Edited or re-chunked passages can change IDs. Saved turns include workflow, citation_failures and retrieval_ms, plus prompt_ms and provider token counts when available. Inspect the source text to assess relevance.

### Stage 3.1 correction

POST /api/documents/{uid}/refresh accepts one multipart file named file. Only the owner can refresh an existing PDF, using bytes matching the stored SHA-256. A successful refresh sets body.pdf_layout to 1. Ordinary /index rebuilds stored text and cannot recover missing page geometry. Existing history keeps immutable excerpts. Older PDFs require refresh before the new generation path.

Ask can infer summary, study and compare. A specific comparison may use one ready file. Include both concepts in the question. Explicit modes override inference. The saved turn reports resolved workflow, citation_failures, coverage.used, coverage.available, coverage.pages and retrieval_ms / prompt_ms. The source list contains one snapshot per cited passage. Questions longer than 1,800 characters require narrowing. Read streamed errors even on HTTP 200.

## Interview Studio v2

All endpoints use the existing owner dependency. Prefix paths below with /api. Existing /interviews actions serve legacy records only.

| Method and path | Contract |
|---|---|
| GET /studio/options | Ordered technical subject names |
| POST /studio/profile | Multipart file preview via local extraction. No persistence. |
| POST /studio/profiles | Confirm a Profile with string arrays. Optional uid query updates an owned profile. |
| POST /studio/job | JSON text up to 14,000 characters returns role and editable required, preferred, responsibilities, experience and topics lists. |
| POST /studio | Setup in backend/rubric.py. Supply unique request, role, kind, level, count (5/10/15/20), topics, mode, provider and model. For profile use pass resume ID and profile_revision from updated. Pass confirmed job fields for Job description. |
| POST /studio/{id} | Send revision from updated and action answer, skip, hint, pause, resume, retry or end. Answer accepts up to 8,000 characters in answer. |
| GET /items/interview and /items/resume | Reload session projections and saved profiles. Simulation omits grade data during active and paused sessions. |
| GET /interviews/{id}/report | Completed report only. Null overall for zero graded answers. |
| DELETE /items/interview/{id} or /items/resume/{id} | Remove that owned item. Deleting profiles detaches references. |

Settings must match the selected provider. Groq requires consent. A model choice is session-scoped. A 409 means refresh or check the provider and revision. Validation rejects bad input with 400 or 422. After a saved step, a 200 item can include body.error with a recoverable provider or validation failure. Check working and current.answer before retrying. A saved answer means retry evaluation, no current question on an active session means retry generation. Never resubmit a saved answer. Metrics list inference attempts, elapsed milliseconds and available counts. Some failures occur before a network call.

## Stage 4.1 · USER_ACCEPTANCE_PENDING

POST /api/studio/{uid} accepts continue_unscored with the current revision for saved pending answers. It retains answer text with null score and evaluation_failed. Optional fields include phase, failure, topic_id, observations, partial, profile_evidence and report fields failed, improved, insufficient and study_plan. Profile warnings are preview-only. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

Studio v2 adds evaluation_version on new bodies, scored rounds and new reports, rubric_version on scored rounds, excluded on reports and evaluation_id and outcome on operation metrics. Job fields include eligibility. Simulation redaction still applies. New reports and performance ignore earlier v2 ratings. Historical reports remain readable unchanged. A saved unverified answer supports revision-checked retry or continue_unscored. No new endpoints.

## Stage 4.3.2

GET /api/studio/coverage returns subject names mapped to counts by difficulty. Missing levels have zero coverage. POST /api/studio adds assessment (exploratory by default, or structured), independent of Practice or Simulation mode. Structured requires Technical, supported topics, no resume or job and count 1, 3, 5, 10, 15 or 20 within coverage. Exploratory retains counts 5, 10, 15 or 20. Invalid schemas return 422, insufficient inventory 400. Clients cannot supply rubric keys or weights.

Released graded turns include assessment, assessment_version, grading_status, score_source and supplement_available. Structured questions have question_id, question_version and rubric_version. Observations link concepts to verdicts and evidence. Rubric and provisional ratings are distinct. A qualitative turn has null score. An unavailable assessment can be retried with the saved revision or continued unscored. Reports add assessment, qualitative and total. Snapshots stay private and unfinished Simulation turns exclude grades. Older responses can omit the new fields.

## Stage 4.3.3

Identifiers structured and exploratory remain compatible. Released new reviews use assessment_version 4.3.3, score and score_source null, no criteria and grading_status feedback, reference_only, uncertain, manipulation or nonresponsive. Unavailable and skipped turns remain separate. Observations contain candidate quote, review detail and compare or potential verdict. The reference_source distinguishes bank, generated and hypothetical guidance. Unfinished Simulation still excludes these fields.

New reports have formative true and overall null. answered counts attempts, completed includes skipped, practiced lists attempted topics and qualitative counts excerpt reviews only. reference_only, uncertain, nonresponsive, failed, historical, skipped and unanswered preserve distinctions. GET /api/performance keeps counts and empty score collections for compatibility. Existing completed reports are not rewritten.

## Stage 4.5

Studio v2 released answers use assessment_version 4.5, grading_status estimated and score_source bank-v1 or exploratory for successful estimates. The evaluation contract and question/rubric versions remain separately recorded. Reports expose score_source ai-estimate, scored, attempted, completed (including skips), practiced, skipped, failed, unanswered, nonresponsive, reference_only, uncertain and excluded. The original summary fields answered (scored count), overall, topics, criteria, study_plan and recommendations remain available. A null overall indicates no current estimates. Existing /api/performance stays count-based. Stored historical reports and the legacy v1 action path keep their prior behavior.

## Stage 5

POST /api/repository/import accepts `{"url":"https://github.com/owner/repository"}` and returns an owner-bound preview with id, repo, branch, commit, description, files, truncated and skipped. Supply its id as repository in POST /api/studio for a technical Exploratory session. Reanalyze after preview eviction or server restart if the interview has not started. GET /api/interviews/{id}/report includes repository name and commit for completed project sessions.

## Stage 6

GET /api/analytics returns filter options, current estimates and denominators, exclusive outcome counts, topic, criterion and interview type summaries, plan and history. Optional filters include start, end, kind, assessment, mode, difficulty, provider, model, cohort and repository. See [definitions and compatibility](STAGE_6_ANALYTICS.md). The legacy /api/performance endpoint remains unchanged.

## Stage 7 verification

No API contract changes. A fresh GET /api/health returns a status of ok. GET /api/ready probes model availability and reports configuration flags without returning provider keys. Readiness does not imply consent. With DM_AUTH enabled, sign in before requesting settings or owner resources. Use the same loopback origin and never forward session cookies.
