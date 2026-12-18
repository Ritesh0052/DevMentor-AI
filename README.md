# DevMentor AI

**2.0 branch · Stage 3.1 accepted for personal local use.** The owner accepted Stages 1, 2, 3 and 3.1 with [documented limitations](docs/V2_ROADMAP.md#document-intelligence-improvement-backlog). Technical Mentor remains the default. Document Intelligence generates cited explanations, section summaries, comparisons and study material. For a PDF uploaded before 3.1 use the library's original-file chooser to refresh the layout. Do not delete the old upload. See the [Stage 3.1 checklist](docs/V2_TEST_REPORT.md#stage-31-manual-checks), [evaluation](docs/RAG_EVALUATION.md) and [security limitations](docs/SECURITY.md). Online generation can share all eligible passages of a short document after consent. Embeddings stay local.

## Historical v1 guide

Your AI-powered developer mentor and personal interview coach.

Practice technical interviews, inspect code and ask questions about your own documents. The default configuration runs on one machine with Ollama. This is a local development build. See [release assessment](docs/RELEASE_REPORT.md), [verification](docs/TEST_REPORT.md) and [security](docs/SECURITY.md) before using sensitive material.

## What you can do

- Stream Markdown chat, stop or regenerate responses, copy examples, export Markdown and restore sessions.
- Index PDF, TXT, DOCX and Markdown. Select files to get extractive answers with validated excerpts.
- Review resume fields and run adaptive technical, project, HR or role-specific interviews. Compare scores and review weak topics.
- Analyze pasted code or source files without running them. Browse a public GitHub tree and review up to three files together at a pinned commit through MCP.
- Opt into read-only tools, a hosted provider, local accounts or dark mode.

## Architecture

```mermaid
flowchart LR
  React[React + TypeScript] -->|JSON and SSE| API[FastAPI]
  API --> SQLite
  API --> Agent --> MCP
  Agent --> Ollama
  API --> Studio --> Ollama
  API --> RAG --> Chroma
  RAG --> Ollama
  MCP --> GitHub
```

```mermaid
flowchart LR
  Upload --> Extract --> Chunk --> Embed --> Index
  Question --> Search --> Rank --> Select --> Validate
  Validate --> Excerpts
  Validate --> Abstain
```

Python 3.12, FastAPI, Pydantic, OpenAI SDK, HTTPX, SQLite, ChromaDB, PyMuPDF, python-docx and the MCP SDK power the backend. The React client uses Vite, Tailwind, React Router, Markdown, Highlight.js and Recharts. See [component design](docs/ARCHITECTURE.md).

## Repository layout

```text
backend/            FastAPI routes, SQLite store, providers, RAG, agent, MCP and interviews
  tests/            Deterministic service, security and regression tests
frontend/src/       Screens, shared components, API client and styles
frontend/tests/     Playwright workflows
scripts/            Setup scripts and opt-in integration checks
evaluation/harbor/  Separate synthetic retrieval benchmark
sample_documents/   Fictional DevCore policies
sample_resumes/     Synthetic student profile
docs/               Specification, architecture, recovery and test evidence
.github/workflows/  CI definition
```

## Run on Windows

Use a trusted checkout or extracted archive. Run commands in the repository root. Prerequisites are 64-bit Python 3.12, Node 24 with npm, Git for development and Ollama. Check existing models first. In this workspace the virtual environment and npm dependencies are already installed.

```powershell
py -3.12 -V
node -v
npm.cmd -v
ollama list
```

If Ollama is stopped, start the desktop app or run `ollama serve` in a separate terminal. Only pull missing models.

```powershell
ollama pull qwen3:4b
ollama pull nomic-embed-text:latest
```

For a new checkout, use `.\scripts\setup.ps1` if permitted or run these commands directly. No activation or execution policy change is required.

```powershell
if (!(Test-Path .venv)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --dry-run --only-binary=:all: -r backend/requirements.txt
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r backend/requirements.txt
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix frontend install
```

Build and run with one local server. Open [DevMentor](http://127.0.0.1:8000). Restart FastAPI after the first build so it discovers the compiled assets.

```powershell
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

For development keep the API running and use a second shell for `npm.cmd --prefix frontend run dev`. Open [Vite](http://127.0.0.1:5173). The development server proxies /api to port 8000. Stop servers with Ctrl+C.

## Linux and macOS

With Python 3.12, Node 24, npm and Ollama installed, check models as above. These are intended cross-platform commands. Review the test report for actual platform coverage.

```sh
sh scripts/setup.sh
npm --prefix frontend run build
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
# Optional second terminal
npm --prefix frontend run dev
```

## Configuration

No environment file is required. For overrides, copy .env.example to .env only if absent. Keep it private and restart the backend. Saved preferences take precedence over defaults, so change existing profiles in Settings as well.

| Variable | Meaning |
|---|---|
| DM_LOCAL_URL | Ollama base ending in /v1. Defaults to http://localhost:11434/v1. Native structured generation uses /api/chat on the same host. |
| DM_CHAT, DM_EMBED | Initial chat and embedding model tags. Re-index documents after changing embedding model or replacing weights. |
| DM_UPLOAD_BYTES, DM_EMBED_TIMEOUT | File limit 5,000,000 bytes (can be lowered), local embedding timeout 60 seconds. |
| DM_CHUNK, DM_OVERLAP | Target characters and overlap for splitting, default 950 and 100. Set retrieval K in Settings. |
| DM_TIMEOUT | Model timeout in seconds, default 180. Timing depends on model load and CPU. |
| DM_DATA | SQLite and vector directory. Defaults to data under the working directory. Keep outside tracked source. |
| DM_AUTH | Set true to require a separate local account. The original local profile remains separate. Registration is open on this instance. |
| DM_HOSTED_URL, DM_KEY | Optional HTTPS OpenAI-compatible endpoint and server key. Select Hosted and enter a compatible chat model in Settings. All accounts share this key. Messages, excerpts and interview data can leave your computer. Embeddings use Ollama. |
| DM_SEARCH_KEY | Optional Brave Search subscription key. Enable local tools and external queries for search. |
| DM_MCP_URL | Optional trusted streamable HTTP endpoint of form http://127.0.0.1:PORT/mcp. Only text_metrics is allowed remotely. |

Ordinary local Fast Qwen3 chat streams a schema-constrained answer from Ollama. SDK chat handles Deep mode, other models and replay of SDK tool history, keeping the Qwen3 reasoning parser enabled. Deep mode requires a local qwen3 tag. Local extraction, Fast coding and Fast Qwen3 tool selection use native schema requests. Tool-enabled responses are buffered while calls are validated. Model behavior varies. No automatic cloud fallback.

## Try it

1. Ask for a Python binary search explanation. Reload the conversation and copy a code block.
2. Upload sample_documents/devcore.md in Document Intelligence, select it, and ask how many sick leaves are available. Try an absent benefit next.
3. In Interview studio upload sample_resumes/student.md, review the fields, then save and select. Start with one question. Open Performance after submitting an answer.
4. Enable MCP and external queries in Integrations to inspect a public repository. Use the README or a short source file. Code interpretations and interview assessments require review.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ruff check backend scripts
.\.venv\Scripts\python.exe -m ruff format --check backend scripts
.\.venv\Scripts\python.exe -m pytest backend --cov=backend -q
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run e2e
```

Free ports 5173 and 18080 before Playwright. Windows uses installed Edge. On Linux install Chromium from frontend with `npx playwright install chromium`. To include live local scenarios set `$env:LIVE_OLLAMA='1'` in that shell. Synthetic smoke commands are `.\.venv\Scripts\python.exe -m scripts.live`, then replace scripts.live with scripts.evaluate, scripts.studio or scripts.github_live. For tool selection, coding and a public README analysis, use scripts.tools_live. Also run scripts.chain_live, scripts.holdout, scripts.repository_live and scripts.transports_live one at a time. GitHub and the Open-Meteo transport check need internet. Live tests create isolated stores under .local. See [evaluation](docs/RAG_EVALUATION.md).

## Docker

```sh
docker compose up --build
```

Open [localhost](http://127.0.0.1:8000). The single image serves compiled React and FastAPI. Compose maps only loopback port 8000 and uses the mentor-data volume. The container needs host Ollama reachable through host.docker.internal. A loopback-only Ollama listener may prevent that. Prefer native startup in that case. Check /api/ready. Use `docker compose down` to stop while retaining the named volume. Docker execution is blocked on the verification host.

## Documentation and limitations

[API](docs/API_REFERENCE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Feature status](docs/FEATURE_MATRIX.md) · [Progress](docs/PROGRESS.md) · [Contributing](CONTRIBUTING.md)

Local use only. Storage is unencrypted. Use trusted models and synthetic files first. No OCR, execution sandbox, remote account service or private GitHub token support. Grounding reduces unsupported answers but cannot ensure relevance. Practice scores are approximate. External services and non-Windows platforms have verification gaps. Review dependency advisories before distribution.

Proposed MIT license in [LICENSE](LICENSE). Confirm ownership and third-party licensing before redistribution. In particular, the installed PyMuPDF package lists AGPL 3.0 or an Artifex commercial license.
