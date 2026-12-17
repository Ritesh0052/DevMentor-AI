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

The workspace uses up to max(K, selected file count) passages. At most 48 statements and 5,200 statement characters plus identifiers and headings enter the prompt. Question limit 1,800 characters in this prompt. Short follow-ups can include 500 characters of the previous question for the identical file set. One model call selects row numbers. Local Fast Qwen Ask uses shorter numbered input. Validate each selection before rendering extracted text with links. Comparisons are tentative. Study uses question templates and fill-in exercises. Omit invalid commands and count failures. User-requested continuation excludes the prior excerpts. The older offline API without workflow or mentor flags retains its structured fallback.

## Interview lifecycle

Review exact resume spans → choose configuration → active question → hint, pause, skip or answer → validated scores → deterministic weighted total → next question or completed report. Resume returns a paused session to active. Early termination excludes the unanswered question. Technical dimensions are correctness, depth, relevance and clarity. HR uses example, contribution, impact and clarity. Design uses architecture, tradeoffs, scalability and clarity. Weights in order are 40%, 25%, 20%, 15%. Scores below 50 lower the next level, 80 or above raise it. Follow-ups count toward the question limit. Dashboard topics average question scores across completed sessions.
