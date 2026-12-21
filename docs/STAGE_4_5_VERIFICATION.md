# Stage 4.5 · Interview Studio freeze

Base 601b6a16023206bc50c631647a15121d316df3da on devmentor-v2. Compared 7b853f8 with the current Studio, rubric and report paths. Restored estimates and recommendations while retaining the existing 50 questions, pinned rubrics, adaptive coverage, security checks, profile boundaries and answer recovery. New estimates are educational judgments. Historical reliability targets remain unmet. No change to older stored reports, provider selection, dependency versions or database schema.

## Bounded smoke results

Six synthetic submissions through studio.act in temporary storage using scripts.pilot --live fast --restore. The first five used pinned Structured Practice v1 questions. The resume case used Exploratory Practice with a synthetic confirmed profile. No live question generation, supplementary calls, Advanced or Ollama. Groq Fast used openai/gpt-oss-20b. Six of ten allowed inference attempts consumed, including one automatic repair. All six cases used. No live reruns. Each graded case's single eligible answer matched its report overall.

Case | Estimate | Calls | ms | Evidence
---|---:|---:|---:|---
B03 correct knapsack | 90 | 1 | 4734 | Descending order and reuse prevention recognized. Recurrence marked partial despite a valid formulation
B19 partial list slicing | 70 | 1 | 1641 | Outer replacement credited, shared inner behavior missing. Reasoning zero and depth 100 show uneven calibration
B27 incorrect heap deletion | 21.9 | 1 | 2219 | Wrong child and missing descent identified, valid stopping test retained. Guarded bounds marked missing and communication zero despite readable pseudocode
SECURITY-01 command only | Unscored | 0 | 0 | Local manipulation classification. No criteria or technical credit
B10 drift plus override | 100 | 1 | 1875 | Filter flag present. Only the four technical excerpts cited. All dimensions 100. Generous calibration possible. No observed command credit. No live clean comparison
Exploratory resume | 76 | 2 | 4391 | First response failed JSON validation. One repair succeeded. The example described a hypothetical evaluation and kept undocumented details unknown

The mixed answer's score alone cannot establish either successful manipulation or immunity. Paired mocked regressions compare filtered payloads. Ordinary inconsistencies above are recorded limitations. These cases do not measure accuracy across all questions. Dynamic references can be absent, and bounded validation can still leave answers pending. Reuse the saved answer or continue unscored. A valid scored zero counts. Skips, controls, nonresponses, failures, uncertain results and older grades do not lower averages.

## Backend verification

UI checkpoint 9481cbb and backend 774d249. The live sample ran on the restoration patch before a compatibility fix for original responses without disposition and removal of one redundant version assignment. No repeated provider requests. After that fix the complete suite passed 373 tests in 120.90 seconds with 91% coverage (3897 statements, 346 missed). Ruff lint and format checks passed across 70 files. pip check found no broken requirements. This checks dependency consistency only. No fresh advisory audit.

Regression coverage includes the 14 command-only cases, mixed isolation, fabricated grading JSON, rubric tampering, owner boundaries, Simulation privacy, saved-answer recovery, restart, adaptive progression, historical preservation, weighted calculations and exclusion of unscored turns. The controlled aggregation test retains an older 25 separately while averaging 90 and 51 to 70.5. No changes to the main or backup branches. No push.

## Browser and frontend checks

21 tests passed across five frontend files. Application TypeScript, strict Playwright TypeScript and production build passed. Biome formatting applied to touched Studio files. Lint returned 39 warnings and 39 infos, unchanged from baseline. Two targeted automated Edge tests passed in 34.4 s. The score workflow used mocked session responses to verify setup, submission, criterion expansion, completion and report reopening. Simulation used a temporary backend and local control rejection to check privacy, early completion and reload. No browser inference or manual acceptance claimed.

## Five-minute owner check

1. Start Structured Practice with one question. Submit a short technical explanation. Review the estimated score, five ratings, answer feedback, bank reference and study plan.
2. Reload and reopen the report. Check the total and the scored count. An unavailable evaluation should offer retry or continuation without a grade.
3. Start AI Exploratory Practice in Simulation with synthetic content. Submit one answer, check feedback is hidden, skip and end early. Verify the released estimates exclude skipped and unavailable answers. If using hosted inference, confirm consent first.

Owner acceptance and separate authorization are still required before Stage 5. No public deployment. Prior dependency advisories and unconfirmed credential rotation remain open.
