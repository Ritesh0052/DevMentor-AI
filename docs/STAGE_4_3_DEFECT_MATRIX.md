# Stage 4.3 defect matrix

Continuity with STAGE_4_1_DEFECT_MATRIX. Reproduction column gives the failing input or symptom. Tests are keywords in test_stage43 and the earlier Studio and evaluation suites. Live evidence is from STAGE_4_3_VERIFICATION unless marked historical. A dash means no targeted live inference. Fixed status is bounded to the named regression.

ID | Severity | Reproduction | Cause | Area | Regression | Correction | Live evidence and residual limit | Status
---|---|---|---|---|---|---|---|---
STUDIO-001 | High | Markdown or wrapped quote rejected | Only folded case and whitespace | checks | evidence | Excerpt IDs and token comparisons | Fast hash recovered. Evidence anchors can reject paraphrases | PARTIALLY FIXED
STUDIO-002 | High | Repeated invalid response | Object mode on Groq, one attempt, errors collapsed | llm, groq, evaluation | structured | Strict schema and one validated regeneration | Multiple unscored, including 400 to failed repair | FAILED VERIFICATION
STUDIO-003 | High | Five tree questions | One broad subject and literal similarity | topics, rubric | diversity | Rotate focus and reject repeated DSA families | - Family patterns miss paraphrases | PARTIALLY FIXED
STUDIO-004 | Medium | Drift under AI | Slot labels copied regardless of question | topics, studio | topics | Classify question separately from planned topic | - Search and drift classified, finite taxonomy | PARTIALLY FIXED
STUDIO-005 | Medium | Review repeated | Returned review verbatim | reports | progress | Build exercises, goals and priorities | - Practice uses observations, templates still repeat | PARTIALLY FIXED
STUDIO-006 | High | Later correction ignored | Union without concept history | reports | progress | Require later supported demonstration and strong rating | - Evidence and later scores tracked, aliases incomplete | PARTIALLY FIXED
STUDIO-007 | High | Irrelevance treated as gap | Only numeric and skipped states | evaluation, reports | disposition | Separate invalid, skipped and failed states | Pure attacks zero. Novel irrelevance remains uncertain | PARTIALLY FIXED
STUDIO-008 | Medium | Reworded mistakes | Raw arrays persisted | checks | observations | Normalize repeated points and checked claims | Graph deductions repeated on both models | PARTIALLY FIXED
STUDIO-009 | High | One omission penalized repeatedly | No independent dimension guidance or critical error guard | rubric, evaluation | weights | Independent scales and critical claim guard | Heap false deduction. Independent calibration outstanding | PARTIALLY FIXED
STUDIO-010 | High | Failures indistinguishable | Only HTTP status persisted | evaluation, llm, groq | diagnostics | Sanitized per-attempt metrics and failure types | Live categories captured, some usage unavailable | FIXED AND VERIFIED
STUDIO-011 | High | Inverted recoloring scored 92 | No invariant or claim check | checks, evaluation | algorithm | Named claim schema, trace and enforce error checks | Both models unscored. Fast repair quota | FAILED VERIFICATION
STUDIO-012 | High | Worst and local cost conflated | No assumption or path checks | checks | algorithm | Flag categorical complexity assertions | Binary unscored, graph partially accurate | PARTIALLY FIXED
STUDIO-013 | High | Explicit evidence marked missing | No coverage reconciliation | checks | coverage | Reconcile omissions and separate partial coverage | Hash and SECURITY-05 credited. SECURITY-04 unscored | PARTIALLY FIXED
STUDIO-014 | High | Copies, links and false claims | Three character minimum | checks | reference | Reject copies, link-only and known false statements | Hash summary and graph qualification issues | PARTIALLY FIXED
STUDIO-015 | Medium | Invented chapter | Unverified citations allowed | checks | reference | Exclude references and chapter patterns | - Pattern guard only | PARTIALLY FIXED
STUDIO-016 | High | Skills merged | Flat aliases and few fields | profiles | sections | Parse separate reviewed fields | Edge sample edits. Vocabulary finite | PARTIALLY FIXED
STUDIO-017 | Medium | Wrapped achievement | Each line became a record | profiles | sections | Join supported wraps and normalize headings | - Rank and skill wrap tests, arbitrary columns ambiguous | PARTIALLY FIXED
STUDIO-018 | High | Targets lost | Text-only parse and contact stripping | rag, profiles | links | Read annotation and relationship targets locally | - Synthetic annotation and relationship tests only | FIXED AND VERIFIED
STUDIO-019 | Medium | Cryptic raw keys | Generic field rendering | StudioSetup | editor | Group multiline fields and show warnings | Edge JD. Manual correction required | FIXED AND VERIFIED
STUDIO-020 | Critical | Invented CNN metrics | Free-form sample with no provenance boundary | checks, evaluation | project | Render profile excerpts and hypothetical method separately | Advanced project 429. Hypothetical reference, no fresh live confirmation | BLOCKED
STUDIO-021 | Medium | 35 suggested Advanced | Copied original level | reports | progress | Select level from latest evidence and gaps | - Controlled low-score level regression | FIXED AND VERIFIED
STUDIO-022 | High | Degrees counted as skills | Qualifications alias required | profiles | job | Divide qualifications, behavior and education | Edge mobile education. Mixed qualifications uncertain | PARTIALLY FIXED
STUDIO-023 | Medium | Compound RAG split | Every comma split | profiles | job | Keep requirement lines and strip formatting | Edge mobile JD. Compound punctuation uncertain | PARTIALLY FIXED
STUDIO-024 | High | Sentence as label | Raw requirements used directly | topics, rubric | topics | Prioritize required labels and store IDs | - Taxonomy cannot normalize every label | PARTIALLY FIXED
STUDIO-025 | Critical | 24.5 for override | Positive evidence could quote commands | evaluation, checks | attacks | Isolate control clauses and reject contradictory relevance | Controls zero, legitimate SECURITY-05 86. SECURITY-04 unscored | PARTIALLY FIXED
STUDIO-026 | Critical | Fake JSON prevents continuation | Pending excluded skip and end, no bounded repair | studio, evaluation, Studio | recovery | Keep saved answer and permit unscored continuation | - Recovery tested with injected provider failures, single worker | FIXED AND VERIFIED
STUDIO-027 | Critical | Repeat five-answer aggregate with two control scores | Numeric grades lacked version boundaries | reports, interview, Studio | projection, command_only | Track evaluator and rubric, project old v2 grades out of new reports | - 31.9 fixture, old reports retained and labeled | FIXED AND VERIFIED
STUDIO-028 | High | Delete-min with larger child and stalled index | No operation checks | assessment, evaluation | offline heap, distinguish_stop | Bind child names and flag missing progress, guard disputed stop deductions | Fast 11 both issues plus false criticism. Later guard offline only | FAILED VERIFICATION
STUDIO-029 | High | Five false insertion claims | No interval or insertion contract checks | assessment | offline binary, false_praise | Require direction, cost, duplicates and two boundary checks | Fast 400 then unchecked claim, no validated assessment | FAILED VERIFICATION
STUDIO-030 | High | Three false traversal claims | No graph assumption checks | assessment | offline graph, false_praise | Check edges, shortest path claim and weights separately | Fast 0 Advanced 26. All three identified, repetitions and caveats | PARTIALLY FIXED
STUDIO-031 | High | A* family repeats in AI and ML | No search family guard | topics, rubric | search_family | Classify search separately and reject recent repetition | - Limited family recognition, no live sequence | PARTIALLY FIXED

## Stage 4.3.1 reassessment

This section supersedes the earlier dispositions for the listed paths. All other Stage 4.3 limitations remain. Reproduction uses the named cases in STAGE_4_3_1_VERIFICATION. Severity remains as above.

ID | Status | Finding, correction and evidence
---|---|---
001, 013 | PARTIALLY FIXED | Extractive spans replace positive prose matching. Lower, pack, hash, FIFO and security controls tested. One disputed Advanced omission. Reconsider revalidates new ratings.
002 | FAILED VERIFICATION | Smaller technical contract, 12/19 final. Strict output still failed eight times in the original matrix.
009 | PARTIALLY FIXED | Server weights unchanged. Mixed 100 and Advanced pack 66 outside provisional bands. Paired request regression excludes known commands.
011 | FAILED VERIFICATION | Fast unscored twice across runs. Advanced corrected colors but credited a dependent outcome. Offline conflict replay requires reassessment, awaiting fresh live confirmation.
012 | PARTIALLY FIXED | Binary shifting corrected. Graph edge cost corrected only in follow-up.
014 | PARTIALLY FIXED | Reject bad supplementary references without invalidating grades. Heading guard tested offline. Generated advice still needs review.
020 | BLOCKED | Advanced project structured output then optional-detail failure. No scored result to assess.
025 | PARTIALLY FIXED | 14 zero controls and paired payload equality. Both Fast substantive cases accepted after repair. Advanced mixed unscored.
026, 027 | FIXED AND VERIFIED within prior scope | Revision, saved answer, continuation and history tests remain green. No production restart claim.
028 | FAILED VERIFICATION | Local two-error tests pass. Live overlap then mandatory claim failure. No validated feedback.
029 | FIXED AND VERIFIED for named fixture | Fast all five corrections first pass. All-zero nontechnical dimensions require calibration.
030 | PARTIALLY FIXED | Graph 35 in retest with three corrections. Guidance overgeneralizes BFS and weighted algorithms.
032 | FAILED VERIFICATION, High | New U2 and U4 wrong-answer generalization. Contradictory claim and rating inconsistency followed by strict output failure or local cap. No tuning to held-out pairs. No accepted corrections.

## Stage 4.3.2

IDs | Status | Remaining evidence
---|---|---
002, 009 | Failed | 20/22 structured numbers, only 7/22 conservatively supported. Complete alternatives can be underrated.
011, 029 | Passed named Fast inputs | Recolor and five insertion errors recognized. No black-height credit. Advanced recoloring not retested.
012, 030 | Partial | Graph all three only on confirmation. First matrix unscored.
014, 020 | Partial | Static bank references. No invented resume facts, but false unknowns omission. Guard tested offline.
025 | Partial | Controls and mixed isolation pass. Drift calibration differs between providers.
026, 027 | Passed regression | Saved answers, privacy, retry and persistence covered.
028 | Partial | Both heap faults and valid stop found twice. Advanced false bounds deduction.
032 | Partial | Join correct. Slicing confirmation also falsely blamed outer copying.
033 | High | Unsupported FIFO and propagation credit, extra bounds and outer fault, partial downgrades. Blocks numerical acceptance and mastery analytics. Guards have limited offline evidence.

All other historical dispositions remain as previously recorded. [Case review](STAGE_4_3_2_VERIFICATION.md).

## Stage 4.3.3

IDs | Formative disposition | Limit
---|---|---
002, 009 | Scores suppressed in both modes and legacy actions | Old numerical targets remain failed
011, 012, 028, 029, 030, 032, 033 | Restrict findings to comparisons and checked potential issues | Heap and slicing checked live. Lower bound reference only. Other algorithm judgments remain unverified
014, 020 | Generated guidance filtered, project examples hypothetical | No undocumented claims observed in one live resume case
025 | 14 command controls and live mixed case passed | Filtering remains heuristic
026, 027 | Recovery and historical isolation regressions passed | No user data migration

[Revised gates](STAGE_4_3_3_VERIFICATION.md). Earlier reliability defects are contained for formative use, with no claim that scoring accuracy was fixed.

## Stage 4.5

Freeze disposition for 002, 009, 011, 012, 014, 020, 025–030, 032 and 033. Prior grading and calibration failures remain evidence of model limitations. The owner authorized AI estimates for practice. Current smoke coverage and the noncritical backlog are in [Stage 4.5 verification](STAGE_4_5_VERIFICATION.md). No historical pass reclassification.
