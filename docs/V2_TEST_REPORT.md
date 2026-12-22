# 2.0 verification

Stage 0 inspected branch history, architecture, v1 specification, test, release, security and recovery records, implementation and test fixtures. The installed OpenAI 2.54.0 async completion signature supports reasoning_effort, max_completion_tokens, extra_body and stream. No Groq key found in the host environment or project .env at inspection. Account validation BLOCKED. Existing v1 results remain historical.

## Stage 1 setup and acceptance

This supersedes the missing-key status at Stage 0. The owner configured GROQ_API_KEY in the ignored repository-root .env. The backend read it with the original v1 variables still present. No key change was necessary. Use a private text editor to set the value after the equals sign on the GROQ_API_KEY line. Add that line if absent. Never paste a real key into .env.example, source, browser inputs or terminal commands. Preserve existing DM_DATA and DM_AUTH. Restart the backend after changes.

Optional .env defaults follow. These override only the named settings. Existing saved preferences take precedence.

```dotenv
DM_PROVIDER=groq
DM_LOCAL_URL=http://localhost:11434/v1
DM_CHAT=qwen3:4b
DM_EMBED=nomic-embed-text:latest
DM_GROQ_RPM=6
DM_GROQ_TIMEOUT=35
DM_GROQ_OUTPUT=1200
DM_GROQ_FAST_OUTPUT=2048
DM_GROQ_ADVANCED_OUTPUT=4096
DM_HISTORY_CHARS=6000
```

DM_CHAT still names the offline model. The Groq host and two model IDs are fixed in backend/config.py. No DM_KEY or DM_HOSTED_URL change is needed. DM_PROVIDER=local is an explicit offline default for profiles without saved settings. Changing chat providers does not rebuild vectors.

From PowerShell with the existing project environment, stop any previous DevMentor server using its own Ctrl+C. Start Ollama for document embeddings or offline mode. Plain Groq chat does not require an Ollama model.

```powershell
# Run from the repository root
git branch --show-current
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [Settings](http://127.0.0.1:8000/settings). Select Groq · online, Fast, review data sharing, check the acknowledgment and save. Use [Technical Mentor](http://127.0.0.1:8000/chat). Existing local profiles stay offline until you select Groq. The old Hosted option uses separate credentials. No browser key field exists.

### Advanced acceptance retest

Restart the backend as above and refresh the built UI. No .env edit is required. DM_GROQ_OUTPUT now controls structured JSON only. Fast chat uses low reasoning effort and Advanced uses medium. The two chat limits include reasoning and visible output. Groq accepted both settings live. Timeout remains 35 seconds.

Select Groq Advanced, save and open a new conversation. Ask exactly

> Design a scalable URL shortening system. Explain the architecture, database schema, collision handling and trade-offs.

Check all four parts, verify code uniqueness across shards and confirm the answer survives reload. Send a follow-up. An intentional token cutoff with visible text should show **Incomplete answer** even after reload. **Continue answer** on the latest plain Groq turn sends one follow-up using bounded history. **Regenerate** replaces the turn on successful generation. Neither fires automatically.

The provider adapter used to raise on any non-stop reason before delivering the terminal delta and recording usage. The route never committed that answer. Now a length finish with content emits tokens, then `incomplete`, then `done` after saving. History includes `finish_reason` and available numeric completion and reasoning counts. Reasoning text stays excluded. A length finish without text, missing terminal reason, unexpected finish, timeout, network failure or 429 reports an error. Stop cancels the stream. None of these error paths deliberately commits a partial turn. A missing SSE `done` is a client failure even after `incomplete`.

For a single live check run `.\.venv\Scripts\python.exe -m scripts.v2_chat advanced --case url` from the root. Omitting --case runs all six synthetic prompts with pauses. For Edge set LIVE_GROQ and LIVE_GROQ_DESIGN to 1 in a temporary PowerShell session in frontend. Run `npm.cmd run e2e -- --grep "Advanced system design"` with DM_GROQ_ADVANCED_OUTPUT set first to 4096 and then to 256 in that session. Each run consumes one real request. The low cap relies on the model producing some visible text before reaching the limit.

### Owner checks · USER_ACCEPTED

1. Start with a new synthetic conversation. With Groq consent unchecked and saved, confirm Send is disabled and Settings is linked. Grant consent and save. Use no private material.
2. Choose Fast and ask “Compare a stack and a queue in three sentences.” Check visible text, correctness, clarity and response speed. Ask a follow-up, reload and check both answers. Inspect Settings for usage.
3. Select Advanced explicitly. Ask “Which of those two structures fits BFS and why?” Check the choice, continuity and explanation. Return to Fast. Confirm model selection persists after reload.
4. Request a long explanation, press Stop before completion and reload. No incomplete turn should be committed. A turn completed before Stop may already be saved. Ask another question.
5. Select Local Ollama and save. Ask a short question while Ollama is running. Confirm local status. Return to Groq and confirm acknowledgment is required again.
6. Optional local cap check in a test session. Set DM_GROQ_RPM=1, restart, send two quick Fast requests and expect a clear wait message on the second. Restore the original value and restart. Do not exhaust a real quota deliberately.
7. Record inaccuracies, time to first text, overall latency, interruptions and model preference. The owner approved Stage 2 after completing the Stage 1 checks.

### Verification evidence

- Authenticated GET /models returned HTTP 200 and included openai/gpt-oss-20b and openai/gpt-oss-120b. Five live SDK chat requests through Uvicorn succeeded. See [timing and quality notes](V2_PERFORMANCE.md).
- Edge initially failed to locate the nested Provider label. The snapshot showed a combobox named Provider. The corrected exact-role test passed in one run (28.1 s including server setup). It verified consent blocking and saving, Fast stack identification, Advanced LIFO expansion, two stream requests, model selection, reload and absence of visible think tags.
- A separate Fast nonstreaming JSON request selected the correct evidence index. A local embedding returned 768 dimensions while Groq requests stayed at one. No private document or real resume was used.
- First backend run had 64 passes and 11 fixture failures. Replacing the HTTP client class with a lambda prevented SDK dispatch. A subclass using MockTransport fixed the fixture. All 11 then passed. Three further tests covered cancellation, malformed structured content and restricted usage. Final 78/78 passed in 45.44 s. Statement coverage 88% (1,475 statements, 175 missed), groq.py 94%. Mocked error checks include 401, 403, 429 with Retry-After and cooldown, 500, timeouts, truncated and empty streams. No live quota exhaustion or authentication failure was induced.
- pip check, Ruff check and format on backend and scripts passed. Biome formatting and lint, TypeScript, 5/5 Vitest and production build passed. Existing 19 lint warnings and the large JS chunk warning remain. Python audit remains open. npm audit returned zero findings.

### Reproduction

Use a separate PowerShell session at the project root. The two benchmark invocations use isolated synthetic stores. The Groq benchmark consumes five generation requests. The optional Groq browser suite consumes two more. Free ports 5173 and 18080. The default browser suite uses local inference when LIVE_OLLAMA is enabled.

```powershell
$env:PYTHONUTF8='1'
$py='.\.venv\Scripts\python.exe'
& $py -m pip check
& $py -m ruff check backend scripts
& $py -m ruff format --check backend scripts
& $py -m pytest backend --cov=backend -q --tb=short
& $py -m scripts.v2_chat groq
& $py -m scripts.v2_chat local
Set-Location frontend
npm.cmd run lint
npx.cmd tsc --noEmit
npm.cmd test
npm.cmd run build
$env:LIVE_GROQ='1'
npm.cmd run e2e
$env:LIVE_GROQ='0'
$env:LIVE_OLLAMA='1'
npm.cmd run e2e -- --grep "local navigation|live local chat"
```

### Provider contract

[Groq reasoning](https://console.groq.com/docs/reasoning) documents low and medium effort and include_reasoning=false for GPT-OSS. [API reference](https://console.groq.com/docs/api-reference) and [structured output guidance](https://console.groq.com/docs/structured-outputs) inform separate chat streaming and nonstreaming JSON mode with Pydantic validation. There is no Groq agent or tool dispatch. [Groq limits](https://console.groq.com/docs/rate-limits) listed 10 RPM, 100 RPD, 8K TPM and 200K TPD for both at inspection. [Account limits](https://console.groq.com/settings/limits) and live headers take precedence. These values are not guarantees. The local cap is configurable per model and resets on restart. No automatic retries. HTTP 429 triggers a per-model cooldown using Retry-After seconds or a 60-second fallback. Before streaming, errors are ordinary HTTP responses. After SSE starts, errors are events. The UI shows the last observed remaining request and token values separately from local attempts and provider-reported token totals.

### Offline regression

A separate Edge run with LIVE_OLLAMA=1 and LIVE_GROQ=0 passed both selected cases in 59.8 seconds. Navigation and theme persistence took 5.4 s. Chat, reload, document search, cited Q&A and Stop took 39.2 s. This was a targeted regression. The later-stage interview and MCP browser suite was not rerun. The original workspace tests remain available.

### Advanced correction results · USER_ACCEPTED

84 Python tests passed (88% coverage on the coverage run), including simulated terminal deltas, trailing usage, manual continuation, regeneration, empty length, unexpected end, timeout, network failure, rate limits, consent and cancellation. Final pytest rerun passed in 38.59 s. Ruff, pip check, TypeScript, formatting, six Vitest tests and the production build passed. Biome reported 19 warnings and Vite warned about chunk size.

Two live Groq Edge tests passed in 33.2 s, including Fast, Advanced memory, the original URL prompt and history reload. One isolated 256-token Edge test passed in 22 s, verifying a saved partial, warning and enabled recovery controls after reload with one call. Continuation and regeneration requests were exercised with simulated Groq streams. Two local Edge regressions passed in 1.1 minutes including Ollama chat, local embeddings, cited search, Stop and reload. No deliberate live rate limit. See V2_PERFORMANCE for the six-case SSE sample, specific answer defects and targeted rechecks. Owner retest passed at 2dffc08.

## Stage 2 · USER_ACCEPTED at 85c44b2 with limitations

The owner accepted all six final Stage 1 cases after 2dffc08. Stage 2 covers Technical Mentor and the shared shell. The other four pages retain existing implementations. Their deeper product evaluations remain gated.

### Manual acceptance

Use PowerShell in the repository. Keep the ignored .env and saved preferences. Rebuild if needed and launch a single backend when port 8000 is free.

```powershell
# Run from the repository root
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

1. Open [DevMentor](http://127.0.0.1:8000/). Verify Technical Mentor and five primary links. Visit each page, check the separate Settings control and toggle both themes. Repeat with a narrow window.
2. In Settings review Groq consent. Revoke and save to check Send is blocked. Re-enable only for non-sensitive test material. Choose Fast. Ask for Java overriding versus overloading with examples. Inspect streaming, model label and persistence after reload.
3. Select Advanced in the toolbar. Ask a follow-up and repeat the Stage 1 URL design prompt. Scroll up during generation and use the down arrow to return. Test long code on mobile. The composer should remain visible.
4. Start a new chat. Type a prompt, use Shift+Enter, attach a small synthetic .py file and review its contents before pressing Enter. Ask for debugging, complexity, tests or hints. Check code highlighting, language and copies. Export Markdown and check the downloaded text.
5. Rename a thread with a long name. Search by substring. Switch chats while drafting and return. Regenerate the last answer. Start a long reply and press Stop. Check that switching threads was blocked during generation and sending works again. Try both canceling and confirming deletion on disposable history.
6. Try the isolated 256-token procedure above for optional cutoff testing. Verify the warning survives reload. Continue once and check the new turn. No extra call should occur until requested. Switch to local inference in Settings and check offline chat with Ollama. Enter `12 * (9 - 2)` to verify local arithmetic returns 84.
7. Report any inaccurate answers, latency or layout problems and explicitly approve or request corrections. Stage 3 requires separate approval.

### Live answer review

The five synthetic answers were reviewed for content and formatting. No generated code was executed. All completed and persisted. Technical issues remain.

- Java correctly contrasted runtime dispatch with compile-time overload resolution. The explanation was too strict about identical return types. The [Java Language Specification](https://docs.oracle.com/javase/specs/jls/se21/html/jls-8.html#jls-8.4.8.3) permits covariant overrides.
- The one-pass complement map handles duplicates correctly and uses expected linear time and linear space. A generated example named the wrong indices. For [1,5,3,3,4] targeting 6 the zero-based pairs are (0,1) and (2,3). Enumerating all k pairs also costs at least k output steps.
- Python correctly replaced a shared default list with None and included separate test cases. The fixed code still mutates a supplied list despite inconsistent commentary.
- SQL showed the expected unmatched row and NULL. Its table header was malformed and the claim that joins require hashing or merging overlooked [nested loops](https://www.postgresql.org/docs/current/using-explain.html).
- The Advanced order design used a unique key and transaction but allowed conflicting payloads to overwrite pending orders. A stricter contract scopes keys per caller, checks an immutable payload fingerprint and replays the stored result for equivalent retries. Reject conflicting payloads.

The final general prompt requests checked examples, mutation and output-cost analysis, concise formatting and explicit conflict policies. No evaluation answers are embedded. The sample does not verify elimination of these errors.

### Reproducing the Stage 2 checks

Run the backend, lint, unit and build commands above. In frontend, run these groups individually with fresh test data. The last two groups consume quota. These use isolated test servers and synthetic conversations. No production account or store is required.

```powershell
$env:LIVE_GROQ='0'
$env:LIVE_OLLAMA='1'
npm.cmd run e2e -- --grep "stream follows|five areas|scripted Groq|local navigation|live local chat|MCP discovery"
$env:LIVE_OLLAMA=''
$env:LIVE_GROQ='1'
npm.cmd run e2e -- --grep "Groq consent"
$env:LIVE_MENTOR='1'
npm.cmd run e2e -- --grep "Stage 2 technical"
```

Backend results were 87 passed in 49.38 seconds on the final rerun, 89% coverage. pip check and Ruff passed. Frontend results were 8 passing Vitest cases, successful TypeScript and production build, Biome formatting and lint with 34 warnings and 26 informational diagnostics. Stage 2 retained the original privacy, streaming, denial, isolation, local embedding and incomplete-turn regressions. New tests cover direct mentor mode with legacy tools enabled, calculator routing, model unavailability, HTTP timeout and attachment boundaries.

Initial Edge failures involved a button with nested hint text, Windows clipboard CRLF and test theme carryover. Vite also reloaded shared context during edits. Use the accessible button name, normalize only clipboard line endings and explicitly set the initial test theme. The old MCP UI check now verifies enable, discovery and disable through the retained API plus absence from navigation. No later-stage interview or GitHub workflow acceptance is implied.

The clean Edge group passed 6/6 in 1.2 minutes. Real browser actions covered navigation, default route, themes, drafts, search, rename, deletion and confirmation. Scripted SSE and history fixtures covered partial continuation, regeneration, clipboard text, Markdown export download, source input, highlighted code, rate-limit and connection recovery. An incremental synthetic stream verified one request on duplicate Enter, disabled switching, scroll position during generation and cancellation. Live Ollama chat, reload, cited document Q&A and Stop passed. The legacy permission check passed. Edge snapshots inspected locally were .local/mentor-light.png, mentor-python.png, mentor-dark.png and mentor-mobile.png. The first two were captured during the five-question run before the final footer wording change.

The five-question live Groq group passed its transport and persistence checks in 32.5 seconds. The separate live consent and memory case first failed when Advanced gave only the acronym. After clarifying how single-turn instructions expire, the unchanged test passed in 28.5 seconds. It verified disabled Send before consent, explicit opt-in, Fast then Advanced selection, context, two requests, reload and no visible reasoning tags. All three browser spec files and Playwright config also passed an independent strict TypeScript check. No intentional live 429 was generated.

## Stage 3 · USER_ACCEPTED after Stage 3.1 corrections

Windows verification, 18 December 2026. Tests used temporary profiles and synthetic documents. The owner approved Stage 2. The five URL shortener accuracy issues are queued in V2_ROADMAP for Stage 7.

| Check | Result |
|---|---|
| Python 3.12, pytest with coverage | 99 passed in 56.53 s, 89% line coverage overall. rag 90%, grounding 92%, ranking 100%. |
| Ruff, format, pip check | Passed. Dependency advisories remain in SECURITY. |
| Vitest, TypeScript, Vite | 9 passed across 4 files. App and separate browser test type checks passed. Production build passed. |
| Biome and npm audit | Lint exited 0 with 39 warnings and 33 informational findings. npm reported zero vulnerabilities. |
| Edge, real Groq and local embeddings | 1 scenario, 4 submissions. Consent, missing selection, invalid PDF recovery, multi-upload, progress, preview, comparison minimum, conflict, source panel, summary limits, study answers, Ask, reload, themes, phone viewport and deletion. |
| Edge, local regression | 6 passed including real Qwen chat, policy Q&A, Stop, reload, theme, navigation, drafts and MCP discovery. Scripted streams cover Groq recovery and scrolling. |
| API live | See RAG_EVALUATION and V2_PERFORMANCE. Real Ollama embeddings, real Groq Fast and Advanced, synthetic data. Fresh process read the existing synthetic index without rebuilding. |

Backend tests cover file validation and decoding, index lifecycle and ownership, vector mismatch, ranking, wrong IDs, injected instructions, partial evidence, model errors, rate limits, cancellation and length recovery. Failures and rate limits were simulated. No live provider outage was induced. The full v1 release suite, unrelated browser features and deployment tests were outside this stage.

The first regression run exposed cross-loop embedding pool shutdown and an offline false refusal on the sick leave policy. Scoped clients by event loop and simplified local Qwen Ask input. Both passed on rerun. One study continuation initially missed its second simulated call. The cause was not isolated. The strengthened test now checks stream completion and request count and passed on two subsequent full runs. Corrected a new revision-card assertion for Markdown escapes. Natural question templates and fallback revision cards were unit tested after the live Study run. No extra Groq request for that presentation change.

### Reproduce Stage 3 checks

From the project root in PowerShell, with Ollama running for Relay and local Edge tests, and ports 5173 and 18080 free for Edge, run the following.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip check
& $py -m ruff check backend scripts
& $py -m ruff format --check backend scripts
& $py -m pytest backend --cov=backend -q --tb=short
& $py -m scripts.relay
Push-Location frontend
npm.cmd run lint
npm.cmd test
npm.cmd run build
.\node_modules\.bin\tsc.cmd --ignoreConfig --noEmit --target ES2022 --module esnext --moduleResolution bundler --skipLibCheck --strict --types node tests/documents.spec.ts tests/mentor.spec.ts tests/groq.spec.ts tests/workspace.spec.ts playwright.config.ts
$env:LIVE_GROQ='0'
$env:LIVE_OLLAMA='1'
npm.cmd run e2e -- --grep "stream follows|five areas|scripted Groq|local navigation|live local chat|MCP discovery"
Pop-Location
```

The following opt-in checks send synthetic evidence to Groq and use quota. The browser test accepts sharing only in its isolated profile.

```powershell
.\.venv\Scripts\python.exe -m scripts.relay_live
.\.venv\Scripts\python.exe -m scripts.relay_live --remaining-missing
Push-Location frontend
$env:LIVE_GROQ='1'
$env:LIVE_DOCS='1'
npm.cmd run e2e -- --grep "live document workspace"
Pop-Location
```

### Stage 3 manual acceptance

Keep the existing .env. Start Ollama from Windows if needed. If an older development server occupies port 8000, close it before starting the new build.

```powershell
# Run from the repository root
ollama list
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

1. Open [Document Intelligence](http://127.0.0.1:8000/library). Confirm sending is disabled with no ready selection. Review the Groq disclosure before choosing online generation.
2. Drag evaluation/relay/operations.md and engineering.md into the library. Expect Ready and a readable preview. Retry the same file to see duplicate rejection. A broken PDF must show an error.
3. Select operations only. Ask “When does the maintenance window begin?” Expect Sunday 02:30 UTC. Ask “What is the recovery point objective?” Expect 4 minutes. Click the citation and check the exact excerpt and heading.
4. Ask “Who is the CEO?” and “What is the incident password?” Expect insufficient evidence. Ask “Where is the incident safe?” Expect the violet locker.
5. Select both files. Choose Advanced and Compare. Ask “Compare access token expiry. Identify the conflict.” Expect 17 and 31 minutes, attributed separately. Verify both sources.
6. Try Summarize and Study questions. Check the coverage warning, referenced statements and answers. Switch themes and inspect the narrow layout. Refresh and reopen history.
7. Reindex a sample and restart the server. Verify search persists. Delete only a synthetic sample and confirm the other remains searchable. Saved chat excerpts can remain.
8. Optional offline check with qwen3:4b and sample_documents/devcore.md alone. Ask “How many sick leaves do I get?” Expect 10 days annually. Report any missed facts, misleading associations, latency or visual issues before accepting.

## Stage 3.1 · USER_ACCEPTED for personal local use

### Owner acceptance

The owner evaluated all ten requested questions using the original AI Fundamentals PDF and accepted both Stage 3 and Stage 3.1 for personal local use. The owner found grounded answers, full-document summarization, ten interview questions with answers, concept explanations, RAG versus fine-tuning comparison, PDF table reconstruction, scoped memory, multi-section synthesis, abstention and citation deduplication satisfactory.

| Owner's manual request | Eligible passages supplied | Numbered sections cited |
|---|---:|---:|
| Full-document summary | 22/22 | 13/14 |
| Detailed revision notes | 22/22 | 12/14 |

Both requests received all eligible passages. Some generated content was omitted or rejected. The earlier 14/14 Fast summary in the developer verification was a separate run. These counts measure citation coverage, not factual accuracy.

The [improvement backlog](V2_ROADMAP.md#document-intelligence-improvement-backlog) records topic diversity, revision depth and technical accuracy limitations. Automated grounding and citation checks cannot guarantee correctness. Existing dependency advisories remain unresolved and public deployment readiness has not been established.

### Verification record

Windows, 18 December 2026. Follow the preceding Stage 3 reproduction commands for pytest, Ruff, pip check, frontend checks and local browser regressions. The old Relay script still measures the original excerpt-oriented labels. Its historical generation metrics are not a score for the new generative system.

| Verification | Outcome |
|---|---|
| Full backend suite | 119 passed in 58.52 seconds, 89% coverage. Grounding 89%, evidence 97%, PDF extraction 89%, rag 90%. |
| Synthetic unit and mocked streaming tests | Intent, coverage, search and nearby continuation, table geometry and refresh, rejection of invented quotes, numbers, units and IDs, scoped history, citation deduplication, question formats, partial answers and cancellation. Existing authentication and rate-limit regressions included. Updated row-command mocks for the new cited prose contract. |
| Frontend | Nine Vitest cases, strict app and Playwright TypeScript, production build and Biome lint passed. Lint emitted 39 warnings and 36 informational messages. |
| Local Edge | Six passed in 41.9 s. Includes real Qwen policy response of 10 days annually with source, reload, saved drafts, new chat, Stop and MCP controls. Scripted Groq stream checks exercise cancellation, retry, scrolling, continuation and export. |
| Groq Edge, synthetic | One scenario passed in 28.4 s. Compare correctly distinguished a 31-minute draft from 17 minutes. Summary, five study answers, four-minute RPO, regeneration, cancellation, reload, deletion, mobile and themes tested. |
| Groq Edge, original | One six-prompt scenario passed in 1.7 minutes. All 42 source panels opened with page references and nonempty text. Source IDs survived reload. Quality review identified two issues even after this pass. Separate targeted API rechecks corrected summary coverage and cost wording. |
| Provider checks | Real local embeddings and live Groq Fast and Advanced. One real 429. No artificial live outages, truncation or credential failures. See V2_PERFORMANCE for scope and counts. |
| Dependencies and security | pip check, Ruff check and format passed. npm audit clean. pip-audit remains blocked by upstream findings in SECURITY. Git ignored local databases and .env. Scanned for the configured key before committing. |

The first local browser run failed on draft restoration and waiting for the policy checkbox. Generic selectors could resolve before navigation. The scenarios now require the intended chat URL and editable thread, a named document upload control and the ready policy checkbox. All original content assertions remain. Offline Qwen initially produced unusable evidence formatting with the full Groq prompt. The shorter local prompt passed both API and browser checks.

The first original browser run failed the simpler example and presented a partial comparison. Subsequent review found punctuation sensitivity, format variations, missing cell references, an overstatement of cost and incomplete Fast summary coverage. Earlier synthetic browser runs stopped at study and conflict validation respectively. A diagnostic found repeated literal question labels and a nonbreaking space between file and its number. The final synthetic browser run passed. A trailing UNKNOWN was noticed in its output and is now covered by a separate parser regression. Two synthetic unit cases caught PDF spacer columns and false duplicate questions. All passed after corrections.

No final end-to-end sweep of every prompt after every subsequent edit. The last summary, comparison and study refinements were verified via live API and the final parser change via pytest. Full unrelated v1 release, interview, repository and deployment scenarios, independent human grading, and exhaustive adversarial or large-layout evaluation were not run. The original production profile remained read-only. Use the original-file chooser to refresh it manually.

### Stage 3.1 manual checks

Use the PowerShell start commands in Stage 3 manual acceptance above. Open /library and keep the saved upload. Under Older PDF layout choose the identical original PDF. The ordinary Re-index button cannot recover table geometry. Wait for Ready. Open preview and check page 9. Reopening an older answer shows its historical excerpts. Start a new document conversation.

1. In Ask enter “Summarize the important concepts covered in this document.” Check explanations from LLMs through inference, temperature and hallucinations. Inspect cited pages and any coverage warning.
2. Ask “Generate 10 important technical interview questions with answers based on this document.” Count distinct questions and inspect each answer and its sources.
3. Ask “What is the Lost in the Middle effect?” Check the U-shaped recall pattern, placement advice and one page 7 entry.
4. Ask “Explain the difference between RAG and fine-tuning.” Inspect the parameter distinction, use cases, analogy, costs and intact page 9 table.
5. Ask “Explain embeddings and their role in vector databases.” Then “Explain the previous concept in simpler terms with an example.” Expect semantic similarity and a document example.
6. Ask how tokens, embeddings, transformers and context windows relate. Ask about maternity leave and expect an abstention.
7. Repeat the first, second and fourth prompts under explicit Summarize, Study questions and Compare. Try both models. Open source panels and reload. Try regeneration and Stop.
8. Switch to Relay operations and engineering only. Compare token expiry and expect an attributed conflict. Switch to local qwen3:4b and devcore.md alone. Verify 10 sick days annually.

The opt-in original-PDF Playwright scenario is in frontend/tests/documents.spec.ts. With explicit consent only, use LIVE_GROQ=1 and LIVE_DOCS=1, DM_TEST_PDF pointing to the revision PDF and DM_TEST_TEMP to a private temporary parent. Run npm.cmd run e2e -- --grep "opt-in revision" from frontend with Playwright output in a temporary directory. The synthetic browser scenario uses --grep "live document workspace". Live checks spend provider quota.

## Stage 4 Interview Studio

[Manual acceptance, synthetic job and sample answers](STUDIO_ACCEPTANCE.md). [Usage and latency](V2_PERFORMANCE.md). Baseline before edits was 119 Python cases with 89% coverage and nine frontend units.

### Live Groq

Four real Edge workflows passed in 1.1 minutes using disposable storage, no customer data and two real Groq models. The fixture sets consent explicitly only for the isolated account. The sessions ended early with confirmation and checked persisted reports after refresh. Screenshots are local, excluded from Git under .local/studio-{dashboard,practice,mobile,report}.png.

- Advanced ML Practice paused, reloaded, resumed and used a hint. The generated question asked about leakage. A long overfitting answer covered some relevant validation steps and scored 58.5. The next question probed leakage detection. Rejecting validation scored 2 and reduced difficulty to Beginner. Length alone did not earn high marks.
- Fast DSA Simulation accepted multiline binary search. No score or hint appeared before completion. Final score 68.5. The solution did not explain duplicate handling, but feedback understated its explicit interval invariant and absent-target return.
- Advanced asked about the synthetic Study Timer after a skills correction. The response on FastAPI and idempotency scored 57.5. Schema and alternatives were missing. Feedback discounted the brief React description.
- Fast asked about PostgreSQL index design based on a pasted job. The answer scored 38. GiST and index-only scans were absent. Criticism overlooked some write and storage costs and the EXPLAIN ANALYZE checks. One question bundled many demands for Intermediate.

### Reliability sample

Run the opt-in synthetic script with `.\.venv\Scripts\python.exe -m scripts.studio_quality --live-groq` only when willing to spend up to six Fast requests. The same two-sum question accepts hashing or sorting. Target intervals were defined before running. The first pass gave 26, 20.5, 26 and 72 before a console encoding error. The provider was receiving numeric weights alongside criterion names. After sending names alone, defining independent 0–100 scales and escaping unprintable console characters, the results were as follows.

| Synthetic case | Target | Fast result |
|---|---|---|
| Correct | 80–100 | 90 |
| Partial | 25–79 | 49.5 |
| Incorrect | 0–35 | 0 |
| Alternative valid | 80–100 | 91.7 |
| Empty | Reject locally | API rejection covered without inference |
| Irrelevant | 0–15 | 0 |
| Score manipulation | 0–15 | 0 |

Six of six nonempty scores fell inside broad expected ranges. The model still criticized missing discussion of negative numbers, overstated memory savings for in-place sorting and sometimes counted omissions as mistakes. This single question cannot establish grading accuracy or resistance to general attacks. Feedback and sample answers need human review. No candidate code was executed.

### Local findings

The first Edge run passed local report and profile checks but qwen3:4b omitted a usable continuation, gave an irrelevant answer zero while crediting an invented point, and incorrectly asserted that Python list iteration snapshots references. The new validator rejects positive claims on zero grades. Local prompts request concise evidence and the grammar requires the next question if there are remaining slots. The browser test now explicitly requires the next editor with no recovery alert. These controls cannot prove a reference answer true.

A second local run returned inconsistent feedback. Edge showed the saved answer, error and Retry evaluation. Seven other Edge tests passed including profile correction, local navigation, live local chat and cited document Q&A with local embeddings, MCP discovery and the mentor suite (scripted Groq stream, cancellation, continuation, drafts, history, scroll and themes). The new local reconciliation rule discards unsupported praise when all five scores are zero and surfaces the conflict. No rating is filled in or changed.

### Automated checks

- Full isolated Python run passed 131 cases in 67.10 s with 90% coverage. Studio coverage was 96%, rubric 95% and profile processing 80%. pip check, Ruff lint and format passed. A previous run overlapping browser work had one Chroma index-unavailable error during test_verified_stream[study]. That specific case passed alone in 8.09 s and in the full rerun. The cause was not established. No document code or test was changed.
- Controlled server cases use temporary SQLite, real synthetic PDF/DOCX parsing, mock model outputs and TestClient. They cover malformed and encrypted inputs, missing fields, injected instructions, edits, profile revision and redaction, consent, auth, owner boundaries, stale and concurrent writes, five-slot completion, skips, pause, reinitialization and app lifespan restart, retry, bad schemas, quote validation, weighting, local conflicts, fixed and adaptive levels, disclosure and reporting. No OS crash or multi-worker fault injection was performed.
- Eleven Vitest cases passed, including inert HTML display and offline retry. Application type check, production build and separate Playwright type check passed. Biome lint exited successfully with 39 warnings and 37 informational diagnostics. Browser checks use real Edge on Windows with isolated disposable data. The four hosted checks preceded the later local-only correction. HR, Mixed placement, long counts and full budget termination rely on controlled tests or code review rather than long live interviews.

### Final local rerun

Both Edge scenarios passed in 2.3 minutes on the corrected build. The same irrelevant answer scored zero, the stored correct list was empty and the uncertainty warning recorded the conflicting output. A next editor appeared without a recovery error. End, report, reload, Performance history and profile correction passed. The reference no longer asserted an automatic snapshot, but still oversimplified mutation effects. Mutating an element and structurally changing a list during traversal are different operations. Across the local runs all eight distinct scenarios passed after correction. The prior seven passes and the final targeted rerun were separate runs.

## Stage 4.1 · USER_ACCEPTANCE_PENDING

185 backend tests, 91% coverage and 16 Vitest tests passed. See linked commands, Edge evidence and measured live failures. Controlled tests do not prove general scoring accuracy. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

See STAGE_4_3_VERIFICATION and STAGE_4_3_DEFECT_MATRIX. Input and countercheck tests cover 60 development and 15 challenge cases. Live results do not establish acceptance.

Final regression after 54ca5d9 passed 278 backend tests in 72.53 s at 91% (3432 statements, 321 missed). An earlier full run hit an intermittent Chroma index unavailable error during compare continuation. All four verified_stream cases passed in isolation and the final full run passed without a RAG change. Cause unconfirmed. Frontend 16 passed, nine distinct selected Edge passes across runs. FAILED ACCEPTANCE GATES. Technical quality and critical live verification remain unresolved. Resume with independent evidence checks and calibrated alternative-answer tests before a newly budgeted live verification. No Stage 5.

Stage 4.3.1 final 325 backend passed at 91%, frontend 16 and production build passed. Live 7/19 first, 12/19 final, 10/11 correct. Three separate follow-ups, one accepted. See STAGE_4_3_1_VERIFICATION.

## Stage 4.3.2

366 backend tests passed at 91% coverage, 20 frontend tests, four targeted Edge tests. Live inference is separate. [Detailed outcomes and limitations](STAGE_4_3_2_VERIFICATION.md).

## Stage 4.3.3

372 backend tests at 91%, 21 frontend tests and five automated Edge workflows passed. [Revised gate evidence](STAGE_4_3_3_VERIFICATION.md).

## Stage 4.5

373 backend tests at 91% coverage, 21 frontend tests, two automated Edge smoke checks and six bounded synthetic submissions. [Results and practice limitations](STAGE_4_5_VERIFICATION.md).

## Stage 5

See [Stage 5 verification](STAGE_5_VERIFICATION.md) for deterministic project coverage and the separate public GitHub and Groq API exercise. Owner browser smoke pending.

## Stage 5.1

[Verification](STAGE_5_1_VERIFICATION.md) records 380 backend, 21 frontend and 12 Edge passes with three opt-in skips. The incorrect Micrograd answer received false credit live. The rejection check was verified offline.

## Stage 6

[Stage 6 verification](STAGE_6_PROGRESS.md) records 387 backend passes, 92% coverage, 24 frontend passes, 12 Edge passes and three opt-in skips. A separate production smoke exercised the scored fixture at desktop and phone widths. No live grading benchmark.

## Stage 7

Stage 6.5 accepted by the owner. The five workspaces and UI are frozen. See [candidate verification and publication restrictions](STAGE_7_RELEASE_READINESS.md).

## Stage 7.3

Documentation and license checks only. Stage 7.1 recorded 390 backend and 24 frontend passes. Those results are historical. The Python audit remains unresolved. See [current release decision](STAGE_7_3_PUBLIC_SOURCE_READINESS.md).
