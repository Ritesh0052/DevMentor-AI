# Stage 7.2 retrospective • source feasibility

At 70197b7, the [Stage 7](STAGE_7_RELEASE_READINESS.md) and [sanitization](STAGE_7_1_RELEASE_CLEARANCE.md) evidence supported a conditional source-only path. The assessment inspected application code, manifests, advisory records and selected dependency wheels in memory. It reviewed existing regressions without rerunning them or invoking providers.

All eight [affected features](KNOWN_DEPENDENCY_ADVISORIES.md) were outside reviewed application paths. Changing the vector store or dropping a required transitive dependency had no demonstrated benefit for those paths. Retain the PDF extractor with an AGPL-compatible source grant subject to authority and scope review.

The original assessment rated GitHub source and a separately checked source archive conditional. Compiled distribution and hosted use remained blocked. Stage 7.3 narrows the request to GitHub source. See [current decision](STAGE_7_3_PUBLIC_SOURCE_READINESS.md).
