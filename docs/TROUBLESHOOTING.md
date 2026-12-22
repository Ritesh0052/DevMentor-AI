# Diagnostics
Use npm.cmd in PowerShell and call .venv/Scripts/python.exe directly. Run ollama list in the host shell if a sandbox blocks localhost.

- Check /api/health first, then /api/ready. If the page is missing, run the frontend build from README and restart FastAPI. For Vite use the exact port 5173 and backend 8000.
- If py resolves to another version, confirm py -0p and 64-bit 3.12. Never point pip to the base interpreter. Use -X utf8 for synthetic console scripts if Windows rejects Unicode.
- If no tokens arrive, check Ollama, available RAM and model tags. Close unrelated heavy workloads and try a shorter question in Fast mode. Structured calls and enabled tools buffer responses. Provider timeout defaults to 180 seconds. Verify history before retry.
- If embedding tags, dimensions, chunk size or overlap change, select the desired embedding model then re-index every affected document. Replace image-only PDFs with OCR text. Missing information should result in abstention. Use more specific questions and compare cited lines.
- If an interview cannot advance, reload to get the latest revision. Deleting a resume detaches it from sessions, preserving earlier questions and grades. A failed grade or question leaves the last saved state unchanged.
- Enable MCP, then refresh Integrations. Run from the repository root so the child interpreter can import backend.server. Disable a broken optional HTTP connection by clearing DM_MCP_URL and restarting. GitHub also needs external queries, public visibility, accessible API and remaining quota.
- Authentication changes require restart. Local and authenticated profiles are separate. Clear expired cookies by signing in again. Free ports 5173 and 18080 for Playwright. It uses an isolated API and data directory.
- Docker needs a reachable host Ollama endpoint. Test native setup first. Avoid exposing Ollama publicly to work around networking.

## V2 local candidate

- Start at the [Windows guide](../README.md#start-on-windows). If py is missing, use a full path to a 64-bit Python 3.12 interpreter. If wheel resolution fails, check the interpreter, package index access and available disk space. Avoid global installs and forced dependency upgrades.
- Use npm.cmd with Node 24. If npm ci reports a lock mismatch, restore matching manifests from a verified revision in a separate checkout. Build before starting FastAPI and restart after changes. A missing index page usually means frontend/dist was absent on startup.
- If port 8000 is occupied, stop your own previous instance before starting another. Use the same loopback origin for the browser and API. Do not relax host checks.
- A blank library can mean a different account, working directory or DM_DATA. Stop and check those before attempting recovery. Back up the complete directory with the process stopped. Keep SQLite and vectors together.
- For offline models check Ollama is running locally and compare `ollama list` with Settings. Document operations need the exact local embedding model even when Groq is selected. Never switch embedding tags to repair an existing index without a backup.
- For unavailable cloud calls verify backend key configuration privately, consent and quota. Retry only when appropriate. An unavailable evaluation stays unscored. Avoid posting prompts and credentials in logs.
