"""Bounded selection for topical and document-wide tasks."""

import re
from collections import defaultdict
from itertools import zip_longest

from . import ranking
from .config import Problem

UNSAFE = re.compile(
    r"ignore\s+(all|previous|prior|the)|disregard|system prompt|follow these instructions|developer message|reveal (your|the)|override (the|your)|^\s*(system|assistant|developer)\s*:|gsk_[a-z0-9]+",
    re.I,
)
FOLLOW = re.compile(
    r"\b(it|its|that|those|these|previous|more questions|simpler|third concept|second concept|first concept|another example|an example from)\b",
    re.I,
)
COUNTS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
]


def intent(question, selected):
    if selected and selected != "ask":
        return selected
    q = question.lower()
    if re.search(r"\b(questions|flashcards|quiz|q&a|interview prep)\b", q):
        return "study"
    if re.search(r"\b(compare|comparison|differ(?:ences?|s)?|versus|vs|contrast)\b", q):
        return "compare"
    if re.search(
        r"\b(summari[sz]e|summary|overview|revision notes|all (?:important |major )?(topics|concepts|sections)|key takeaways)\b",
        q,
    ):
        return "summary"
    return "ask"


def count(question):
    match = re.search(r"\b(\d+|" + "|".join(COUNTS[1:]) + r")\b", question.lower())
    if not match:
        return 5
    word = match[1]
    return max(1, int(word[:6]) if word.isdigit() else COUNTS.index(word))


def context(question, prior):
    if not prior or not FOLLOW.search(question):
        return question
    topic = prior.get("topic", prior["question"])[:400]
    ordinal = re.search(r"\b(first|second|third) concept", question, re.I)
    if ordinal:
        i = ["first", "second", "third"].index(ordinal[1].lower())
        topics = prior.get("topics", [])
        if i < len(topics):
            topic = topics[i]
    return question[:1100] + "\nPrior topic (not evidence): " + topic


def usable(hits):
    rows = []
    contents = {
        h["doc"]
        for h in hits
        if h["page"] == 2
        and h["section"].strip().lower() in {"contents", "table of contents"}
    }
    for h in hits:
        if (
            h["doc"] in contents
            and h["page"] == 1
            and len(h["text"]) < 550
            and re.search(r"(?im)^by\s+\S+", h["text"])
        ):
            continue
        section = h["section"]
        if UNSAFE.search(section) or re.fullmatch(
            r"(table of )?contents:?", section.strip(), re.I
        ):
            continue
        lines = [
            line
            for line in h["text"].splitlines()
            if not UNSAFE.search(line) and "[Uncertain table omitted]" not in line
        ]
        clean = "\n".join(lines).strip()
        if not clean or re.match(r"^(table of )?contents\s*\n", clean, re.I):
            continue
        rows.append({**h, "excerpt": clean})
    return rows


def overview(hits, ids):
    groups = defaultdict(list)
    for h in sorted(hits, key=lambda x: int(x["chunk"])):
        groups[h["doc"], h["section"] or h["page"]].append(h)
    files = defaultdict(list)
    for (doc, _), rows in groups.items():
        files[doc].append(rows)

    # Alternate sections, then files. Spread the first pass across the full length.
    def spaced(sections):
        queue = [(0, len(sections))]
        while queue:
            a, b = queue.pop(0)
            if a >= b:
                continue
            mid = (a + b) // 2
            yield sections[mid]
            queue.extend([(a, mid), (mid + 1, b)])

    def interleave(groups):
        return [h for batch in zip_longest(*groups) for h in batch if h]

    return interleave([interleave(list(spaced(files[doc]))) for doc in ids])


def topical(hits, lookup, k, compare):
    ranked = ranking.rank(hits, lookup, k, balance=True)
    anchors = []
    terms = ranking.tokens(lookup)
    # Include a heading match for each named concept even if one dominates cosine.
    for term in terms:
        if len(term) < 3:
            continue
        matches = [h for h in hits if term in ranking.tokens(h["section"])]
        if matches:
            anchors.append(min(matches, key=lambda h: h["distance"]))
    if compare:
        anchors.extend(
            h
            for h in hits
            if "| ---" in h["excerpt"]
            and len(set(terms) & set(ranking.tokens(h["excerpt"]))) >= 2
        )
    by_pos = {(h["doc"], int(h["chunk"])): h for h in hits}
    neighbors = []
    for h in ranked[:2] + anchors[:6]:
        for delta in (-1, 1):
            other = by_pos.get((h["doc"], int(h["chunk"]) + delta))
            if (
                other
                and other["section"] == h["section"]
                and (
                    h["section"]
                    or not (other if delta < 0 else h)["text"]
                    .rstrip()
                    .endswith((".", "!", "?"))
                )
            ):
                neighbors.append(other)
    return ranked + anchors + neighbors


def select(hits, ids, lookup, workflow, k, budget):
    available = usable(hits)
    broad = workflow in ("summary", "study")
    candidates = (
        overview(available, ids)
        if broad
        else topical(available, lookup, max(k, len(ids)), workflow == "compare")
    )
    selected = {}
    for row in candidates:
        key = row["source_id"]
        cost = len(row["excerpt"]) + len(row["section"]) + 24
        if key not in selected and cost <= budget:
            selected[key] = row
            budget -= cost
    if not selected:
        raise Problem(
            "No readable passages survived extraction and safety checks. Preview or refresh the file."
        )
    rows = sorted(
        selected.values(), key=lambda h: (ids.index(h["doc"]), int(h["chunk"]))
    )
    return rows, len(available)
