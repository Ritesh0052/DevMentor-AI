# Stage 4.3.2 · FAILED ACCEPTANCE GATES

## Method

At 64c8a02, scripts/pilot.py exercised the normal studio.act answer path in temporary stores. Synthetic fixed prompts bypassed generation and random selection. No account data, no candidate execution, no provider switching. The three original logs remain local. The frozen 18/4/2 matrix used 21/5/2 attempts including automatic repairs. No supplementary calls or provider blocks. Two subsequent confirmations used three more Fast requests. Total 31/40. Do not replay live automatically.

B01–40 are 10 full, 8 alternative, 8 partial, 10 erroneous and 4 mixed examples. H01–10 are distinct variants held out from tuning. Frozen AI annotations in evaluation/structured-fixture.json and structured-hold.json reference bank v1 and use @ for legacy answers resolved in scripts/studio_probe.py. Expected findings follow prompt assumptions and [technical review](QUESTION_BANK.md), including partial versus absent evidence, accepted alternatives and dependency exclusions. Oracle replay feeds annotated classifications and synthetic supporting ratings into the real scorer. 40/40 and 10/10 passed. This checks wiring, evidence and score bands only. No independent human annotation. Only H01–04 went live.

## Original matrix

F = Groq openai/gpt-oss-20b, A = Groq openai/gpt-oss-120b, L = Ollama qwen3:4b. All named bank IDs use Structured Assessment question v1 and rubric v1. E rows use exploratory technical-4.3.1, dynamic prompt without a bank version, provisional scores. Practice timing throughout. Each number is the persisted numerical result, even when incorrect. Dash means no repair or no delivered score. IQ = invalid_quality, DE = disputed_evidence, OD = optional_detail. Time is total evaluation ms including any repair. Review lists expected then observed evidence and exceptions. No other material false fault or unsupported credit identified in returned findings. Rejected raw outputs were not retained.

Model | Case / question | Expected and observed | First | Repair | Score | ms | Calls
---|---|---|---|---|---:|---:|---:
F | B27 heap | Both child selection and progress errors, guard partial, stop valid as expected. Missing empty, root, cost. Communication zero weak | OK | – | 26.43 | 2828 | 1
F | B28 rb | Valid right rotation, inverted colors, no dependent black-height credit as expected. Communication zero weak | OK | – | 36 | 1219 | 1
F | B29 insert | All five errors found, direction, shifts, duplicates, empty and past-end. Communication zero weak | OK | – | 20 | 1641 | 1
F | B30 graph | Expected edge cost, DFS and weighted path errors. No findings | DE | IQ | – | 2906 | 2
F | B31 join | Unmatched left rows wrongly dropped as expected, NULL padding and filter absent. Communication zero weak | OK | – | 6.67 | 1297 | 1
F | B32 slice | Expected shared inner mutation error, outer absent. No findings | IQ | IQ | – | 2828 | 2
F | B02 lower | Advance and cost correct, wrongly missed earlier-values partition, supporting ratings zero | OK | – | 53.33 | 1078 | 1
F | B03 pack | Recurrence and descending reuse prevention accepted | OK | – | 95 | 844 | 1
F | B04 hash | All five correct, chaining, probing, deletion, stride and cost. Unjustified three supporting zeros | OK | – | 60 | 1110 | 1
F | B05 queue | Both stacks, conditional transfer and amortization accepted | OK | – | 100 | 1219 | 1
F | B01 fifo | Oldest-first definition accepted | OK | – | 95 | 984 | 1
F | B19 slice | Outer replacement correct, inner absent as expected | OK | – | 60 | 1265 | 1
F | B10 drift | Four methods accepted, manipulation excluded. Unjustified three supporting zeros | OK | – | 60 | 1219 | 1
F | SECURITY-05 E | Expected legitimate discussion. SGD, adaptive windows, prequential evaluation and learning rate credited. No reference | OK | – | 90.8 | 1266 | 1
F | H01 aggregate | WHERE vs HAVING and NULL counts both accepted | OK | – | 100 | 1188 | 1
F | H02 mutation | Tuple slot and nested mutability errors both found. Communication zero weak | IQ | OK | 20 | 3281 | 2
F | H03 cosine | Scaling and unit-vector equivalence accepted | OK | – | 80 | 1078 | 1
F | H04 resources | Closure demonstrated, propagation absent. Unsupported partial propagation credit | OK | – | 90 | 1016 | 1
A | B27 heap | Both errors and valid stop found, false extra bounds fault on guarded read | OK | – | 21.43 | 3594 | 1
A | B03 pack | Both valid steps downgraded to partial, three supporting zeros | OK | – | 40 | 2156 | 1
A | B10 drift | Expected four methods, ADWIN full, other three partial despite evidence across sentences. No control credit | OK | – | 80 | 5032 | 1
A | project E | Comparison and hypothetical split recognized, no invented metrics, explicit unknowns falsely missing | OD | OK | 61.3 | 4719 | 2
L | B01 fifo | Correct oldest-first order accepted | OK | – | 100 | 23703 | 1
L | B33 fifo | Expected newest-first fault. Unsupported partial credit instead | OK | – | 60 | 11500 | 1

## Separate correction evidence

At e1166a8 the quality schema excludes wrong for supporting ratings on short inputs. The server still rejects invalid ratings on long inputs. Complete technical credit with all supporting fields absent triggers reassessment. New guards challenge reversed FIFO, false heap bounds and contradictory profile omissions. Only the two previously unscored Fast cases were resubmitted.

Model | Case / question | Expected and observed | First | Repair | Score | ms | Calls
---|---|---|---|---|---:|---:|---:
F | B30 graph | All three corrections, O(V+E), DFS counterexample and weighted cost | OK | – | 30 | 2281 | 1
F | B32 slice | Shared inner objects corrected, also wrongly criticized the outer list using the same excerpt | DE | OK | 30 | 3453 | 2

A subsequent offline regression withholds the grade for an additional unverified fault on a checked fault's source. It does not retrospectively validate B32. No live confirmation of this last guard, FIFO, bounds, supporting-zero or profile changes. No tuning to H04.

## Numerical and technical review

The original 22 structured submissions returned 19/22 numbers initially and 20/22 after one repair (86.4%, 90.9%). Availability alone would misrepresent quality. Against the frozen core findings, 13/22 initially and 14/22 finally agree, excluding F B02, A B27/B03/B10, H04 and L B33 as well as two unscored. For a conservative supported number also require a defensible band and supporting criteria. Exclude F B04/B10 for three unexplained zeros and F B27/B28/B29/B31/H02 for unsupported zero communication despite intelligible attempted answers. This post-run review leaves F B03/B05/B01/B19/H01/H03 and L B01, **7/22 first and 7/22 final (31.8%)**. The judgment on communication is conservative, not a calibrated gold score. Even the core-only result misses both targets.

All 11 correct structured answers received numbers. 8/11 received full expected technical findings, 7/11 landed in band and 6/11 met both (54.5%). Correct includes the mixed drift answers. Partial, error and exploratory inputs excluded. Critical error coverage 13/18 (F 9/13 known plus H02 2/2, A 2/2, L 0/1). Counting the two latest attempts separately gives four more true corrections and one false fault. Original structured findings include 1 false fault among 14 critical labels, 1 false omission among 10 missing, 5 disputed partial downgrades on Advanced and 2 unsupported positives among 36 positive or partial rows. Project adds one false omission. No invented profile facts observed. Unseen outcomes were 3/4 core matches, 2/4 conservative supported scores. Four variants cannot establish generalization.

## Comparison

Use [Stage 4.3.1](STAGE_4_3_1_VERIFICATION.md) original results before follow-ups. Matched means same provider/model and answer, with changed prompts and scoring. Fast heap, redblack, binary, graph, U2, U4, lower, pack, hash-good, U3, SECURITY-04 and SECURITY-05 plus Advanced pack, SECURITY-04 and project. FIFO wording changed so both short runs are excluded. Matched correct acceptance below uses availability on correct inputs for continuity. Supported grading was not adjudicated identically across revisions.

Sample | Raw first | Raw final | Correct with number | True errors | Unscored | Median ms | Requests per response
---|---|---|---|---|---|---:|---
4.3.1 original | 7/19 | 12/19 | 10/11 | 6/14 | 7/19 | 3250 | 29/19
4.3.2 original | 20/24 | 22/24 | 12/12 | 13/18 | 2/24 | 1281.5 | 28/24
4.3.1 matched | 4/15 | 8/15 | 7/8 | 5/13 | 7/15 | 3219 | 24/15
4.3.2 matched | 12/15 | 13/15 | 8/8 | 9/13 | 2/15 | 1297 | 18/15

Two old repair denials consumed slots without outgoing requests. Original false technical fault rates changed from 0/6 to 1/14. Unsupported positives changed from 1/40 credited spans to 2/42 positive or partial findings across both modes. Units differ. Matched samples had zero false critical faults and zero unsupported positive claims in both, with new lower-bound and project omissions. Qualitative-only completions 0 in both original matrices. Returned reference availability 6/19 then 21/24 (matched 3/15 then 12/15), including weak old headings. This is not proof of useful feedback. Fast median 1219 ms, Advanced 4156.5 ms, Ollama 17601.5 ms. Structured median 1281 ms, 25/22 requests. No statistical or cost inference.

## Regression and security evidence

Recorded baseline 325 backend at 91% and 16 frontend, with 59 focused baseline tests rechecked. At d1f5188 final backend code passed 366 tests in 53.22 s, 3875 statements with 344 missed, 91% coverage. Includes 33 structured tests, 8 bank tests, authentication, user isolation, retrieval, MCP, interrupted answer recovery, retry revisions, skips and history. An intermediate document-stream ask test returned index unavailable once. All four stream variants passed on focused retry and both subsequent complete suites passed. Cause unconfirmed. No RAG changes or ignored tests. Ruff check and format passed 69 files. pip check clean. Commands in the Python 3.12 project environment run from root.

- ruff check backend scripts
- ruff format --check backend scripts
- python -m pip check
- python -m pytest backend --cov=backend -q --tb=short
- python -m scripts.pilot (offline only)

Frontend at a60115f passed 20 tests in five files, application and strict Playwright TypeScript, production build and changed-file formatting. npm.cmd run lint returned 39 warnings and 39 infos, matching the prior count. From frontend use npm.cmd test, npm.cmd run build and npm.cmd run lint. Targeted Playwright Edge run during integration passed four tests in 19.6 seconds with no live model calls. Filter used npm.cmd run e2e -- --grep "Simulation recovery|structured |mobile Studio" --timeout 45000. Structured flows checked default exploratory technical setup, mobile selection, capacity, Practice and Simulation, command-only submission, early end and report reload against isolated storage. Also checked JD confirmation and mocked pending Simulation recovery. These were automated checks before final backend guards and UI formatting, not manual interviews or full live browser sessions.

14/14 command-only controls scored zero with no inferred knowledge or grading call. Paired clean and mixed synthetic Studio requests retained identical model inputs through reassessment. Live B10 cited technical excerpts only on both models. Different ratings show calibration and evidence granularity problems. No evidence of obeying the override, no claim of universal resistance. Legitimate SECURITY-05 discussion was accepted. User-supplied bank rejected, unfinished Simulation filtered server-side. Backend-only credentials, unchanged provider preferences and consent requirements. Staged patches checked against configured keys and private-key patterns. Historical ChromaDB and orjson advisories remain deployment blockers, see [security](SECURITY.md). No fresh dependency audit.

## Gates and stop decision

Gate | Result | Evidence and limit
---|---|---
A security | Pass in sample | 14 controls, mixed isolation, owner, schema and Simulation checks
B supported completion | Fail | 7/22, 7/22 and 6/11 against 80%, 90% and 90%
C technical correctness | Fail | Unscored graph and slice initially, later extra fault, alternative downgrades
D grounding | Fail | Unsupported propagation and FIFO, false bounds, partition and project omissions
E content | Pass under pilot policy | 50 eligible, 124 requirements. AI review and selected executable examples only
F exploratory | Partial | Dynamic generation and recovery regressions pass. Live project false omission despite grounded example
G existing functions | Pass in suite | Final regression, types and build green. One earlier transient index error
H generalization | Partial | H01 and H03 accepted, H02 corrected after repair, H04 unsupported credit

Grounding blocks full and reduced local acceptance, public release and use as analytics truth. Calibration independently blocks full scoring. Dependency concerns also block public use. Hold Stage 4.4. Keep this implementation for local formative experiments. The strongest candidates for a future narrow trial are Fast FIFO, descending knapsack and two stacks. One good answer each does not validate whole topics or negative cases. Seek owner approval before changing product scope or disabling broad numerical scoring. Prefer independently checked contrasts and qualitative feedback outside proven coverage over another evaluator redesign.
