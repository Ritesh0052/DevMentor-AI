# Stage 4.3.1 audit at a35e548

Reviewed the Stage 4.3 audit, progress, defect matrix, verification and acceptance plan. Baseline 278 backend at 91%, 16 frontend. The stored probe table has four initial and five eventual successes in 14 substantive cases. No inference replay needed to reproduce category boundaries.

Step | Input to output | Essential | Duplication, rejection and cost
---|---|---|---
studio.act | owner, revision, answer to validated action | yes | deterministic stale guard, no inference
store.save | current to persisted answer | yes | revision write before inference
CONTACT and partition | raw to redacted normalized clauses | yes | deterministic, can strip code
isolate and ambiguous | clauses to retained, zero or pending | yes | overlapping heuristics, false positives possible
studio.generate | slot and question to concepts and checks | yes | concepts are cues, can overspecify
evaluation.request | data to prompt and excerpts | yes | next guidance and schema repeated in context
llm.generate | schema to provider object | yes | model latency, strict 400 and truncation possible
combine | dynamic checks plus observations to Review | no | duplicate errors can exceed 16
resolve and supported | E identifiers to literal source | yes | token rescan repeats for five ratings
validate | term overlap to attribution decision | yes | repeated concept and question gates reject short or mathematical answers
risks | question and candidate to required claims | yes | heuristic flags, generated nested schema
evaluate | five ratings to consistency checks | yes | reference rejection coupled to core
request retry | exception to full regeneration | conditional | up to double latency even for minor defects
rubric.evaluate | validated ratings to weighted mean | yes | deterministic
advance | turn to saved revision | yes | single-worker concurrency
summarize | eligible rounds to report | yes | deterministic version projection

All but model generation and regeneration are local. Earlier FIFO and capacity failures involved missing lexical anchors, already partially addressed in 54ca5d9. Red-black failed positive concept alignment on Advanced. Fast unchecked_claim conflates missing named deductions with an excessive correctness rating. Unknown or irrelevant excerpts and unsupported positive labels have independent rejection paths. Fast HTTP 400 json_validate_failed means the provider rejected its output. The exact malformed payload is unavailable. There is no proof of token exhaustion, schema size as sole cause, or a specific unsupported provider keyword.

Proposed change: one compact technical contract with source IDs as the positive claims, evidence-bound corrections, genuinely absent requirements and five ratings. Keep question and slot separate from answer data. Compute weights and display fields locally. Omit unsafe supplementary content. Preserve revision recovery, server checks, security isolation and report compatibility. Keep the prior contract for behavioral interviews and compatibility tests. Measure live technical content separately from structural validity.
