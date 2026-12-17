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

Open [Settings](http://127.0.0.1:8000/settings). Select Groq · online, Fast, review data sharing, check the acknowledgment and save. Use [AI assistant](http://127.0.0.1:8000/chat). Existing local profiles stay offline until you select Groq. The old Hosted option uses separate credentials. No browser key field exists.

### Advanced acceptance retest

Restart the backend as above and refresh the built UI. No .env edit is required. DM_GROQ_OUTPUT now controls structured JSON only. Fast chat uses low reasoning effort and Advanced uses medium. The two chat limits include reasoning and visible output. Groq accepted both settings live. Timeout remains 35 seconds.

Select Groq Advanced, save and open a new conversation. Ask exactly

> Design a scalable URL shortening system. Explain the architecture, database schema, collision handling and trade-offs.

Check all four parts, verify code uniqueness across shards and confirm the answer survives reload. Send a follow-up. An intentional token cutoff with visible text should show **Incomplete answer** even after reload. **Continue answer** on the latest plain Groq turn sends one follow-up using bounded history. **Regenerate** replaces the turn on successful generation. Neither fires automatically.

The provider adapter used to raise on any non-stop reason before delivering the terminal delta and recording usage. The route never committed that answer. Now a length finish with content emits tokens, then `incomplete`, then `done` after saving. History includes `finish_reason` and available numeric completion and reasoning counts. Reasoning text stays excluded. A length finish without text, missing terminal reason, unexpected finish, timeout, network failure or 429 reports an error. Stop cancels the stream. None of these error paths deliberately commits a partial turn. A missing SSE `done` is a client failure even after `incomplete`.

For a single live check run `.\.venv\Scripts\python.exe -m scripts.v2_chat advanced --case url` from the root. Omitting --case runs all six synthetic prompts with pauses. For Edge set LIVE_GROQ and LIVE_GROQ_DESIGN to 1 in a temporary PowerShell session in frontend. Run `npm.cmd run e2e -- --grep "Advanced system design"` with DM_GROQ_ADVANCED_OUTPUT set first to 4096 and then to 256 in that session. Each run consumes one real request. The low cap relies on the model producing some visible text before reaching the limit.

### Owner checks · USER_ACCEPTANCE_PENDING

1. Start with a new synthetic conversation. With Groq consent unchecked and saved, confirm Send is disabled and Settings is linked. Grant consent and save. Use no private material.
2. Choose Fast and ask “Compare a stack and a queue in three sentences.” Check visible text, correctness, clarity and response speed. Ask a follow-up, reload and check both answers. Inspect Settings for usage.
3. Select Advanced explicitly. Ask “Which of those two structures fits BFS and why?” Check the choice, continuity and explanation. Return to Fast. Confirm model selection persists after reload.
4. Request a long explanation, press Stop before completion and reload. No incomplete turn should be committed. A turn completed before Stop may already be saved. Ask another question.
5. Select Local Ollama and save. Ask a short question while Ollama is running. Confirm local status. Return to Groq and confirm acknowledgment is required again.
6. Optional local cap check in a test session. Set DM_GROQ_RPM=1, restart, send two quick Fast requests and expect a clear wait message on the second. Restore the original value and restart. Do not exhaust a real quota deliberately.
7. Record inaccuracies, time to first text, overall latency, interruptions and model preference. Only the owner may approve proceeding to Stage 2.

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

### Advanced correction results · USER_ACCEPTANCE_PENDING

84 Python tests passed (88% coverage on the coverage run), including simulated terminal deltas, trailing usage, manual continuation, regeneration, empty length, unexpected end, timeout, network failure, rate limits, consent and cancellation. Final pytest rerun passed in 38.59 s. Ruff, pip check, TypeScript, formatting, six Vitest tests and the production build passed. Biome reported 19 warnings and Vite warned about chunk size.

Two live Groq Edge tests passed in 33.2 s, including Fast, Advanced memory, the original URL prompt and history reload. One isolated 256-token Edge test passed in 22 s, verifying a saved partial, warning and enabled recovery controls after reload with one call. Continuation and regeneration requests were exercised with simulated Groq streams. Two local Edge regressions passed in 1.1 minutes including Ollama chat, local embeddings, cited search, Stop and reload. No deliberate live rate limit. See V2_PERFORMANCE for the six-case SSE sample, specific answer defects and targeted rechecks. Owner retest remains required.
