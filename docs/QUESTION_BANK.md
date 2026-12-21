# Structured pilot content

## Stage 4.5

The same 50 AI-reviewed questions are available for Structured Practice. Stage 4.5 permits educational AI estimates on successful evaluation. This changes the release policy only. The content and prior verification limitations are unchanged.

---

## Stage 4.3.3 activation

50 questions available for Structured Practice, zero enabled for numerical grading. Pilot eligibility below records Stage 4.3.2 content review. AI-assisted author review does not constitute independent certification. See [release restrictions](ASSESSMENT_RUBRICS.md).

## Original inventory

AI-assisted assessment is not a guaranteed expert grading service. This catalog is enabled for local development. Numerical acceptance failed. Eligibility describes content review, not model reliability.

Subject | Beginner | Intermediate | Advanced | Active
---|---:|---:|---:|---:
Data structures and algorithms | 4 | 8 | 3 | 15
Artificial intelligence | 2 | 2 | 1 | 5
Machine learning | 3 | 5 | 2 | 10
Deep learning | 2 | 2 | 1 | 5
Python | 2 | 3 | 0 | 5
Databases and SQL | 2 | 3 | 0 | 5
RAG and AI engineering | 2 | 2 | 1 | 5
Total | 17 | 25 | 8 | 50

50 drafted, 50 structurally validated, 50 AI checked, 50 eligible for pilot scores, zero inactive, zero human reviewed. Search belongs to AI. Levels reflect expected explanation complexity, without psychometric calibration. No advanced Python or database inventory. No language runtime, broad code judge, arbitrary syllabus or resume rubric.

## Review and maintenance

1. Work in backend/questions.json. The cap is 50. Replace or retire an entry before adding another at capacity. Start with Draft and an unused stable id. Use one technical prompt with explicit assumptions and word or pseudocode reasoning. Set a supported subject, topic and level. Keep question and rubric versions separate. Currently only v1 is understood. Add a backwards-compatible reader and old snapshot tests before introducing a new version. Never reuse an id/version for changed meaning.
2. Within a question, each requirement id also identifies its paired misconception. Write a testable expected clause that explains the correction. Specify the contrary claim under the same assumptions, a positive integer weight and valid alternatives. Specify any narrower partial condition, otherwise the shared correct-component rule applies. Reference text joins expected clauses in order. Keep optional enrichment out of scoring. See [rubric rules](ASSESSMENT_RUBRICS.md).
3. Check prompt, assumptions, expected clauses and complexity together. Trace counterexamples to misconceptions, valid equivalent solutions, exceptions, possible partial evidence, unnecessary requirements and difficulty. Split independent errors, remove duplicates and avoid incidental wording tests. Only set AI checked after this review and successful schema validation. This status is a maintainer declaration. The validator cannot prove semantics. Leave unresolved items Draft. Recheck the distribution tests after intentional inventory changes.
4. Run python -m pytest backend/tests/test_bank.py backend/tests/test_structured.py and python -m scripts.pilot in the project environment. Add positive, partial and negative evidence tests as appropriate. Never run candidate code. A new live benchmark requires its own budget.

The review was AI-assisted author review against the stated problems, with no external citations or independent human sign-off. Separate executable checks in test_examples use heapq, bisect_left, a capacity-four recurrence, Python list aliasing and SQLite ON versus WHERE. For example one weight-two value-three item cannot yield six. A right rotation on 3,2,1 preserves order but the promoted parent must be black and former grandparent red in the stated insertion case. A triangle with a direct expensive edge and two cheaper edges separates edge count from weighted shortest paths. These checks cover selected examples. Most definitions have no executable oracle.
