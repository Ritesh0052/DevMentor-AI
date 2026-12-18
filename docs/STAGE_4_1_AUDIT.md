# Stage 4.1 investigation and implementation plan

Clean devmentor-v2 at 7b853f8 as expected. Server b633f47, UI 49fde96. main and backup/devmentor-v1 both 7f4de72. No pending edits. Stage 4 remains USER_ACCEPTANCE_PENDING after six owner scenarios. No later stage, branch change or publication.

Baseline on Windows with .venv Python 3.12.7. python -m pytest backend --cov=backend -q --tb=short passed 131 tests in 69.49 s with 90% coverage. Ruff check and format --check backend scripts passed for 52 files. pip check clean. In frontend, npm.cmd test passed 11, npm.cmd run build passed with type check, npm.cmd run lint exited zero with 39 warnings and 37 informational findings. Local Ollama lists qwen3:4b and nomic-embed-text when run outside the network sandbox. A backend Groq key is configured.

Reviewed the v2 checkpoints, recovery docs, owner checks, SQLite item revision and digest, v1 dispatch, Studio forms, tests and inference. The original provider payload, finish reason and validation category are unavailable. The owner messages establish symptoms. Code inspection confirms failure paths, not the precise upstream event. The old six-case hosted benchmark tested one two-sum question. Its ranges do not address the new failures.

Studio sends a combined grade and next question. Groq previously requested JSON object mode with 2048 Fast or 4096 Advanced completion tokens including reasoning. SDK retries off. Local grammar uses 950 tokens and disables thinking on qwen3. Supplying metrics limits generate to one attempt. A malformed or ungrounded grade leaves an answer in current. Only retry can consume it. A valid grade followed by a rejected question has a distinct recovery path worth preserving. Existing v2 JSON item bodies allow additive fields without schema changes.

## Work sequence

1. Record [defects](STAGE_4_1_DEFECT_MATRIX.md) and versioned synthetic cases before production changes.
2. Constrain provider output, validate claims, evidence and references, isolate commands, bound retries and expose a durable unscored continuation. Preserve scoring weights and consent.
3. Improve local parsing and reviewed fields, canonical planning, evidence history and recommendations. Preserve raw confirmed context separately.
4. Update the existing UI and test failures, persistence and simulation disclosure. Verify with synthetic hosted and local probes, Edge and full suites. Record remaining uncertainty and owner retests. Review each local diff for scope and credentials.
