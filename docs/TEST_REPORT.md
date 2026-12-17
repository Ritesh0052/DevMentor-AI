# Verification
Environment PASSED via py -0p, py -3.12, node -v, npm.cmd -v, git --version, ollama list. Docker BLOCKED. CI NOT_RUN.
- Phase 1 — pip install --dry-run and pip check PASSED. First pytest during installation had two missing imports. After installation python -m pytest backend -q passed 4/4 including health and Chroma NumPy round trip. Ruff passed. npm.cmd install found 0 vulnerabilities. See backend/config.py and .env.example.
- Phase 2 — backend/llm.py and tests/test_llm.py. Ruff and pytest 4 passed. python -m scripts.live PASSED local SDK arithmetic fast 9.42s and deep 6.27s, one character each. Direct effort none leaked thinking so keep parser active and request /no_think. Hosted NOT_RUN.
- Phase 3 — backend/store.py plus test_store.py. Ruff and pytest 5 passed. SQLite WAL, scoped JSON records, atomic turn transcripts and optimistic concurrency.
- Phase 4 — backend/rag.py and test_rag.py. Ruff and pytest 14 passed including real vector storage with fixture embeddings, file formats, invalid citations, lower-ranked evidence, unsupported multiplier and isolation. scripts.evaluate live indexing 3.672s. Answer quality IN_PROGRESS.
- Phase 5 — backend/agent.py and test_agent.py. Ruff and pytest PASSED 21. Streamed parallel calls and chaining mocked. Calculator negative cases passed. External services NOT_RUN.
- Phase 6 — backend/server.py and bridge.py with test_bridge.py. 22 pytest tests passed including real stdio discovery and text_metrics. Streamable HTTP NOT_RUN. RAG follow-up 23 passed, first live structured SDK timeout, native schema succeeded but selected unrelated evidence. Revised ranking under evaluation.
- Phase 7 — backend/api.py main.py and tests/test_api.py. 24 pytest passed incl mocked streaming and origin check. Ruff passed after logging fix. Local native structured generation changed in llm.py. Revised evidence ranking still IN_PROGRESS.
- Phase 8 — frontend/src and Vite config. npm.cmd run lint initially failed 5 rules, now passes with warnings. npm.cmd test passed 1, npm.cmd run build passed with size warning. Live RAG 9/9 after tie-break and schema changes, see RAG_EVALUATION.
- Phase 9 — interview.py, Studio.tsx and test_interview.py. 26 pytest passed, 2 targeted rerun passed after section fallback. npm.cmd test 1 and build passed. python -X utf8 -m scripts.studio live passed, one question, off-topic answer scored zero, reloaded report matched. Initial model omitted education and repeated a word in feedback. Review profiles manually.
- Phase 10 — github.py, server.py, workbench.py and Workbench.tsx. python -m pytest backend/tests/test_github.py -q passed 6. python -m scripts.github_live fetched public tree and README at 7fd1a60 via stdio. AI file interpretations NOT_RUN. Frontend test and build passed.
- Phase 11 — interview.py performance endpoint and lazy Performance.tsx. pytest backend/tests/test_interview.py 2 passed incl trend and missed topic. npm test 1 passed, lint warnings only, build passed.
- Phase 12 — auth.py and test_auth.py. pytest 33 passed including account creation, logout, isolation and denied access. Frontend built. pip_audit --local flagged pip, orjson and chromadb, npm audit clean. Local only.

## Independent verification · Windows 64-bit · 2026-12-16

Commands below use .venv/Scripts/python.exe as python. Tests use isolated SQLite and Chroma directories. The live model is qwen3:4b and embeddings use nomic-embed-text:latest on local Ollama 0.40.22.

| Command or check | Observed result |
|---|---|
| python -m pip check | PASSED after installing the lock and updating venv pip to 26.3.1 |
| python -m ruff check backend and python -m ruff format --check backend | PASSED 27 files |
| python -m pytest backend --cov=backend -q --tb=short | PASSED 47/47, 0 failed or skipped, 18.06 s. 85% statement coverage excluding tests, 1,133 statements, 172 missed. The MCP server subprocess is outside coverage instrumentation |
| npm.cmd run lint from frontend | PASSED with 19 CSS specificity warnings and 23 style suggestions |
| npm.cmd test from frontend | PASSED 1/1 Vitest and React Testing Library test, no failures or skips |
| npm.cmd run build from frontend | PASSED TypeScript and Vite. 625.93 kB main bundle, 192.52 kB gzip. Vite warned about chunk size |
| python -m scripts.live | PASSED local mode outputs. See phase 2 for measured times. These single samples are not relative performance estimates |
| python -X utf8 -m scripts.evaluate | PASSED nine reviewed questions on final development set. Earlier failures in RAG_EVALUATION |
| python -X utf8 -m scripts.studio | PASSED synthetic field extraction, one-question interview, evaluation and stored report. Some extracted categories were initially empty |
| python -m scripts.github_live | PASSED read-only public metadata, tree and README through MCP |
| LIVE_OLLAMA=1 npm.cmd run e2e from frontend | Initial 2/2 passed in Edge. Expanded run 2 passed, 1 failed with no skips. Theme, mobile navigation and live interview through saved report passed. Chat waited 120s while the isolated installation was running. See rerun below |
| python -m pip_audit --local --progress-spinner off | FAILED unresolved advisories in two packages. npm.cmd --prefix frontend audit PASSED. See SECURITY |
| Clean Windows project copy under ignored .local | PASSED py -3.12 -m venv .venv, dry-run and wheel installation from requirements.txt, pip check, npm.cmd --prefix frontend ci, frontend production build, 45/45 pytest in copied snapshot and compiled root plus /api/health via TestClient. Used independent source copy, venv, database and node_modules with normal system download caches. Two later boundary tests are included in the 47-test working tree run |
| Docker CLI | BLOCKED missing executable |
| GitHub Actions, Linux, macOS, hosted provider, optional HTTP MCP, Brave and weather | NOT_RUN. No cloud credentials used |

Deterministic tests mock model output and network failures, exercise actual SQLite, extraction libraries, Chroma and stdio MCP, and check invalid accounts, origins, request limits, cross-user access and Markdown safety. Live workflows above used synthetic content. The browser tests launch Vite and Uvicorn with an isolated store. Automated scores are approximate. No broad security or reliability guarantee is implied.
- Phase 13 — Working tree Ruff passed, pytest 47/47 passed and 85% coverage. Vitest 1 passed and Vite built. Browser interview, theme and mobile passed. Standalone npm.cmd run e2e -- --grep 'live local chat' with LIVE_OLLAMA=1 passed in 51.5 seconds after timeout, including cancellation and restored file selection. See TEST_REPORT for commands and audit failures.

### Packaging
The Windows PowerShell parser reported zero syntax problems for scripts/setup.ps1. PyYAML read docker-compose.yml and .github/workflows/check.yml. Static parsing does not verify either environment. The compiled app was launched with Uvicorn on 127.0.0.1:8000. GET / returned 200 and GET /api/health returned ok. The isolated installation and full working tree are distinct. The isolated copy retains its own venv under .local as required by the environment preservation rule.

scripts.evaluate now checks all labels and excerpt membership and returns nonzero on a failed case. Its exit-code addition was linted after the live run. Reported results are based on the observed outputs and manual review.
- Phase 14 — README, CONTRIBUTING, proposed LICENSE, Docker, CI and scripts prepared. Fresh Windows environment and static root passed. Running app /api/ready identified both installed models and ready=true. Docker BLOCKED, CI NOT_RUN. scripts.tools_live calculator event, correct product and done observed.

## Final regression and release assessment

After 04ba054 the optional python -m scripts.tools_live run observed a calculator event and product 3927, then an HTTP 503 timeout on the local complexity question. Public README retrieval and analysis succeeded with a validated line 1 reference. The combined script failed its coding assertion. Local Fast coding now uses native schema output, with SDK chat retained for Deep and hosted requests. After restarting Uvicorn, an independent HTTP POST /api/code with the identical Python sum task returned exactly O(n). The combined live script has not been rerun end-to-end since the change.

Final python -m pytest backend --cov=backend -q --tb=short PASSED 47/47 in 16.31s, no skipped or failed tests. 85% coverage with 1,138 statements and 172 missed. Ruff check and format --check backend scripts PASSED 32 files. The running server returned ready=true with both configured models. The three Edge scenarios all passed across separate runs. A single uninterrupted green run of the expanded suite remains unverified.

**Local development evaluation is supported. Full release readiness is withheld.** Resolve or assess open advisories, evaluate unseen document sets, test transport and provider variants and verify packaging on target platforms. The repository is local only. Confirm license ownership and dependency distribution terms before publishing.

## Follow-up verification from de08678
On 16 December the first five-script pass ran sequentially under .venv/Scripts/python.exe with PYTHONUTF8=1. scripts.live PASSED (Fast 14.875 s, Deep 7.125 s), scripts.github_live PASSED, scripts.studio PASSED and scripts.evaluate PASSED 9/9. scripts.tools_live FAILED before a calculator event after 180 s. Coding and repository checks succeeded within that script. scripts.transports_live PASSED loopback HTTP discovery, permission restriction, text_metrics and Open-Meteo weather on public sample coordinates. npm audit PASSED with zero findings. pip-audit FAILED with the same nine rows. See SECURITY for disposition. pytest backend/tests/test_agent.py backend/tests/test_rag.py -q PASSED 20/20, pytest backend/tests/test_github.py backend/tests/test_regressions.py -q PASSED 21/21. npx.cmd tsc --noEmit and Biome error-level checks passed.

### Recovered milestone
Yesterday's post-fix scripts.tools_live returned 0 with actual tool result, code and README analysis. scripts.repository_live verified excerpts from both index.html and styles.css of octocat/Spoon-Knife at d0dd1f61b33d64e29d8bc1372a94ef6a2fee76a9. npm.cmd run e2e with LIVE_OLLAMA=1 passed 3/3 before expansion. Python tests passed 55/55 (87% excluding tests), Vitest passed 4/4, lint had CSS warnings and Vite a chunk-size warning. See subsequent entries for final checks.

## 17 December · recovered code

Seven sequential processes using the project Python and isolated synthetic stores all exited 0. Elapsed wall times include startup. live 63 s (Fast first token 33.89 s, total 34.125 s, Deep total 10.875 s), tools_live 56 s (calculator, complexity, public README), github_live 8 s, transports_live 7 s (stdio is separately covered by github_live, HTTP and real weather here), repository_live 64 s (two public files), studio 105 s and evaluate 102 s (9/9). No competing test generations. These are observations on this laptop, not performance guarantees.

### Tool investigation

The original 180 s failure occurred before any calculator event. The agent waits for the full SDK step before dispatching calls. There was no tool subprocess, arithmetic or network result pending at the observed boundary. A single short turn and four built-ins still timed out in the earlier sequential run. No provider token trace or CPU sample survived to distinguish reasoning, model load and generation latency. Concurrent jobs and long history were unnecessary to reproduce the symptom. No claim of a unique Ollama internal cause.

Local Fast Qwen3 uses one constrained action per native JSON response with thinking disabled, temperature zero and 950 predicted tokens. Ordinary SDK chat still streams. History is limited to ten complete turns and 6,000 serialized characters. One process-local semaphore serializes requests. Multiple server processes can still compete. The 180 s provider timeout was unchanged. A tool execution has 30 s and there are four model steps including finalization. Streams can be cancelled and failed turns are discarded. Wall time may exceed one provider timeout across steps or while queued.

The new chain test first failed in 17 s wall time. One calculator call was followed by an invented product of 84. Generic extraction instructions conflicted with following the user. Agent decisions now distinguish the current request from prior results and untrusted tool data, include tool descriptions and direct each arithmetic step to the calculator. Second run exited 0 in 33 s, request 29.31 s. Two persisted, ID-paired calls evaluated 16 + 7 to 23 then 23 * 4 to 92. Strengthened tools_live passed again in 31 s with persisted result 3927, complexity and public README. These samples cannot guarantee model compliance. Keep unrelated workloads idle, turn off unused tools and use Settings for an already installed alternative tool-capable local model. Other families use SDK fragments and require new verification.

### Backend rerun

Python 3.12.7, pip check clean. Ruff lint and formatting passed for 36 backend and script files. pytest backend --cov=backend -q --tb=short passed 59/59 in 20.13 s, 1,278 statements, 166 missed, 87% coverage. Includes cancellation during a pending decision, invalid model references, changed dimensions and chunk configuration, altered page metadata, owner checks on document search, re-index, reports, listings and preferences. The stdio server runs in a child process and appears as 0% in parent coverage. Real transport checks are separate. Original RAG post-fix rerun passed 9/9.

### Frontend rerun

npm.cmd run lint exited 0 with 19 warnings and 25 informational messages. TypeScript passed. Vitest passed 5/5 across three files including mocked repository reinspection, stream decoding and Markdown safety. Vite built successfully with a 629.65 kB main JS chunk warning (193.51 kB gzip). Biome format initially flagged two edited files. After formatting, all 14 files passed.

First combined LIVE_OLLAMA=1 Edge run passed 3/5 in 6.6 minutes. Navigation, live chat with citations and cancellation, and interview report passed. The controlled MCP checkbox reverted during save. Integration controls now show pending values and disable conflicting edits until persistence resolves. Profile extraction succeeded in SQLite and the browser snapshot contained the Python skills value. The exact label locator timed out after 195 s. The test now uses exact accessible textbox role and name and retains both value assertions. MCP also asserts both checked states.

Second combined Edge run 4/5 (3.7 minutes). MCP discovery, disable and edited resume persistence both passed. The initial Fast arithmetic turn remained at Preparing response after 120 s. Two direct SDK probes using the same tutor system message with temperature zero and a separate /no_think line gave correct one-character answers after 322 and 291 delta events (53.407 and 43.64 s). That indicates substantial generation before visible output. No private reasoning was recorded. The direct short SDK smoke passed Fast 9.75 s, Deep 6.64 s. Unconstrained native think=false failed both exact outputs (360 and 161 events). A first native schema produced one exact answer out of two. With explicit format instructions, both passed in 2.812 and 1.859 s, ten events each. Ordinary local Fast Qwen3 chat now incrementally decodes only the answer field. SDK mode remains available for replay of tool histories, Deep and other providers. No timeout was extended.

### Final local checks after streaming changes

LIVE_OLLAMA=1 npm.cmd run e2e exited 0 on the third full one-worker run. All five Edge cases passed together in 1.9 minutes with an isolated API. Navigation and persistence 3.8 s, live chat, reload, cited Q&A and Stop 15.8 s, interview and report 1.0 min, MCP discovery and disable 3.2 s, resume correction and reload 24.6 s. This result is from one execution. No skipped cases.

Full backend repeat on Python 3.12.7 passed 64/64 in 19.29 s. Statement coverage 87% (1,321 statements, 174 missed). Fast stream tests cover partial Unicode and escaped JSON, cancellation and gate release, truncation, length limits and malformed completion. Ruff check and format --check passed across 36 files. pip check passed. PowerShell parser reported no setup errors. Static YAML checks read Compose and CI, checked loopback and volume mappings and the Ubuntu runner. No Docker engine or hosted CI execution.

Final affected-script rerun, sequential. scripts.live exited 0 in 25 s. Short SDK Fast 9.375 s and Deep 6.703 s. The new native phrase produced 9 chunks, first at 2.563 s, total 4.329 s. scripts.chain_live passed in 22 s with the two correct persisted calls. scripts.tools_live passed in 25 s including persisted 3927, O(n) and the public README line 1.

### Clean Windows archive

A fresh git archive of 7d6e236 passed on Windows. py -3.12 -m venv .venv created Python 3.12.7 with pip 24.2. Wheel-only dry resolution and install succeeded, pip became 26.3.1, pip check passed. Imports confirmed ChromaDB 1.5.9, OpenAI 2.54.0, NumPy 2.5.5 and FastAPI 0.168.1. npm.cmd ci reported zero vulnerabilities. Build, 5/5 Vitest, 64/64 pytest and compiled root, health and readiness checks passed. Two separate loopback Uvicorn processes shared only an isolated synthetic store. The first generated a chat and indexed a policy. The second restored the answer and retrieved the policy, then confirmed search returned 404 after deletion.

The nested archive generated a 53.48 kB stylesheet compared with 13.02 kB in the checkout. Inspection showed hundreds of additional utility classes. Scoped Tailwind discovery to application source and index.html. Enabled Biome's Tailwind parser after it rejected the new directives. Lint passed with the existing warnings and 15 files passed formatting. The final verification follows.

### Final independent archive · 2ec2877

A second git archive of the complete application source went into a new ignored folder with no copied venv, node_modules, .env or application data. Python 3.12.7 with a new py -3.12 -m venv .venv, wheel-only dry run and install, pip 26.3.1, pip check and the same four version imports passed. npm.cmd ci reported zero vulnerabilities. Production build, Vitest, lint, compiled UI and health and model readiness passed. pytest backend -q passed 64/64 in 10.56 s. The 13.02 kB CSS matched checkout SHA-256 43FCDF5709828E03C25AE21DD3FA4491D6AECB55E27C24F68FB1940792BF1A6C.

One fresh LIVE_OLLAMA=1 Edge execution from this archive passed 5/5 together in 2.5 minutes. Navigation 4.0 s, chat and evidence 27.7 s, interview and report 1.3 minutes, MCP 3.2 s, resume review 31.7 s. No skips. This separately confirms the combined 1.9-minute workspace run. Only documentation changed after this source checkpoint.
