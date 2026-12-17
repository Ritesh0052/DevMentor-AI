# Windows release assessment · 17 December 2026

## Scope and decision

Recovered the uncommitted work following 3b13806. The interruption was between the frontend build and the expanded five-case browser run. The [feature matrix](FEATURE_MATRIX.md) maps the original requirements to source, checks and limits. Earlier checkpoints in [test history](TEST_REPORT.md) describe older builds.

| Target | Decision |
|---|---|
| Personal local use | Suitable for supervised Windows loopback practice with trusted input and source review. |
| GitHub distribution for local use | Candidate for local evaluation. Hold publication pending dependency and license review and external verification. No push or remote created. |
| Authenticated multi-user deployment | Withheld. Local account tests cover authorization, but registration is open, provider keys are shared and files are plaintext. |
| Public production | Withheld. No public hardening, upstream fixes or independent hostile-input review. |

## What is included

- Streaming chat, history, bounded context, stop and regeneration, Fast and Deep chat, settings and local profiles.
- Document upload, progress, search, replacement, deletion and extractive Q&A. See [retrieval measurements](RAG_EVALUATION.md) for mistakes as well as passing checks.
- Editable resume profiles, adaptive interview state, rubric scoring, feedback and performance history.
- Permission-gated tool loop, packaged stdio and optional loopback HTTP MCP, public commit-pinned file inspection and code assistance. Files and generated code are never executed.
- React UI, local setup scripts, dependency locks, examples, proposed license, API documentation, Compose and CI definitions.

## Verification evidence

| Area | Observed outcome |
|---|---|
| Python | 64/64 passed, 87% statement coverage. pip check, Ruff lint and formatting passed. |
| Frontend | Vitest 5/5, TypeScript, formatting and production build passed. Lint exited 0 with 19 warnings. Main bundle 629.65 kB minified. |
| Live Edge | 3/5 initially, then 4/5, then **5/5 together** in 1.9 minutes. The final clean archive independently passed **5/5 in 2.5 minutes**. No changes to timeouts. |
| Chat and tools | Local Fast and Deep passed. The Fast stream returned a phrase in nine increments. Calculator, dependent calls, coding complexity, real weather, stdio and loopback HTTP MCP, public GitHub tree, README and two-file review passed. |
| RAG | Original 9/9. Fresh synthetic first run 6/10 with one misleading partial conflict answer and three false abstentions. Post-fix 10/10 and 12/12 valid citations. |
| Interview | Live sample profile, editing, question, grade, saved report and chart passed. Grading quality remains model-dependent. |
| Dependencies | npm audit zero. pip-audit failed with nine rows across eight IDs affecting ChromaDB 1.5.9 and orjson 3.13.0. Embedded-only restrictions and owner checks reduce exposure. No patched release identified. |

The [run history](TEST_REPORT.md) includes failure details and timings. Fixes addressed premature tool finalization, over-aggressive evidence rejection, unreported numeric conflicts, source metadata verification, stale repository findings, an asynchronous permission toggle and slow Fast chat. An exact-role selector fixed the resume test. The old 180-second tool stall preceded dispatch. Provider-internal causation remains uncertain.

## Remaining limits

No blanket verification of model accuracy across every subject, interview type, code task or provider. Resume extraction is bounded to 14,000 characters. Larger supporting documents use the library separately. Repository questions inspect a limited selection, with up to six recent questions shown for that selection. Each request uses fresh selected evidence. There is no full-project analysis or durable repository conversation. Fast tool decisions and evidence validation buffer output. Plaintext history can retain excerpts after source deletion. No long-running load, crash-recovery, full accessibility or hostile parser certification. See [security review](SECURITY.md) before sharing or using private data.

## Windows packaging and recovery

**Final source 2ec2877 passed a fresh Windows installation.** Wheel-only resolution, install, pip check, core imports, npm ci, lint, TypeScript build, Vitest, 64 Python tests, compiled UI, health, model readiness and all five live browser workflows passed. The stylesheet matched the checkout byte for byte. The clean Windows build of 7d6e236 passed separate-process Uvicorn testing. A new process recovered a live model answer and a searchable vector index. Removal made the document unavailable. The release check exercises the PowerShell commands directly, without activation or policy changes. The setup script was parsed separately. The [README](../README.md) includes folder layout, architecture diagrams, technology versions, prerequisites, installation and configuration. The [API reference](API_REFERENCE.md) and [troubleshooting guide](TROUBLESHOOTING.md) cover local operation.

### Local history

| Commit | Milestone |
|---|---|
| 2ec2877 | Restrict Tailwind discovery after the first clean archive produced excess CSS |
| 7d6e236 | Constrained Fast streaming, integration state, profile test, repository revision reset, packaging and UI verification |
| 0fbf72a | Dependent tools, source validation, isolation tests and independent evaluation |
| 0898f63 | Recovered native decisions, MCP status, interview persistence and multi-file review |
| 3b13806 | Embedded vector storage and failed indexing cleanup |
| de08678 | Earlier Fast coding fix |

Run `git log -7 --oneline` for the current documentation checkpoint. Review dependency patches, larger blind document evaluations and long-session memory use before expanding support. The working repository remains local.

## Start the existing Windows checkout

From the repository root with Ollama running and both models installed, run the following in PowerShell. Use [README](../README.md) for a fresh environment.

```powershell
ollama list
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [the app](http://127.0.0.1:8000) and [check model readiness](http://127.0.0.1:8000/api/ready). Use one server worker. Ctrl+C stops it.

## Repeat local verification

Run from the root. Reserve ports 18080 and 5173 for Playwright. Use synthetic data and a local model configuration. The public GitHub and weather probes require internet. Run one process at a time. Check each exit code, including the expected open Python audit findings.

```powershell
$env:PYTHONUTF8 = '1'
$py = '.\.venv\Scripts\python.exe'
& $py -m pip check
& $py -m ruff check backend scripts
& $py -m ruff format --check backend scripts
& $py -m pytest backend --cov=backend -q --tb=short
& $py -m pip_audit --local
npm.cmd --prefix frontend audit
foreach ($name in 'live','tools_live','chain_live','github_live','transports_live','repository_live','studio','evaluate','holdout') {
    & $py -m "scripts.$name"
    if ($LASTEXITCODE) { throw "Failed $name" }
}
Set-Location frontend
npm.cmd run lint
npx.cmd tsc --noEmit
npm.cmd test
npm.cmd run build
$env:LIVE_OLLAMA='1'
npm.cmd run e2e
```

## External checks still required

- **Docker BLOCKED**. Docker is unavailable here. On a Docker host with a safely reachable Ollama, free port 8000. Run `docker compose config`, `docker compose build`, `docker compose up -d`, `docker compose ps`, then `curl -fsS http://127.0.0.1:8000/api/health` and `curl -fsS http://127.0.0.1:8000/api/ready`. Require ready=true. Upload the synthetic policy, ask about sick leave, run `docker compose restart mentor` and verify the chat, document and search persist. Inspect `docker compose logs mentor` locally. Stop with `docker compose down`. Never expose Ollama publicly to reach the container.
- **Linux and macOS NOT_RUN**. On each clean host with Python 3.12, Node 24 and both Ollama models, run the following from the root. Verify the built app separately using README startup and the same health and readiness checks.

```sh
sh scripts/setup.sh
.venv/bin/python -m pip check
.venv/bin/python -m ruff check backend scripts
.venv/bin/python -m ruff format --check backend scripts
.venv/bin/python -m pytest backend --cov=backend -q
cd frontend
npm run lint
npm test
npm run build
npx playwright install chromium
LIVE_OLLAMA=1 npm run e2e
```

- **GitHub Actions NOT_RUN**. Only after separate publication approval, inspect the Verify workflow for an authorized push or pull request in Actions. Confirm the tested SHA and every step in the Ubuntu tests job, including Chromium. Live inference tests require a separate host. No remote work is part of this verification.
- **Hosted inference and Brave NOT_RUN**. With authorized test credentials in a private environment, configure DM_HOSTED_URL, DM_KEY and optionally DM_SEARCH_KEY, then restart the API in an isolated DM_DATA directory. In Settings select Hosted, enter the supported model and leave Deep off. Confirm the transmission warning, send a synthetic greeting, test structured extraction on the sample resume, then verify a rejected key produces an error without local fallback. Return to Local. Enable local tools and external queries, request a Brave documentation search, check actual tool events and links, then disable external access and confirm the tool disappears. Remove test credentials and restart. Provider calls may cost money.
- **Licensing and dependencies**. Confirm ownership of the proposed MIT text and resolve PyMuPDF distribution terms. Recheck all eight Python advisories, rerun resolver, tests and audits against candidate patches and obtain security review before wider use.
