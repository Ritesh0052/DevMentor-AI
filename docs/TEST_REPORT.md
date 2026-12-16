# Verification
Environment PASSED via py -0p, py -3.12, node -v, npm.cmd -v, git --version, ollama list. Docker BLOCKED. CI NOT_RUN.
- Phase 1 — pip install --dry-run and pip check PASSED. First pytest during installation had two missing imports. After installation python -m pytest backend -q passed 4/4 including health and Chroma NumPy round trip. Ruff passed. npm.cmd install found 0 vulnerabilities. See backend/config.py and .env.example.
