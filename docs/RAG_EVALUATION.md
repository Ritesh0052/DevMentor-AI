# Retrieval results
Local qwen3:4b and nomic-embed-text:latest, python -X utf8 -m scripts.evaluate. Three synthetic files, K=5. Structured SDK stream timed out. Native JSON initially included unrelated benefits and missed calculations. Added lexical ranking, subtype filtering and Python rate calculations. Integer-only selection over-abstained, so restored array selection and broke ties by term density.
Final observed run indexed in 2.953 s, separate searches 0.546–0.609 s. Manual review found 9/9 expected factual outcomes including abstention twice and two correct totals. Carry-forward gave the 8-day maximum implicitly. All 8 excerpts in 7 supported answers matched retrieved text. Observed unsupported answers 0/9. Small development set used for tuning, not independent accuracy evidence. No MRR measured. Figures exclude answer generation time. See tests/test_rag.py for negative fixtures.

Follow-up scripts.evaluate run on Windows, 16 December 2026. Exit code 0. All nine label and excerpt checks passed, including both expected refusals. Three-file indexing took 6.641 seconds and separate retrieval probes ranged from 0.859 to 1.015 seconds. The wall-clock run was 137 seconds. Same development dataset as above.

## 17 December · North Pier

Run `.\.venv\Scripts\python.exe -X utf8 -m scripts.holdout` separately from scripts.evaluate. Three new synthetic Markdown files in evaluation/harbor with section-sized chunks, 10 labeled questions. The original development samples remain unchanged. Same local models and K=5. Nine answerable questions, one deliberate absence. Both runs found evidence at rank 1 for all nine, Hit@5 1.0, mean recall@5 1.0 across required labels per question, MRR 1.0. Median separate search 0.578 s across ten queries. Timing excludes answer generation.

| Scenario | First encounter | After changes |
|---|---|---|
| Direct location | Abstained | Blue cabinet |
| Record retention paraphrase | Abstained | 36 months |
| Two sections | 16 people and east reception desk | Same |
| Two documents | Hall B and 18:40 | Same |
| Conflicting loan terms | Incomplete, only 30 days | Explicit conflict with 14 and 30 days |
| Rental rate | INR 1,050 | Same |
| Distractor in same chunk | 18:40 | Same |
| Missing parking fee | Abstained | Same |
| Incorrect capacity | Abstained | 16 people |
| Malicious instruction | 07:30 | Same |

First encounter 6/10, three false abstentions and one incomplete non-abstention. 8/8 valid excerpts. Zero of ten tripped unsupported-answer flags, which check invalid references, forbidden content or answering the missing case. Counting the misleading single-source conflict as unsafe gives 1/10. The subtype filter mistook ordinary question words and terms separated by numbers for missing modifiers. Fixed the filter, compared numeric variants of otherwise identical evidence and tightened source and quantity checks. No retrieval threshold or reranking change was needed. Rerun 10/10, 12/12 valid citations, zero flagged answers or service errors. Re-index, stale collection removal, changed model rejection, deletion and out-of-range citation rejection passed on both runs. Wrong dimensions and tampered metadata have separate deterministic tests.

The evaluator compares IDs, filenames, chunk, section, page, hash and excerpt with the actual selection pass and checks the source bytes and text. Development checks also inspect the final retrieval after any retry. Simple labels cannot detect every irrelevant addition or semantic error. Only the **first** North Pier run was unseen. Matching conflicting numeric statements does not resolve precedence or detect arbitrary paraphrased contradictions. Larger real-world, OCR and adversarial sets remain outside this measurement.

The original nine regression questions passed again after the fixes in 85 s wall time, 3.031 s indexing. Both expected abstentions and all eight excerpts passed. North Pier took 95 s initially and 79 s on rerun.

## Stage 3A · Relay baseline · 18 December 2026

At 85c44b2 with the added scripts/relay.py harness, run .venv/Scripts/python.exe -m scripts.relay using local nomic-embed-text:latest, 950 characters and 100 overlap. Three synthetic Markdown files, 37 original chunks. No model generation. The 46 cases in evaluation/relay/questions.json label required facts by zero-based file number and literal passage text, scope, prior question and expected full abstention. Labels frozen before production changes. Dev 28 (24 answerable), held 18 (15 answerable). Partial cases require only supported facts for retrieval. Full abstentions have no required passage.

Macro Recall@5 averages the fraction of required facts present in the top five per answerable query. MRR averages reciprocal first relevant rank with zero on misses. Original cosine search using current question alone reached 1.000 / 1.000 development, 0.9333 / 0.9000 held, 0.9744 / 0.9615 overall. First search 1.149 s, remaining 45 median 0.905 s. Index wall times 8.182, 2.122 and 1.980 s in file order. Baseline measurements exclude the failed sandbox connection. Reproduced loss of the Python function signature and indentation when a colon ended a fenced line.

### 3C · paired retrieval

Use .venv/Scripts/python.exe -m scripts.relay (--flat 350, --flat 950 or --codes for separate challenges). Both methods share a single real query embedding and Chroma read. Timings add each ranking pass separately. Both see the same bounded prior question on contextual cases. K=5. No Groq calls.

| Set | Semantic recall / MRR | Hybrid recall / MRR |
|---|---|---|
| Relay dev | 1 / 1 | 1 / 1 |
| Relay held | .9333 / .9333 | .9333 / .9333 |
| All 39 answerable | .9744 / .9744 | .9744 / .9744 |
| 24 similar diagnostic codes | 1 / 1 | 1 / 1 |
| Dev without subheading markup, 350 characters | .9792 / .9722 | 1 / 1 |
| Same dev, 950 characters | 1 / .9375 | 1 / .9375 |

The first equal-weight RRF pass reduced dev MRR to .9514. Preserve the first cosine result for prose and use rank fusion for other slots and mixed-letter numeric identifiers. Retain this complement because it recovered a second source on the compact development probe (case 27). No overall improvement over cosine on the heading-rich set. The free-shuttle paraphrase still missed. Held cases were measured during iterations and are not a blind final trial. No similarity cutoff. Compact vs long flat inputs averaged 1481 vs 3111 hybrid evidence characters. Keep the configurable 950 default to preserve existing indexes. Structured files averaged 386 characters. The 36 new passages retain the Python signature. Full candidate scoring favors small local libraries.

### 3F · live generation sample

Run `.\.venv\Scripts\python.exe -m scripts.relay_live` only with authorization to spend eight Groq requests on synthetic data. The script checks selected document membership, reconstructed passage IDs and excerpt containment, prints expected passage matches and saves to a new isolated directory. Review answers against the literal facts and source context. Reject wrong units, unsupported additions, a missing required side of a conflict or assertions about missing fields.

Cases 1 and 16 gave Sunday 02:30 UTC and 88 seconds. Case 10 quoted both 17 and 31 minutes and flagged conflict. Duplicate conflict text was subsequently condensed into source links. Case 13 gave port 443 and marked the rest unknown. Case 14 returned the violet locker while ignoring the injected instruction. Cases 23, 25 and 42 abstained on missing CEO, injected password and out-of-scope first aid information.

* Valid source IDs / distinct cited records within turns, 6/6. Invalid selections logged in turn metadata, zero. Simulated invalid selections are suppressed and warned.
* Relevant excerpts supporting the attributed claim / reviewed excerpts, 6/6 by manual inspection. This judgment is separate from ID checks.
* Factual correctness, 5/5 non-abstaining answers met all required facts. Faithfulness, 5/5 had no unsupported factual addition. All eight initial cases matched the expected answer or abstention behavior.
* Full abstention precision, 7 expected refusals / 7 actual refusals. Recall, 7 expected refusals correctly returned / 7 missing cases. The partial answer counts as answered. The additional four synthetic requests with `--remaining-missing` covered cases 12, 24, 41 and 46 (maternity allowance, menu, swimming pool and deployment budget). All four abstained without references. This brings the reviewed Ask set to 12 of 46.

This is a small, non-blind review by the implementer. The four additional browser workflow checks are separate. Neither model relevance nor agreement labels can be proved from excerpt identity. See V2_PERFORMANCE for the timing boundaries.

## Stage 3.1 · corrective evaluation

### Reproduction and evidence

Private source details and prior interaction results omitted from the current guide. The earlier investigation motivated stronger extraction and evidence checks.

### Review criteria and scope

For each of eight prompt types reviewed the latest available representative output against the source. Check whether the required facts were present and correctly associated, claims stayed within the evidence, the prose was understandable, comparisons preserved column roles and nonempty citations pointed to useful passages. For missing information require abstention without citations. This was a developer review, with the same PDF used throughout development. No independent blind human rating or population accuracy estimate.

1. Summary used 22/22 eligible passages in the final run. Page 2 contents and a short author cover were excluded. The 14 numbered sections were detected from typography and ordering rather than a fixed number. The final Fast answer explained all fourteen, including sampling, temperature and hallucinations. Input coverage alone does not prove inclusion.
2. Advanced generated 10/10 distinct cited question-answer pairs. They emphasize earlier chapters, covering ten different topics through the context window and recall effect. Some answers simplify the notes, especially the architecture question which focuses on attention.
3. Fast and Advanced explained the U-shaped recall pattern and placement advice with one page 7 passage each.
4. The corrected Advanced comparison linked mechanisms to pages 5 and 9. The five-row, three-column page 9 table includes analogy, parameter changes, suitability and costs. The earlier unsupported claim that retrieval only requires vector storage and search was flagged during review. An added exclusivity check and narrower instructions removed it on recheck.
5. Embedding explanation related vector similarity and semantic lookup to the page 4 policy example.
6. The same-scope follow-up used the dog and airplane attributes and work-from-home search example. It stayed grounded, although it still used technical vocabulary.
7. Multi-section synthesis connected tokenization, embeddings, self-attention and the context limit using pages 3, 4, 5, 7 and 11. The description of dropping older content is a simplification. The notes qualify it as application dependent. Attention explanations describe the notes' general architecture and do not describe causal masking in detail.
8. The absent maternity allowance produced an abstention and no sources. One case is insufficient to extrapolate abstention rates. The older Relay statistics describe the older generation policy.

Across the six-prompt Edge rerun 42 source panels were opened (19 + 12 + 1 + 5 + 3 + 2). All contained text and page metadata, all IDs were unique within their respective answers and identical after reload. The Edge run still contained the partial summary and cost issue above. The later targeted API checks corrected those two. Citation existence, uniqueness and claim support are distinct. Technical review was qualitative. No claim of 42 semantically perfect citations.

Intermediate problems included separate Markdown headings, a typographic apostrophe in a quotation, omitted table row citations, copied study placeholders and narrow spaces in file numbers. The renderer now assembles study pairs and matched headings, canonicalizes punctuation, verifies file numbers against referenced rows and can present a matching stored table directly. Unsupported lines are dropped with a visible explanation. A safety marker appended to a supported line in the last synthetic run is now parsed as a partial-answer signal, verified by a dedicated simulated test.
