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
