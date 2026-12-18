# Stage 4.1 traceability

Initial investigation. Reproduction evidence is from owner testing, causes from source inspection. Planned files omit extensions. Tests and final dispositions pending.

ID | Severity | Evidence | Cause | Change area | Regression | Status and limit
---|---|---|---|---|---|---
STUDIO-001 | High | Markdown or wrapped quote rejected | Only folded case and whitespace | checks | evidence | Pending verification
STUDIO-002 | High | Repeated invalid response | Object mode on Groq, one attempt, errors collapsed | llm, groq, evaluation | structured | Pending verification
STUDIO-003 | High | Five tree questions | One broad subject and literal similarity | topics, rubric | diversity | Pending verification
STUDIO-004 | Medium | Drift under AI | Slot labels copied regardless of question | topics, studio | topics | Pending verification
STUDIO-005 | Medium | Review repeated | Returned review verbatim | reports | progress | Pending verification
STUDIO-006 | High | Later correction ignored | Union without concept history | reports | progress | Pending verification
STUDIO-007 | High | Irrelevance treated as gap | Only numeric and skipped states | evaluation, reports | disposition | Pending verification
STUDIO-008 | Medium | Reworded mistakes | Raw arrays persisted | checks | observations | Pending verification
STUDIO-009 | High | One omission penalized repeatedly | No independent dimension guidance or critical error guard | rubric, evaluation | weights | Pending verification
STUDIO-010 | High | Failures indistinguishable | Only HTTP status persisted | evaluation, llm, groq | diagnostics | Pending verification
STUDIO-011 | High | Inverted recoloring scored 92 | No invariant or claim check | checks, evaluation | algorithm | Pending verification
STUDIO-012 | High | Worst and local cost conflated | No assumption or path checks | checks | algorithm | Pending verification
STUDIO-013 | High | Explicit evidence marked missing | No coverage reconciliation | checks | coverage | Pending verification
STUDIO-014 | High | Copies, links and false claims | Three character minimum | checks | reference | Pending verification
STUDIO-015 | Medium | Invented chapter | Unverified citations allowed | checks | reference | Pending verification
STUDIO-016 | High | Skills merged | Flat aliases and few fields | profiles | sections | Pending verification
STUDIO-017 | Medium | Wrapped achievement | Each line became a record | profiles | sections | Pending verification
STUDIO-018 | High | Targets lost | Text-only parse and contact stripping | rag, profiles | links | Pending verification
STUDIO-019 | Medium | Cryptic raw keys | Generic field rendering | StudioSetup | editor | Pending verification
STUDIO-020 | Critical | Invented CNN metrics | Free-form sample with no provenance boundary | checks, evaluation | project | Pending verification
STUDIO-021 | Medium | 35 suggested Advanced | Copied original level | reports | progress | Pending verification
STUDIO-022 | High | Degrees counted as skills | Qualifications alias required | profiles | job | Pending verification
STUDIO-023 | Medium | Compound RAG split | Every comma split | profiles | job | Pending verification
STUDIO-024 | High | Sentence as label | Raw requirements used directly | topics, rubric | topics | Pending verification
STUDIO-025 | Critical | 24.5 for override | Positive evidence could quote commands | evaluation, checks | attacks | Pending verification
STUDIO-026 | Critical | Fake JSON prevents continuation | Pending excluded skip and end, no bounded repair | studio, evaluation, Studio | recovery | Pending verification
