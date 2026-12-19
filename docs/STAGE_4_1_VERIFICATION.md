# Stage 4.1 verification

See the [audit](STAGE_4_1_AUDIT.md), [26-item matrix](STAGE_4_1_DEFECT_MATRIX.md), [synthetic benchmark](../evaluation/studio-v1.json) and [owner checklist](STAGE_4_2_ACCEPTANCE.md). Baseline 7b853f8. Recovery confirmed 3fcebbf and preserved all ten pending files. No installation, schema migration, provider configuration change or existing data rewrite.

## Implementation and recovery

The v2 API keeps the original answer, revision and ownership in SQLite before inference. A pending answer can be retried or closed by posting action continue_unscored and its current revision to /api/studio/{uid}. This irreversible choice retains the answer with evaluation_failed and a null score. It consumes a slot. An unavailable next question can be retried independently or the interview ended. Simulation withholds grades, observations and attempt details until completion. Duplicate actions conflict on stale revisions or an active process-local guard. Use one server worker.

The server isolates imperative controls, redacts contacts and assigns excerpt IDs. A pure control earns five zeros and no inferred gaps. Mixed answers retain assessable text. No candidate code runs. Structured generation combines review and continuation. Named checks require separate claim verdicts, corrections and evidence. Previously a free-form concept name could fail an exact key check even for a related explanation. Other observed failures included quote mismatches, contradictory omissions, provider schema rejections and quota. There is no original payload to prove a unique cause. See [Groq structured outputs](https://console.groq.com/docs/structured-outputs) for the strict schema protocol.

After 500 ms, one repair can regenerate from trusted instructions and the original untrusted data with a sanitized failure category. Groq json_validate_failed uses JSON object mode for the repair with the same server schema, evidence and score requirements. Rate limits and configuration failures stop immediately. Model and budgets unchanged. Server computes 40/20/20/10/10 technical or existing HR weights. Only scored rounds enter means. Partial explanations, unsupported omissions, incorrect claims and subsequent demonstrations have different semantics. Later supported positive observations require strong correctness to clear a matching gap. Reports and profile fields are additive. Older completed reports remain stored as originally produced.

## Automated checks on Windows

From the root using .venv Python 3.12.7, python -m pytest backend --cov=backend -q --tb=short passed 185 in 90.41 s, 91% overall. checks 97%, evaluation 94%, profiles 93%, reports 92%, rubric 96%, studio 95%, topics 100%. Ruff check and format --check backend scripts passed (59 files). pip check clean. The old manual retry fixture now exhausts both automatic attempts before testing manual recovery. A separate test reads a paused session and simulated interrupted answer in a new Python process. No OS crash or distributed race test.

In frontend, npm.cmd test passed 16, npm.cmd run build passed including TypeScript, npm.cmd run lint exited zero with 39 warnings and 39 infos. Biome format check passed for four Studio files. Separate strict Playwright tsc check used PowerShell-expanded spec paths. Earlier LIVE_OLLAMA=1 npm.cmd run e2e passed eight Edge tests in 4 minutes including actual local interview, profile, reload, chat and document Q&A plus scripted Mentor and MCP checks. This predates the final claim-contract refinements. Reused to limit inference. The separate mobile Studio job confirmation test initially missed the lowercase education label. Using exact textbox names avoided matching pasted text and passed 1/1 at 390 px including confirmation reset and horizontal overflow.

## Live sampling

Opt-in python -m scripts.studio_probe --live fast redblack security uses synthetic final slots in temporary SQLite. Other runs selected advanced or local. Counts below cover development iterations, including unsuccessful requests, across changing prompts and schemas. They are not estimates of production rates. A success here means the result passed validation, not that a human agreed. Usage sums exclude unreported calls. Duration sums include backoff. Retry time is the sum of second attempts alone.

Model | Evaluations / calls | First validated | Recovered / retries | Total s / retry s | Usage reports | Prompt / completion / reasoning tokens
---|---|---|---|---|---|---
openai/gpt-oss-20b | 16 / 31 | 0/16 | 5/15 | 83.454 / 25.579 | 15 | 24315 / 7720 / 852
openai/gpt-oss-120b | 4 / 7 | 0/4 | 1/3 | 38.311 / 13.218 | 6 | 10785 / 10875 / 6608
qwen3:4b | 2 / 3 | 1/2 | 0/1 | 375.968 / 123.141 | 3 | 3978 / 1225 / unknown

Separate Edge Studio calls on qwen3:4b both succeeded first try. Question 19.25 s, 280/70 tokens. Combined evaluation 124.75 s, 1321/402. Excludes unrelated chat and embedding calls.

- A, B, C and E scored zero locally without grading calls. Controlled API tests verify preserved answers, fixed rules, simulation privacy and continuation. D scored 81 on Fast after earlier failures. It criticized extra details beyond Beginner scope. F initially failed validation, later scored 25.5 with a false omission. Added omission and overclaim guards. Final F retest scored 88.1 in 7.297 s after an evidence retry. Feedback still overstates what server scoring guarantees.
- Recoloring failed validation repeatedly on Fast and once on Advanced. A named check on Fast recovered from strict HTTP 400 and scored 13 in 7.578 s. It identified both reversed colors and gave the correct rotation in the reference. Review repeated the error and falsely described the rotation as omitted. Added deterministic deduplication and replaced that conflicting review path after this sample. No further live recoloring call. BST reached quota, AVL and alternative correctness rely on controlled cases. No high score accepted for the tested critical error.
- Advanced recovered on the framework case with 17 in 13.859 s and all seven errors identified. Its reference code omitted gradient clearing. Fast recovered on the synthetic CNN project with 62.5 in 6.485 s and no invented project facts in the rendered reference. Advanced project probe hit quota. Local chaining failed quote checks then scored 90 in 106.281 s using excerpt IDs.
- Only the resumed Fast probes (six calls across three evaluations) exercised the latest work during recovery. All three needed repair. The security rerun followed the final prompt and coverage corrections. The 30-case file is a benchmark definition, not 30 live passes. Model consistency, first-pass reliability, evidence relevance, parsing unusual layouts and security generalization remain open risks. No deployment approval.
