# Evidence and scoring v1

## Stage 4.5

Both Studio modes may return an AI-estimated practice score. Technical weights remain 40/20/20/10/10 for correctness, completeness, reasoning, communication and depth. Behavioral weights are 25/25/20/15/15 for relevance, specificity, structure, communication and reflection. Divide the weighted sum by 100 and round to two decimals. Overall, criterion and topic means use eligible answers with equal weight and round to one decimal. A valid zero can count. A skip, command, nonresponse, reference-only result or failed evaluation cannot. Do not compare these estimates with hiring thresholds or treat them as verified mastery.

Adaptive difficulty targets one level higher at 80 or more and one lower below 50, subject to available inventory. Intermediate estimates can prompt a clarification when the planned topic permits. No score means no score-driven change. Prior suppression policy below is historical.

---

## Stage 4.3.3 release policy

All 50 questions are formative. No question group supports authoritative or provisional numerical grades. Rubric mathematics below is retained for controlled development checks and historical interpretation. Internal ratings never justify a grade in new Studio output. The server saves only selected answer excerpts, neutral review prompts, checked potential misconceptions, uncertainty and reference guidance. A reference alone is not an individual assessment. [Verification](STAGE_4_3_3_VERIFICATION.md).

## Historical scoring engine

Structured technical assessment uses a server-owned [bank](QUESTION_BANK.md). The provider sees the question, alternative, expected and contrary clauses, narrow trace constraints and isolated numbered candidate spans. Each required key gets yes, part or wrong with one source id, absent without evidence, or unsure. Three supporting fields cover explanation, communication and depth. No model-selected weights, overall score, extra keys or new requirements. Optional enrichment carries no penalty. Examples of valid equivalents include half-open lower bound, descending capacity DP and a lazy transfer queue.

The server checks source existence, relevance and recognized contradictions. Term overlap, symbolic expressions and pattern checks cannot establish entailment or arbitrary program correctness. A rule conflict requests one bounded reassessment. A second material uncertainty releases qualitative findings with no criteria or number. Invalid output can leave the saved answer pending for explicit retry or continuation without grading. Confirmed command-only and nonresponsive inputs use separate local zero paths. A critical statement cannot justify reasoning and depth on its own. A dependent invariant after reversed recoloring is excluded. A second unverified fault on the same excerpt as a checked one needs separate support. This can also abstain on compact answers containing independent errors.

## Calculation

For applicable requirements use weights 1 through 10 (current bank uses 1). Yes earns one unit, part half for an incomplete correct component and wrong none. Missing material reduces coverage. Technical correctness is points over attempted weight, capped at 40 percent for any critical error. Completeness is attempted weight over total applicable weight, including wrong attempts. Thus a fully incorrect answer can earn coverage. Reasoning, communication and technical depth use yes 100, part 50, absent 0. Reasoning and depth are zero without positive technical points or when grounded only in the same faulty excerpt, at most 50 with a critical error. Missing all three ratings on otherwise complete credit now triggers review. These general rules can still misjudge terse answers or clear but wrong explanations. No attempt or unresolved uncertainty means no numerical grade.

Fast B27 at 64c8a02 credited the guard partially and the stop fully, identified larger-child selection and missing index advancement, and found no empty-case, root replacement or cost evidence. Four of seven addressed, 1.5 points. The server combined 0.4 x 37.5 + 0.2 x 57.14 + 0.2 x 0 + 0.1 x 0 + 0.1 x 0 = 26.43. The technical findings match. The communication zero has weak justification.

Exploratory Practice keeps dynamic questions and the existing technical or behavioral criteria. Numerical scores are provisional. References can be absent. Profile examples must separate confirmed facts, self-report, unknowns and hypothetical approaches. Qualitative feedback, failed evaluations and skips stay out of averages. A provisional result must never be compared directly to a structured measure of mastery. See [live review](STAGE_4_3_2_VERIFICATION.md).
