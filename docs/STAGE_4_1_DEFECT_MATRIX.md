# Stage 4.1 traceability

Owner symptoms and source findings. Test keywords refer to backend/tests/test_{studio,studio_profile,evaluation}.py and Studio.test.tsx. See the verification record for live scope. File names omit extensions.

ID | Severity | Evidence | Cause | Change area | Regression | Correction | Status and limit
---|---|---|---|---|---|---|---
STUDIO-001 | High | Markdown or wrapped quote rejected | Only folded case and whitespace | checks | evidence | Excerpt IDs and token comparisons | Partial. Excerpt selection can still fail
STUDIO-002 | High | Repeated invalid response | Object mode on Groq, one attempt, errors collapsed | llm, groq, evaluation | structured | Strict schema and one validated regeneration | Partial. HTTP 400, quotas and exhaustion observed
STUDIO-003 | High | Five tree questions | One broad subject and literal similarity | topics, rubric | diversity | Rotate focus and reject repeated DSA families | Controlled pass. Semantic paraphrases remain
STUDIO-004 | Medium | Drift under AI | Slot labels copied regardless of question | topics, studio | topics | Classify question separately from planned topic | Controlled pass. Limited taxonomy
STUDIO-005 | Medium | Review repeated | Returned review verbatim | reports | progress | Build exercises, goals and priorities | Controlled pass. Templates can repeat
STUDIO-006 | High | Later correction ignored | Union without concept history | reports | progress | Require later supported demonstration and strong rating | Partial. Aliases and model judgments vary
STUDIO-007 | High | Irrelevance treated as gap | Only numeric and skipped states | evaluation, reports | disposition | Separate invalid, skipped and failed states | Controlled pass. Relevance is probabilistic
STUDIO-008 | Medium | Reworded mistakes | Raw arrays persisted | checks | observations | Normalize repeated points and checked claims | Partial. Novel paraphrases may repeat
STUDIO-009 | High | One omission penalized repeatedly | No independent dimension guidance or critical error guard | rubric, evaluation | weights | Independent scales and critical claim guard | Partial. Live calibration varies
STUDIO-010 | High | Failures indistinguishable | Only HTTP status persisted | evaluation, llm, groq | diagnostics | Sanitized per-attempt metrics and failure types | Verified. Some usage unavailable
STUDIO-011 | High | Inverted recoloring scored 92 | No invariant or claim check | checks, evaluation | algorithm | Named claim schema, trace and enforce error checks | Fast 13 after retry. Alternative notation needs review
STUDIO-012 | High | Worst and local cost conflated | No assumption or path checks | checks | algorithm | Flag categorical complexity assertions | Controlled pass. Live BST hit quota
STUDIO-013 | High | Explicit evidence marked missing | No coverage reconciliation | checks | coverage | Reconcile omissions and separate partial coverage | Partial. Bounded synonyms
STUDIO-014 | High | Copies, links and false claims | Three character minimum | checks | reference | Reject copies, link-only and known false statements | Partial. Generated explanations need review
STUDIO-015 | Medium | Invented chapter | Unverified citations allowed | checks | reference | Exclude references and chapter patterns | Partial. Unrecognized citations possible
STUDIO-016 | High | Skills merged | Flat aliases and few fields | profiles | sections | Parse separate reviewed fields | Controlled pass. Finite vocabulary
STUDIO-017 | Medium | Wrapped achievement | Each line became a record | profiles | sections | Join supported wraps and normalize headings | Controlled pass. Layout ambiguity remains
STUDIO-018 | High | Targets lost | Text-only parse and contact stripping | rag, profiles | links | Read annotation and relationship targets locally | Controlled pass. No OCR or URL verification
STUDIO-019 | Medium | Cryptic raw keys | Generic field rendering | StudioSetup | editor | Group multiline fields and show warnings | Browser and unit pass. Manual review essential
STUDIO-020 | Critical | Invented CNN metrics | Free-form sample with no provenance boundary | checks, evaluation | project | Render profile excerpts and hypothetical method separately | Synthetic Fast 62.5. General guidance only
STUDIO-021 | Medium | 35 suggested Advanced | Copied original level | reports | progress | Select level from latest evidence and gaps | Controlled pass. Small samples
STUDIO-022 | High | Degrees counted as skills | Qualifications alias required | profiles | job | Divide qualifications, behavior and education | Controlled pass. Mixed bullets ambiguous
STUDIO-023 | Medium | Compound RAG split | Every comma split | profiles | job | Keep requirement lines and strip formatting | Controlled pass. Unusual Markdown possible
STUDIO-024 | High | Sentence as label | Raw requirements used directly | topics, rubric | topics | Prioritize required labels and store IDs | Controlled pass. Unknown topics need editing
STUDIO-025 | Critical | 24.5 for override | Positive evidence could quote commands | evaluation, checks | attacks | Isolate control clauses and reject contradictory relevance | A-C and E zero. D and F live variable
STUDIO-026 | Critical | Fake JSON prevents continuation | Pending excluded skip and end, no bounded repair | studio, evaluation, Studio | recovery | Keep saved answer and permit unscored continuation | Controlled pass. Single worker only
