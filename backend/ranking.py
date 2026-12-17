"""Small, selection-scoped BM25 and reciprocal rank fusion."""

import math
import re
from collections import Counter

STOP = set(
    [
        "a",
        "an",
        "the",
        "and",
        "or",
        "of",
        "to",
        "from",
        "with",
        "for",
        "by",
        "its",
        "in",
        "it",
        "are",
        "at",
        "is",
        "how",
        "what",
        "when",
        "does",
        "do",
        "were",
        "who",
        "which",
        "where",
        "can",
        "be",
        "on",
        "i",
        "my",
        "as",
        "much",
        "many",
        "these",
    ]
)


def tokens(text):
    return [
        w for w in re.findall(r"[\w]+(?:[-.][\w]+)*", text.casefold()) if w not in STOP
    ]


def keyword(q, hits):
    counts = [Counter(tokens(h["section"] + " " + h["text"])) for h in hits]
    frequencies = Counter(word for c in counts for word in c)
    n = len(hits)
    average = sum(c.total() for c in counts) / max(1, n) or 1
    terms = set(tokens(q))
    scores = {}
    for h, c in zip(hits, counts, strict=True):
        norm = 1.2 * (0.25 + 0.75 * c.total() / average)
        score = sum(
            math.log((n + 1) / (frequencies[w] + 0.5)) * 2.2 * c[w] / (c[w] + norm)
            for w in terms
            if c[w]
        )
        if score:
            scores[h["source_id"]] = score
    return sorted(scores, key=scores.get, reverse=True)


def rank(hits, q, k, hybrid=True, balance=False):
    ordered = sorted(hits, key=lambda h: h["distance"])
    if hybrid:
        leader = ordered[:1]
        scores = {h["source_id"]: 1 / (10 + i) for i, h in enumerate(ordered, 1)}
        for i, key in enumerate(keyword(q, hits), 1):
            scores[key] += 1 / (10 + i)
        ordered.sort(key=lambda h: scores[h["source_id"]], reverse=True)
        # Preserve the strongest semantic hit when ordinary prose has weak term overlap.
        if not any(
            any(c.isdigit() for c in w) and any(c.isalpha() for c in w)
            for w in tokens(q)
        ):
            ordered = leader + ordered
    if balance:
        first = {}
        for hit in ordered:
            first.setdefault(hit["doc"], hit)
        ordered = [*first.values(), *ordered]
    out = []
    seen = set()
    for h in ordered:
        fingerprint = (h["doc"], h["section"], " ".join(h["text"].split()))
        if fingerprint not in seen:
            out.append(h)
            seen.add(fingerprint)
        if len(out) == k:
            break
    return out


def contextual(q, prior):
    if prior and (
        len(tokens(q)) <= 3
        or re.search(
            r"\b(it|its|they|their|those|that|them|these|also|what about)\b", q, re.I
        )
    ):
        return q[:900] + "\nPrevious question: " + prior[:500]
    return q
