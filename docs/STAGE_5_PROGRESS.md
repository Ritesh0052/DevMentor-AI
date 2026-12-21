# Stage 5 checkpoints

Base f3e0aab on devmentor-v2. Owner accepted Stage 4.5 Structured Practice and deferred Exploratory manual testing. Frozen scoring and lifecycle reused. Existing GitHub MCP resolves the default branch, pins a commit and reads individual public files. Limit import to one tree request through the tool and up to five file calls. No repository execution, dependency installation, code graph or new storage service.

Live plan uses only pypa/sampleproject through packaged MCP, isolated storage, Groq Fast, one opening question and one answer with possible next question, then early completion and reopen. No more than two attempts per operation, six overall and four substantive cases maximum. No live model calls for summary or invalid input. No provider fallback or repeated campaign.

## Implementation

- 6726805 added the import endpoint, local sampling, security filters, bounded Studio context, report metadata and backend tests.
- 61dc30f replaced the repository browser UI with analysis, interview setup and history. The old backend read endpoints remain compatible.
- Review at most 500 eligible paths, fetch up to five UTF-8 files of at most 64,000 bytes each, inspect the first 3,200 characters each and retain up to 380 excerpt characters per file plus bounded labels and metadata. Import timeout is 100 seconds. Selection and technology detection are heuristic. A sample can omit central behavior or entire languages.
- Previews are transient. Once started, interviews retain the selected evidence in the existing owner-scoped store. No changes to scoring math, settings, credentials or database schema.
- [Verification and owner smoke test](STAGE_5_VERIFICATION.md) record the bounded live run. No further live calls planned. Keep use local pending the existing security blockers. Stop before Stage 6.
