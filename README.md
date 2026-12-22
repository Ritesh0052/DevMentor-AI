# DevMentor AI

A local AI learning and interview practice application for students and developers. Work through a technical question, check an explanation against your notes, then turn earlier practice into a study plan.

**Experimental software for trusted local use.** ChromaDB 1.5.9 and orjson 3.13.0 have [eight unresolved advisories](docs/KNOWN_DEPENDENCY_ADVISORIES.md). Read [security guidance](SECURITY.md) before installing. Bind to `127.0.0.1`, keep embedded Chroma local and open only trusted files. Authentication defaults to off. Other local processes may access plaintext records. Shared hosting, public deployment and binary or container distribution are unsupported.

![Technical Mentor welcome screen with chat history, quick actions and model controls](docs/assets/chat.png)

## Five workspaces

| Workspace | What you can do |
| --- | --- |
| Technical Mentor | Stream answers, reopen conversations, attach code, switch Fast and Advanced Groq models or select local Ollama. |
| Document Intelligence | Index PDF, DOCX, Markdown and text with local embeddings. Ask, summarize, compare or generate study questions. Open a citation to check its passage. |
| Interview Studio | Practice technical, resume, job description and behavioral questions. Choose structured or exploratory assessment where available. Pause and resume sessions. Practice gives feedback along the way. Simulation defers it until completion. |
| GitHub Project Interviewer | Inspect a bounded read-only sample from the default branch of a public repository. Discuss the sampled code without executing it. |
| Performance Analytics | Review score availability, trends and separate historical results. Use the personalized study planner to choose the next exercise. |

<details>
<summary>Explore the other four screens</summary>

![Document Intelligence showing the passage behind a citation](docs/assets/library.png)
![Light theme interview setup and history](docs/assets/studio.png)
![GitHub public repository sample and read-only limits](docs/assets/repo.png)
![Analytics for a synthetic practice session](docs/assets/performance.png)

</details>

Screenshots show the actual interface with synthetic examples and scripted service responses. A fresh installation has no personal records.

## Start on Windows

Use 64-bit Python 3.12, Node.js 24 with npm, Git and a current browser. The Windows verification environment used Python 3.12.7, Node 24.12.0, npm 11.6.2, Git 2.55.0 and Edge. Git is optional for an extracted ZIP. Use a short writable directory and a separate working copy for each installation. Start PowerShell in the repository root.

```powershell
py -3.12 -m venv .venv
.\scripts\setup.ps1
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd --prefix frontend run build
```

If the Python launcher is absent, use the full path to your 64-bit Python 3.12 executable with `-m venv .venv`. Setup checks Python, resolves and installs the pinned wheels, runs pip check and uses npm ci. Use a fresh directory because npm ci replaces node_modules. If local script execution is restricted, run these commands individually after creating the virtual environment, then copy the template if needed and build as above.

```powershell
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r backend/requirements.txt
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix frontend ci
```

### Choose a provider before inference

There are no required keys for offline startup. Review [the template](.env.example) locally. Keep .env private. Environment variables take precedence. Check inherited DM_DATA and provider settings before startup so a new copy cannot reuse another installation.

- **Local generation** — install [Ollama](https://ollama.com/download), start its local service, set `DM_PROVIDER=local` before first use and select the installed model in Settings. The default generation model is `qwen3:4b`. Model downloads can be large.
- **Document indexing** — both generation modes require local Ollama with [nomic-embed-text](https://ollama.com/library/nomic-embed-text) for document vectors. Leave the embedding model unchanged for existing indexes.
- **Groq** — use your own [Groq account and API key](https://console.groq.com/keys). Set `GROQ_API_KEY` in the backend .env, keep `DM_PROVIDER=groq`, restart and review sharing consent in Settings. Fast uses openai/gpt-oss-20b and Advanced uses openai/gpt-oss-120b. Sessions respect stored preferences. No automatic provider fallback.

Only run the pulls you need. The second command is optional for cloud generation.

```powershell
ollama pull nomic-embed-text
ollama pull qwen3:4b
```

### Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [Technical Mentor](http://127.0.0.1:8000/chat) or check [health](http://127.0.0.1:8000/api/health). Use one worker. Stop with Ctrl+C.

The default `DM_AUTH=false` trusts all local callers under one local profile. Set `DM_AUTH=true` before first use for separate local accounts. Choose **Create local account** on the sign-in screen. Registration is open to local callers. Existing single-user records stay separate. There is no password recovery.

The server creates `data/mentor.sqlite` at startup and `data/vectors/` on first vector use. These hold plaintext settings, extracted text, conversations, sessions, reports and embeddings. Keep this directory private. Stop the server before backing up the entire directory. Never commit it. Choose an empty private DM_DATA directory for a fresh start without deleting existing files.

Linux and macOS have an existing POSIX setup script but were not verified for this candidate. Wheel availability can vary. Review `scripts/setup.sh` before use with Python 3.12 and Node 24. Use `npm --prefix frontend run build` and `.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.

## How it works

```mermaid
flowchart TD
  UI[React + TypeScript + Vite] -->|JSON requests| API[FastAPI and owner checks]
  API -->|SSE chat events| UI
  API --> DB[(SQLite profiles, turns and sessions)]
  API --> Chat[Mentor and tool checks]
  Chat --> MCP[Allowlisted MCP tools]
  MCP --> GH[Public GitHub read-only sample]
  API --> Project[Repository interview context]
  Project --> MCP
  API --> Studio[Question generation and evaluation]
  Studio --> DB
  Chat --> Adapter[Provider adapters]
  Studio --> Adapter
  Adapter --> Groq[Groq with consent]
  Adapter --> Local[Ollama]
  API --> Extract[PyMuPDF and python-docx extraction and chunking]
  Extract --> Embed[Local embedding requests]
  Embed --> Local
  Embed --> Vector[(Embedded ChromaDB)]
  API --> Search[Hybrid retrieval and evidence checks]
  Search --> Vector
  Search --> DB
  Search --> Adapter
  API --> Stats[Analytics and study planning]
  Stats --> DB
```

See [architecture](docs/ARCHITECTURE.md), [API reference](docs/API_REFERENCE.md), [analytics definitions](docs/STAGE_6_ANALYTICS.md) and [feature matrix](docs/FEATURE_MATRIX.md).

## Verify a disposable checkout

Keep real keys and data outside the test copy. Windows browser tests use Edge. Leave LIVE_OLLAMA unset and LIVE_GROQ off. The standard suite uses local fixtures. Run from the repository root.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\ruff.exe check backend scripts
.\.venv\Scripts\ruff.exe format --check backend scripts
.\.venv\Scripts\python.exe -m pytest backend --cov=backend -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run typecheck:browser
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run e2e
npm.cmd --prefix frontend audit
.\.venv\Scripts\python.exe -m pip_audit --local
```

The [Verify workflow](.github/workflows/check.yml) runs application verification, npm audit and Python audit independently. The Python audit has [eight unresolved advisories](docs/KNOWN_DEPENDENCY_ADVISORIES.md). A passing application job leaves the release security gate blocked while those findings remain. See [CI verification and release status](docs/STAGE_7_4_CI_VERIFICATION.md) and the [conditional source-only exception](docs/STAGE_7_3_PUBLIC_SOURCE_READINESS.md).

## Privacy and limitations

Cloud inference can transmit questions, history, code, document excerpts, reviewed profile information, repository samples and interview answers. Read the sharing notice first. Tool opt-ins can send queries externally. The bundled MCP server does not execute repository code. Treat all external text and generated links as untrusted. Use trusted files only.

Models can be wrong and retrieval can miss evidence. Scores are practice estimates. They cannot establish mastery or hiring readiness. Evaluation may be unavailable. Repository analysis covers at most five sampled files. Local performance varies with hardware. Cloud usage limits apply. Public deployment has no approval.

Read [troubleshooting](docs/TROUBLESHOOTING.md), [contribution guidelines](CONTRIBUTING.md) and [security and privacy](docs/SECURITY.md).

## License

Copyright (c) 2026 Ritesh Verma. Owner-controlled material is available under [AGPL-3.0-only](LICENSE). See [licensing and historical MIT rights](docs/LICENSING.md) and [third-party notices](THIRD_PARTY_NOTICES.md). Local use describes support and does not restrict license rights.
