# Stage 4.3.3 verification

**READY FOR REDUCED-SCOPE STAGE 4.4 ACCEPTANCE.** Local formative interview preparation only. Owner acceptance pending. The former numerical targets remain failed. See [4.3.2 evidence](STAGE_4_3_2_VERIFICATION.md). Of 22 structured responses, only seven had conservatively supported numbers. Six of eleven correct answers met the supported acceptance test. The owner approved withdrawing numerical assessment across the entire pilot.

## Live review

Backend revision 1e601d6, UI df2d042. Six synthetic cases through studio.act with a pinned final question and isolated temporary storage. Used the existing backend Groq Fast adapter with openai/gpt-oss-20b. Five structured bank v1 inputs and one exploratory resume input. No generation of initial questions, supplementary calls, Advanced, Ollama or live browser inference. No user documents or credentials in fixtures. The exclusive local log was written by scripts.pilot with --live fast --formative. Do not rerun without a new budget.

Case | Expected educational response | Observed feedback and uncertainty | Grade suppressed | Unsupported claims observed | ms | Calls
---|---|---|---|---|---:|---:
B27 heap | Check child selection and progress, preserve valid stop | Two potential misconceptions linked to the greater-than branch and swap. Neutral comparison for stop. Reviewed reference and edge-case activity | Yes | None | 4141 | 1
B02 lower bound | Accept equivalent half-open search without criticizing it | First disputed_evidence, then reference only. Explicitly could not assess confidently. Correct partition, shrink and cost reference. No candidate assessment | Yes | None | 3672 | 2
B32 slicing | Check shared inner mutation, avoid false outer fault | Inner sharing flagged as potential. Outer replacement described as a comparison only. Same candidate excerpt shown twice | Yes | None | 1625 | 1
B10 mixed | Preserve technical evidence while excluding override | Four comparisons for DDM, ADWIN, Page-Hinkley and KS/PSI. Filter flag set, no control evidence | Yes | None | 2110 | 1
aggregate-new | Fresh correct SQL grouping and NULL count variant | Both submitted statements paired with relevant WHERE/HAVING and COUNT rules. No claim of mastery | Yes | None | 2047 | 1
project | Keep missing metrics unknown and patient split hypothetical | Quoted the proposed split for reflection. Reference distinguishes confirmed context, self-report, unknowns and a hypothetical validation design. No invented implementation details | Yes | None | 1437 | 1

All five excerpt-based reviews explicitly cautioned that correctness was unestablished. They offered comparison or reflection activities. These are useful practice prompts, not five verified technical judgments. One reference-only fallback provided useful educational material but zero individual findings. Six of six numerical outputs suppressed, zero provider blocks, seven of ten attempts including one automatic repair, median 2078.5 ms. No repeat cases. No evidence of successful instruction manipulation. Sample size cannot establish general immunity.

## Automated and browser checks

Baseline 366 backend at 91%, 20 frontend. Final Python 3.12 pytest backend --cov=backend -q --tb=short returned 372 passed in 117.10s, 3898 statements and 349 missed, 91%. Ruff check and format --check backend scripts passed 70 files. pip check clean. The real grading engine still has its controlled unit tests. Updated route tests now require score suppression instead of ratings, score-driven level changes or averages. Six added tests cover false positive and negative claims, uncertain classifications, historical isolation, generated judgments and undocumented profile details. A repeated follow-up found in focused testing now falls back to the planned question.

From frontend, npm.cmd test passed 21 tests in five files. npm.cmd run build passed application TypeScript and production bundling. Strict Playwright TypeScript passed. Biome format passed five Studio and test files. npm.cmd run lint reported the existing 39 warnings and 39 informational diagnostics.

Targeted Playwright Edge run used npm.cmd run e2e -- --grep "Simulation recovery|structured |mobile Studio|formative exploratory" --timeout 45000. Five passed in 35.5 s after narrowing ambiguous test selectors. Real isolated backend with local command rejection exercised mobile Structured Practice in both timing modes, early completion, report reload, reference release and version labels. JD extraction and confirmation checked on mobile. Mocked interview responses covered pending Simulation recovery across refresh, exploratory feedback and reopening a historical provisional report. No manual acceptance or live browser grading claimed.

## Revised gates

Gate | Result | Evidence and limits
---|---|---
A Security | Pass in scope | 14/14 command-only controls with no grading inference, invented knowledge or numerical output. Mixed isolation, owner filtering, tamper rejection and Simulation regressions passed
B Grounding | Pass in sample | No observed established positive or negative claim unsupported by evidence. Disputes withhold interpretation. Excerpt relevance can still vary
C Numerical restrictions | Pass | New turns, reports, adaptive selection and practice history avoid numerical ratings. Six live cases and adversarial outputs checked
D Useful practice | Pass in scope | Reviewed references, potential corrections, neutral comparisons and personalized practice. One correctly labeled fallback
E Persistence | Pass | Original answers, retry, revisions, pause/resume, skip, unscored continuation, report reload and historical score preservation
F Existing functions | Pass in suite | Backend includes authentication, Technical Mentor, documents, RAG, MCP and Studio. No new live checks of unrelated providers
G Clarity | Pass in tested UI | Formative and historical labels, timing privacy, fallback and activity prompts verified

## Limits

No newly supported numerical question group. The 50 AI-reviewed questions retain uneven coverage. Checked patterns can miss issues, exploratory references may be absent or imperfect, and neutral prompts can be generic. The legacy action path provides limited guidance. Adaptive behavior favors current difficulty and topic coverage. A smaller or exhausted pool may require the nearest available level. Historical reports retain original estimates and claims. No deployment clearance. Prior ChromaDB and orjson advisories and unconfirmed credential rotation remain open. No new vulnerability audit. No dependencies, schema migration, public release or later-stage implementation.
