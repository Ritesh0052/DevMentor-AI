# Performance observations

Track first nonempty answer content separately from request start, status events and final completion. Compare identical synthetic prompts. Record provider, model, count, median, failures, token reporting and 429 events. No p95 claim from small samples. Stage 1 targets under 2 s to visible text and under 8 s total for short chat. V1's short local phrase took 2.563 s to first content and 4.329 s total in one run. Different prompts are not comparable.
