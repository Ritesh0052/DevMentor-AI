# Stage 5 verification

## Bounded live API exercise

FastAPI TestClient used isolated synthetic storage, the packaged read-only MCP and real GitHub and Groq services. An invalid lookalike host returned HTTP 400. The only public repository was [pypa/sampleproject](https://github.com/pypa/sampleproject/tree/621e4974ca25ce531773def586ba3ed8e736b3fc) on main at 621e4974ca25ce531773def586ba3ed8e736b3fc.

- Import took about 23 seconds for metadata/tree and five file reads. The description identified a packaging tutorial. README.md supplied a short excerpt. The sample included pyproject.toml, noxfile.py session signatures, tests/test_simple.py with test_add_one and src/sample/simple.py with add_one returning number + 1. The local summary used zero inference calls.
- Groq Fast (openai/gpt-oss-20b), Adaptive Practice, three planned questions. The opening question asked about the role and evidence in noxfile.py in 3.188 seconds. A synthetic answer explained likely automation responsibilities from imports and signatures without claiming successful execution.
- Evaluation and next question took 5.953 seconds including one repair. The estimate was 90/100, with four credited excerpts and no reference answer available. The second question asked about linting, distribution checks and testing. The sampled signatures alone cannot establish design intent.
- Ended early after one answer. Reopened the saved report through the API and checked history, overall score and commit. Two inference operations used three attempts including repair, within the four-case and six-attempt limits. No additional live runs.
- This exercised the API. Technology labels, declarations and excerpt/path limits were subsequently refined and checked offline. No live project browser walkthrough, local-model campaign or grading benchmark.

## Owner smoke test

With public GitHub inspection enabled, reject an invalid host, then analyze https://github.com/pypa/sampleproject. Verify the current revision, partial summary and file names. Check the selected provider notice. Start one Practice question, answer using a visible excerpt, then reopen the report from Project interviews after refresh. Compare the stored revision and feedback. The public default branch may change.

## Automated verification

- Ruff checks and formatting passed for backend and scripts. pip check passed. Full backend suite passed 377 tests in 132.60 s with 91% coverage, including 92% for projects.py.
- Deterministic GitHub and provider fixtures cover URL and metadata validation, import errors and file limits, credential and directive exclusions, preview ownership, session isolation, evidence propagation and report persistence after preview removal.
- Vitest passed 21 tests across five files including mocked preview, setup and history. Application and Playwright TypeScript checks and production build passed. Biome reported 39 warnings and 37 informational findings, zero errors.
- Edge offline suite initially passed nine tests with two stale navigation failures. Updated both assertions for the existing Practice history page. Full rerun passed 11 with three opt-in live Ollama tests skipped. Browser coverage includes workspace navigation, settings and Studio recovery and reports. The new project workflow was checked with component tests and live API calls separately.
- No new dependencies or fresh vulnerability audit. Previously documented ChromaDB and orjson advisories and unconfirmed credential rotation still block release.
