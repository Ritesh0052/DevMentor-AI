# Stage 0 · Product audit

Base 7f4de72 on devmentor-v2, shared with main and backup/devmentor-v1 at inspection. No pending files. V1 verification records establish specific past passes. They cannot establish owner acceptance or reliable response times.

| Observed in v1 | Effect and decision |
|---|---|
| main.tsx exposes home, chat, library, studio, repository, code, performance, integrations and settings. Hosted models require manual entry. Readiness reports Ollama even during hosted use. | Too many entry points for one preparation flow. Fix provider visibility first. Defer navigation and coding consolidation. |
| api.stream loads the whole history then store.context retains up to ten turns / 6,000 serialized characters. Selected files call rag.grounded. Otherwise enabled MCP triggers discovery and agent.run can take four steps. | Avoid agent and discovery on ordinary Groq chat. Retain SQLite ordering, regeneration, complete-turn commits, SSE and abort controls. Large history load cost needs measurement. |
| llm defaults to local Qwen. Local Fast chat parses native partial JSON, SDK replay and Deep differ. V1 recorded a 120 s first-answer failure and a 180 s tool stall. | CPU inference is a plausible bottleneck. No trace proves a unique internal cause. Measure identical prompts with separate providers. |
| Existing hosted mode uses DM_KEY and an operator URL, one semaphore for local and remote work, generic status errors, no quota telemetry and no required consent. SDK stream could end without a finish reason. | Reuse AsyncOpenAI with a separate fixed Groq endpoint, explicit opt-in, stream completion checks and bounded calls. Leave Ollama embeddings independent. |
| Resume extraction, grading and next question use structured generation. Grading can cause another call. Public MCP file reads have revision-aware caching. Analytics use persisted interview aggregates. | Preserve parsers, Pydantic, rubric, state machine, owner checks, read-only allowlists and chart logic. Later evaluate combined generation and repository interview context. |
| Embedded Chroma uses explicit vectors and source validation. North Pier initially scored 6/10, then 10/10 on known data. | Preserve manifests and embeddings. Recheck unseen evidence and compare NumPy/SQLite only in Stage 3. |
| V1 data is plaintext. Tool transcripts, quoted sources, history and resumes may contain private text. Shared keys can consume shared quota. | Require acknowledgment before Groq generation and avoid automatic history/tool disclosure. Continue loopback only. See SECURITY.md. |

Unconfirmed issues include account-specific model access and limits, long-session latency, grading relevance, broad document generalization and the cause of each reported manual failure. Reproduce with synthetic data and owner feedback. Keep old tests as regression evidence, separate from live acceptance.
