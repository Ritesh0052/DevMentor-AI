# Stage 6 progress

Starting checkpoint 03c724e on devmentor-v2, clean tree. Owner accepted stages 0–5 for personal use. Stage 5 frozen.

1. Establish suite baseline and inspect stored provenance using read-only grouped metadata. Preserve original scores and report access.
2. Add one owner-scoped, read-only projection for filtered metrics, separate historical records, and evidence-linked study activities. Keep existing persistence and Simulation privacy.
3. Replace Practice history at /performance with accessible analytics, filters and history. Correct summary presentation without regrading.
4. Run deterministic fixture, security, regression, build and desktop/mobile checks. Record limitations and local commits. Stop before Stage 7.

## Verified implementation

- 7b9da94 adds the typed read-only projection, scoring intent for new sessions, owner isolation and deterministic tests.
- f280eba delivers dashboard and report presentation, linked Studio setup, and UI and browser tests.
- [Metric definitions, architecture and limitations](STAGE_6_ANALYTICS.md). No data migration or historical updates. No changes to model evaluation or repository extraction.

## Verification

The original baseline passed 380 backend and 21 frontend tests. The final backend suite passed 387 in 120.62 seconds with 92% overall coverage and 98% for analytics.py. Ruff checks and formatting passed for 74 files. pip check reported no broken requirements. Vitest passed 24 tests in six files. Both TypeScript checks and Vite build passed. Biome had no errors, 39 warnings and 36 informational findings.

The owner and anonymous access tests covered authenticated users, resume and repository sessions, report access and non-disclosure of answer text. An intermediate failure when the database projection omitted the internal owner column was fixed and covered by the final full run. Simulation results stay hidden before completion.

The deterministic synthetic fixture covered partial availability, answer-weighted estimates, limited topic evidence and study prioritization. See the isolated browser results below.

The isolated Edge suite passed 12 workflows with three live Ollama tests skipped. It exercised mode filters at 390 and 1366 pixels and reopened Practice and Simulation reports. An additional production-build smoke on a temporary SQLite database checked synthetic metrics and reopened the saved report. Document widths matched 1440 and 390 pixel viewports after theme toggles. No live Groq or Ollama grading was requested.

Stage 6 is ready for owner review. Stage 7 has not begun. Public deployment remains blocked.
