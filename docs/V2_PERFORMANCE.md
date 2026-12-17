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
