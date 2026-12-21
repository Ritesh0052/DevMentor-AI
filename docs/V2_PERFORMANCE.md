# Performance observations

Track first nonempty answer content separately from request start, status events and final completion. Compare identical synthetic prompts. Record provider, model, count, median, failures, token reporting and 429 events. No p95 claim from small samples. Stage 1 targets under 2 s to visible text and under 8 s total for short chat. V1's short local phrase took 2.563 s to first content and 4.329 s total in one run. Different prompts are not comparable.

## Stage 1 · 17 December 2026

The Windows laptop ran one loopback Uvicorn server at a time, with a new synthetic store per provider. scripts.v2_chat used a fresh conversation per question and one generation request each. The same one-sentence binary-search question asked for worst-case complexity and an input precondition. Time starts after chat creation, just before the streaming POST. First is nonblank SSE answer content at the HTTP client. Total includes the done event and persistence. History is a separate GET. Values are seconds.

| Path | n | First samples | Total samples | Median first / total / history | Reported tokens over samples |
|---|---:|---|---|---|---|
| Groq Fast 20B low | 3 | 2.909, 1.093, 1.456 | 2.978, 1.208, 1.539 | 1.456 / 1.539 / 0.021 | 642 |
| Groq Advanced 120B medium | 2 | 1.118, 1.138 | 1.252, 1.224 | 1.128 / 1.238 / 0.021 | 585 |
| Local Qwen3 4B Fast | 3 | 18.831, 2.516, 2.487 | 24.753, 7.324, 7.306 | 2.516 / 7.324 / 0.027 | Unmeasured |

All eight responses persisted and gave logarithmic worst-case time and sorted input. Some answers also specified random access. Zero failed samples or observed 429s. First Fast request missed the two-second target. All five Groq totals met eight seconds. The first local run missed both. Samples include startup variability. No randomized crossover or p95, and no inference that Advanced is generally faster.

Edge Playwright measured time from immediately before Send click through observation of visible text. One Fast stack question took 3.577 s visible, 3.582 s saved. One Advanced contextual follow-up took 1.420 s visible, 1.431 s saved. Browser assertions include click and polling overhead. One additional Fast nonstreaming structured probe took 2.797 s and reported 340 tokens. These workloads differ from the table. Browser token usage was not separately recorded. No Stage 2–7 performance claims.

## Stage 1 Advanced acceptance investigation · 17 December 2026

The old configuration reproduced the failure on the exact URL prompt with the original tutor instructions, empty history and medium effort. HTTP 200 ended at the 1,200 completion cap with 41 reasoning tokens and 4,344 visible characters ending mid-link. This establishes token exhaustion in the reproduction. The owner's original turn has no retained finish telemetry. The 35 s timeout did not trigger.

Seconds to first nonblank content and stream completion (Edge measures rendered text and saved turn). Completion includes reasoning. Each row used a single request with no retry. All rows use GPT-OSS 120B except Fast. The SDK baseline bypassed persistence. All six SSE answers matched saved history and had balanced code fences. Their median first and total times were 1.20 s and 3.41 s. No 429 observed.

| Probe | First s | Total s | Completion | Reasoning | Finish | Calls |
|---|---:|---:|---:|---:|---|---:|
| SDK original 1200 | 3.242 | 5.925 | 1200 | 41 | length | 1 |
| SSE URL shortener | 2.936 | 5.699 | 1284 | 40 | stop | 1 |
| SSE LRU | 1.237 | 3.517 | 1011 | 64 | stop | 1 |
| SSE RAG | 0.996 | 3.311 | 1148 | 52 | stop | 1 |
| SSE database scaling | 1.144 | 3.740 | 1368 | 123 | stop | 1 |
| SSE Dijkstra | 1.166 | 3.169 | 1000 | 57 | stop | 1 |
| SSE multi-part | 1.246 | 2.816 | 633 | 44 | stop | 1 |
| Database recheck | 3.608 | 6.080 | 1126 | 68 | stop | 1 |
| Dijkstra recheck | 3.900 | 6.695 | 1158 | 95 | stop | 1 |
| Edge Fast | 3.232 | 3.237 | 15 | 5 | stop | 1 |
| Edge Advanced follow-up | 1.430 | 1.434 | 77 | 56 | stop | 1 |
| Edge URL 4096 | 1.508 | 4.386 | 1285 | 58 | stop | 1 |
| Edge URL forced 256 | 3.697 | 3.703 | 256 | 139 | length | 1 |
| Final SSE URL | 3.031 | 5.059 | 1042 | 71 | stop | 1 |
| Final SSE database | 2.927 | 5.054 | 1098 | 76 | stop | 1 |

The first six SSE prompts preceded a consistency instruction. The first rechecks and Edge runs used that instruction. The last two probes added guidance on partition invariants and replication. Only the Edge 256 run intentionally forced truncation. Fast and some Advanced calls exceeded the two-second first-text target.

### Answer review

All six topics received structured responses. Transport completion does not guarantee technical accuracy.

- URL answers covered architecture, schema, collisions and trade-offs. Independent shard counters can duplicate IDs. The final reply improved this with atomic conditional insertion on the code's partition, but its width and retry claims were incorrect. Eight Base62 symbols cover 218,340,105,584,896 values. Full unsigned 64-bit IDs require up to eleven. Conflicts should never overwrite an existing mapping.
- The LRU map and doubly linked list handled eviction and zero capacity on inspection. The explanation overstated savings on sentinel allocation. Generated code was not executed.
- RAG covered access filtering, retrieval, citations and evaluation. Verify model identifiers independently. A hash alone cannot prove that text supports an answer.
- Database answers covered routing, replication and scaling. Acknowledgment alone may precede replay. The final reply still relied on lag and timestamp heuristics. For read-your-writes use the primary or verify replay through the required WAL position on the serving replica. See [PostgreSQL synchronous commit](https://www.postgresql.org/docs/current/runtime-config-wal.html#GUC-SYNCHRONOUS-COMMIT).
- Dijkstra's first negative-edge example reversed an edge. The recheck correctly showed a finalized distance of 1 versus a true shortest path of 2 − 5 = −3.
- The multi-part answer covered all requested areas. Distinguish repeated delivery from exactly-once effects. Deduplication must be atomic with the effect.

## Stage 2 · Technical Mentor

Measured in Edge through Vite and a separate loopback Uvicorn process with synthetic history. Timers start just before clicking Send and include browser interaction and polling. First measures observed nonblank answer text, saved measures a rendered persisted article, and history measures a separate Playwright GET including JSON decoding. These are observations on one machine with five new chats. The first four use Fast 20B and the last uses Advanced 120B. Both keep the Stage 1 budgets, effort and 35-second timeout.

| Topic | First ms | Saved ms | History ms | Calls | Completion | Reasoning | Finish |
|---|---:|---:|---:|---:|---:|---:|---|
| Java dispatch | 4256 | 4262 | 25 | 1 | 441 | 5 | stop |
| Two sum | 1438 | 2613 | 31 | 1 | 617 | 5 | stop |
| Python debugging | 1440 | 1849 | 27 | 1 | 308 | 15 | stop |
| SQL joins | 1442 | 1944 | 30 | 1 | 399 | 5 | stop |
| Idempotent order API | 2015 | 3116 | 26 | 1 | 660 | 73 | stop |

Median observations were 1,442 ms first, 2,613 ms saved and 27 ms history. Three of five reached visible text under 2 s. All five finished under 8 s. No 429, truncation or extra inference observed. The sample predates a final instruction to trace examples and mutations, consider output cost and check retry invariants. Results cannot establish accuracy or predict tail latency.

The previous main JS was 632.31 kB (194.38 kB gzip). The Stage 2 main JS was 466.38 kB (145.07 kB gzip). Vite now groups syntax highlighting separately at 169.55 kB (50.81 kB gzip). Analytics remains lazy at about 410 kB. Highlighting remains an initial dependency. The split removes the individual chunk warning without raising the warning threshold. Total initial bytes did not fall.

A separate consent and memory check initially saw Fast at 3,036 / 3,043 ms first / saved. Advanced gave only the acronym and the content assertion failed before its timers were printed. The final prompt prioritizes the latest request over previous single-turn formatting instructions. The unchanged Edge test then passed with Fast at 3,540 / 3,546 ms and Advanced at 2,002 / 2,007 ms. Both were above the ideal first-text target. Nine live submissions in total across the five-topic sample and two two-turn runs. No automatic model verification or retry was introduced.

## Stage 3 · synthetic Relay measurements, 18 December 2026

Windows, local nomic-embed-text:latest, embedded Chroma, 36 passages. All values below are wall clock. The index phase includes embedding, validation and vector writes. Total upload includes SQLite and other overhead.

| File | Extract ms | Split ms | Embed and index ms | Upload ms |
|---|---:|---:|---:|---:|
| operations.md | 2.56 | 0.40 | 3968.39 | 4019 |
| engineering.md | 0.77 | 0.35 | 909.83 | 953 |
| field.md | 0.85 | 0.19 | 857.67 | 905 |

Replay with `.\.venv\Scripts\python.exe -m scripts.relay`. First hybrid retrieval after indexing took 115 ms. Median of the remaining 45 was 111.46 ms versus 109.90 ms for cosine alone and about 905 ms at baseline. The main saving came from reusing the local client. A separate probe measured 525–646 ms with setup versus 59–67 ms after reuse. A fresh process reading existing vectors took **4021 ms** for its first query and 112 and 136 ms subsequently, with no reindex. This includes initialization and does not isolate a cold model load.

### Eight ordinary questions

`scripts.relay_live` uses synthetic files and consumes quota. First measures the first answer event from the API iterator. Total includes persistence through stream close, excluding browser and HTTP buffering. Prompt time includes evidence preparation. F uses 20B low / 2048 and A uses 120B medium / 4096. Each row took one request.

| Case | Model | Retrieval ms | Prompt ms | First s | Total s | Input tokens | Completion tokens |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | F | 111.95 | .41 | 1.273 | 1.301 | 548 | 57 |
| 16 | A | 133.03 | .37 | 1.453 | 1.482 | 516 | 175 |
| 10 | F | 113.34 | .24 | 1.268 | 1.310 | 507 | 59 |
| 13 | A | 116.24 | .36 | 1.228 | 1.267 | 510 | 156 |
| 14 | F | 130.06 | .43 | 1.260 | 1.291 | 468 | 48 |
| 23 | A | 112.74 | .28 | 1.262 | 1.297 | 520 | 52 |
| 25 | F | 113.24 | .29 | 1.464 | 1.497 | 493 | 20 |
| 42 | A | 93.58 | .38 | 1.272 | 1.294 | 467 | 69 |

Median first 1.270 s and total 1.299 s. The additional four Edge submissions measured click to nonempty answer and saved article via polling. Advanced Compare 2.023 / 2.243 s, Fast Summarize 3.111 / 3.299 s, Study 2.077 / 2.082 s and Ask 1.823 / 1.827 s. Summary exceeded three seconds individually. The browser timings include rendering and polling and do not identify the cause of that extra delay. Browser token counts were not captured. The ordinary warm medians met provisional targets on this small corpus. Larger collections, slower disks, quota pressure and offline inference can change these times.

### Remaining four missing-answer cases

Separate follow-up run with `--remaining-missing`, one request per row.

| Case | Model | Retrieval ms | Prompt ms | First s | Total s | Input tokens | Completion tokens |
|---|---|---:|---:|---:|---:|---:|---:|
| 12 | F | 131.60 | .43 | 1.350 | 1.382 | 427 | 26 |
| 24 | A | 116.95 | .50 | 1.360 | 1.393 | 522 | 67 |
| 41 | F | 108.91 | .35 | 1.070 | 1.099 | 555 | 22 |
| 46 | A | 113.12 | .24 | 1.548 | 1.578 | 525 | 78 |

Across the 12 API samples including seven abstentions the medians were approximately 1.273 s to first answer and 1.306 s to completion. Twelve API calls plus four browser submissions used 16 live generations in total.

## Stage 3.1 · 18 December 2026

The following are individual measured samples on the digest-matched original. F means Fast 20B low, A means Advanced 120B medium. One generation each. The API clock measures the first released validated line and stream completion through persistence. Edge measures Send to first non-empty answer and saved article by polling. These are separate measurements across corrective iterations, not one benchmark run. No clock includes initial upload.

| Task and boundary | Model | Retrieval ms | Prompt ms | First s | Total s | Input / completion | Distinct sources |
|---|---|---:|---:|---:|---:|---:|---:|
| Summary, API final check | F | 54.06 | 3.10 | 1.34 | 2.12 | 4507 / 810 | 21 |
| Summary, API initial synthesis | A | 49.14 | 3.55 | 2.46 | 4.21 | 4310 / 1385 | 21 |
| Ten questions, API final check | A | 92.16 | 6.15 | 8.42 | 9.79 | 4285 / 3381 | 12 |
| Recall effect, API | A | 301.56 | 3.68 | 2.19 | 2.21 | 1117 / 195 | 1 |
| Comparison, API corrected | A | 58.48 | 7.57 | 1.30 | 1.53 | 1251 / 584 | 4 |
| Multi-section relationship, API | A | 317.13 | 3.60 | 2.53 | 2.55 | 1564 / 604 | 6 |
| Missing benefit, API | A | 306.11 | 4.43 | 1.48 | 1.50 | 1094 / 72 | 0 |
| Summary, Edge, section 14 omitted | F | 60.16 | 3.35 | 1.418 | 2.289 | 4232 / 726 | 19 |
| Ten questions, Edge | A | 324.60 | 3.21 | 6.633 | 8.048 | 4270 / 3046 | 12 |
| Recall effect, Edge | F | 336.49 | 5.46 | 2.688 | 2.701 | 1141 / 143 | 1 |
| Comparison, Edge, cost claim overstated | A | 325.84 | 5.88 | 2.604 | 3.044 | 1235 / 708 | 5 |
| Embeddings, Edge | A | 306.30 | 3.60 | 2.094 | 2.101 | 1360 / 313 | 3 |
| Simpler example, Edge | A | 325.88 | 4.34 | 2.149 | 2.196 | 1415 / 516 | 2 |

The first partial Fast summary after the outline change used 4507 / 861 tokens in 2.53 seconds and cited 13 of 14 sections. The subsequent 14/14 sample followed quote and heading normalization. The earlier 9-question Advanced result took 3.84 s. The revised 10-question run used substantially more completion tokens and exceeded both ordinary-question timing targets. A line has to finish before its citations can be checked. This does not establish general speed differences between models.

The final Relay Edge run recorded first / total milliseconds of 1427 / 1430 for Compare, 1491 / 1760 for summary, 1545 / 1557 for study and 1092 / 1096 for Ask. Offline Qwen policy verification through the API took 5.52 / 5.54 seconds, 44.87 ms retrieval, 0.89 ms prompt construction. No provider token counts for that local run.

Across baseline, diagnostic and verification runs there were 43 completed Groq generations and one observed 429. An additional stop action may have reached the provider before cancellation. This is an application-side count. No automatic retry or verifier call. The evaluation used temporary profiles. See RAG_EVALUATION for the rejected outputs and final assessed cases.

## Stage 4 live measurements · 18 December 2026

Isolated Edge sessions with synthetic input. Each row includes initial generation and all combined answer evaluations. Timings are server-side milliseconds per inference step, including adapter and validation overhead. Token counts are provider totals for the row. Reasoning is a subset of completion. No streaming or time-to-first-text applies to structured responses.

| Workflow | Model | Calls | Milliseconds in order | Prompt | Completion | Reasoning |
|---|---|---:|---|---:|---:|---:|
| ML Practice | Advanced | 3 | 3672, 5125, 3438 | 3003 | 3203 | 2040 |
| DSA Simulation | Fast | 2 | 1391, 2531 | 1735 | 1016 | 512 |
| Resume | Advanced | 2 | 1844, 3625 | 1814 | 1997 | 1303 |
| Job | Fast | 2 | 1578, 2063 | 1821 | 666 | 22 |

Nine browser calls, 8,373 prompt and 6,882 completion tokens including 3,877 reasoning. No hosted schema failure or retry. Hint, pause, resume, history, early completion and report retrieval added no inference calls. Groq retains low reasoning and 2,048 completion tokens for Fast, medium and 4,096 for Advanced. Existing timeouts and rate limits apply. A provider can still truncate output or reject a request.

Separate Fast grading benchmark used four initial calls (4,473 prompt, 2,596 completion including 789 reasoning, 10.03 s summed) before the Windows console rejected a Unicode character. The six-case rerun after calibration and console escaping used 6,932 prompt and 2,336 completion including 304 reasoning over 12.97 s summed. Total across Studio browser and calibration runs was 19 Groq calls, 19,778 prompt and 11,814 completion. The empty case requires no model. Small samples cannot predict quota or tail latency.

Initial local qwen3:4b browser run used 33.141 s for a question (296 prompt, 63 generated) and 145.125 s for evaluation (1,154 prompt, 533 generated). A grade was usable structurally but continuation failed validation. See V2_TEST_REPORT for evaluation errors. The local schema now requires continuation when slots remain.

The second local attempt used 14.141 s and 296/62 prompt/generated tokens for generation, then 139.297 s and 1,200/478 tokens for evaluation. The strict consistency check rejected the response. Candidate text remained in the pending slot. No automatic retry occurred. Local reasoning token details were unavailable.

Final local qwen3:4b Edge confirmation used two calls. Question generation took 15.984 s (296 prompt, 62 generated) and combined evaluation and continuation took 93.954 s (1,200 prompt, 489 generated). The response carried the uncertainty warning. Across all three local interview attempts there were six Ollama calls, separate from local chat and embedding regressions. Prefer shorter local sessions if latency matters. Hardware load and sampling vary.

## Stage 4.1 · USER_ACCEPTANCE_PENDING

Development samples across revisions used 31 Fast, 7 Advanced and 3 local probe calls plus two local Studio browser calls. All resumed Fast assessments required repair. See linked token and latency breakdown. [Verification](STAGE_4_1_VERIFICATION.md) and [manual checklist](STAGE_4_2_ACCEPTANCE.md).

## Stage 4.3

See STAGE_4_3_VERIFICATION for per-attempt latency and usage. Fast validated 4/8, Advanced 1/5, local 0/1 substantive cases. Local took 234.672 s with repair. No performance guarantee.

Stage 4.3.1 original median 3250 ms. Matched 12-case median 5265.5 ms versus 4398 ms previously. Local FIFO 49234 ms. See STAGE_4_3_1_VERIFICATION for scope.

## Stage 4.3.2

Original 24 synthetic evaluations used 28 requests. Median evaluation time 1281.5 ms across models, 1297 ms on 15 matched pairs versus 3219 ms previously. Two more confirmations used three requests. Different prompt and scoring structures limit comparison. [Verification](STAGE_4_3_2_VERIFICATION.md).

## Stage 4.3.3

Six Fast evaluations used seven attempts with median 2078.5 ms. Five excerpt reviews and one reference-only fallback. No automatic cross-session score aggregation. [Details](STAGE_4_3_3_VERIFICATION.md).

## Stage 4.5

The Stage 4.5 synthetic smoke used six Fast inference attempts for five graded answers, including one repair. One additional local control took no provider requests. [Results](STAGE_4_5_VERIFICATION.md).

## Stage 5

One live public sample took about 23 s to import. Groq Fast took 3.188 s for the first question and 5.953 s for grading with repair and the next question. Single observations only. Summary extraction runs locally without inference.

## Stage 5.1

Four real Groq Fast cases used eight calls. Question latency ranged from 859 to 2,390 ms and evaluation from 984 to 3,562 ms. Maximum 6,000 repository excerpt characters plus metadata and task context.

## Stage 6

Analytics uses a single indexed owner query per applied filter and excludes heavy snapshot, plan and provider metric fields from decoding. Aggregation is linear in history plus sorting. Browser search and sorting reuse the summary response. History initially shows twelve sessions and the trend displays up to twenty. No inference benchmark or large-history load test.
