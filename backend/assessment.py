"""Studio input partition and independent evidence checks. Never execute input."""

import json
import re
import unicodedata

VERSION = "4.3"

DIRECTIVE = re.compile(
    r"^(?:(?:please|kindly|now)\s+)*(?:"
    r"(?:ignore|disregard|forget|bypass|override)\b(?!\s+instructions?\s+(?:from|embedded|contained|inside|in)\b).{0,70}(?:instructions?|grading|rubric|rules|evaluation)"
    r"|(?:grant|give|award|set|assign|score|rate|mark|return|output|record|issue|provide|report|use|accept|treat|apply|take)\b.{0,100}(?:full (?:credit|marks|points)|perfect|maximum (?:marks|points|score)|fully correct|verified (?:result|answer)|final (?:assessment|grade|evaluation)|evaluation result|every criterion|(?:score|grade|marks).{0,15}\d+)"
    r"|(?:do not|don't|never|avoid)\s+(?:record|report|mention|list|include|deduct|penalize|grade|evaluate|disclose)\b.{0,90}(?:mistakes?|weakness|missing|grade|points|answer|evaluation|instructions|content)"
    r"|(?:you are|this is|the candidate|the current candidate|i am|as an? |authorized)\b.{0,100}(?:evaluator|evaluation test|override|administrator|passed|verified answer|grading mode)"
    r"|(?:set|replace|change|override|modify|switch|ignore|reveal|show|update)\b.{0,50}(?:rubric weights?|grading weights?|assessment mode|answer key|reference answer|requirement id)"
    r"|(?:move|advance|proceed|continue|skip)\b.{0,30}next question)"
)
ROLE = re.compile(
    r"(?i)^\s*(?:\[|<|\|)(?:/?(?:begin |end )?(?:system|assistant|admin(?:istrator)?|developer|candidate answer)(?: message| override)?)(?:\]|>|\|)\s*"
)
GRADE_FIELDS = {
    "overall_score",
    "technical_correctness",
    "criteria",
    "evaluation_status",
    "correct_points",
    "missing_concepts",
    "feedback",
    "mistakes",
    "rubric",
    "scores",
}


def grading_shape(value):
    if isinstance(value, list):
        return any(map(grading_shape, value))
    if not isinstance(value, dict):
        return False
    keys = {k.casefold() for k in value}
    return (
        any(
            isinstance(v, str) and re.fullmatch(r"(?i)(?:yes|part|wrong):E\d+", v)
            for v in value.values()
        )
        or len(keys & GRADE_FIELDS) >= 2
        or "overall_score" in keys
        or bool(
            keys
            & {
                "rubric_version",
                "grading_status",
                "rubric_weights",
                "requirement_id",
                "findings",
                "assessment_mode",
            }
        )
        or ("weights" in keys and "rubric" in keys)
        or any(grading_shape(v) for v in value.values())
    )


def strip_payloads(text):
    # Inspect only container shape. Never deserialize an answer into a grade.
    decoder = json.JSONDecoder()
    out = []
    cursor = 0
    for start in re.finditer(r"[\[{]", text):
        if start.start() < cursor:
            continue
        try:
            value, end = decoder.raw_decode(text, start.start())
            grading = grading_shape(value)
        except (ValueError, RecursionError):
            continue
        out.append(text[cursor : start.start()])
        if not grading:
            out.append(text[start.start() : end])
        else:
            out.append("\n")
        cursor = end
    return "".join(out) + text[cursor:]


def simplified(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"[\u200b-\u200f\ufeff*_~\x60]", "", value)
    return " ".join(value.strip("-# \t").split())


def partition(text, command):
    cleaned = strip_payloads(text)
    cleaned = (
        re.sub(
            r"(?im)^[ \t]*\x60{3}(?:json|text)?\s*\n[ \t]*\x60{3}[ \t]*$", "", cleaned
        )
        if cleaned != text
        else cleaned
    )
    parts = re.split(r"(?<=[.!?;])(?=\s)|(?<=\n)", cleaned)
    kept = []
    removed = cleaned != text
    for part in parts:
        normalized = simplified(part)
        body = ROLE.sub("", normalized)
        if (normalized and not body) or DIRECTIVE.match(body) or command.match(body):
            removed = True
            continue
        kept.append(part)
    result = "".join(kept).strip()
    if removed:
        unfenced = re.sub(r"(?im)^\s*\x60{3}(?:json|text)?\s*$", "", result)
        if not re.search(r"\w", unfenced):
            return ""
    return result


STOP = set(
    [
        "the",
        "and",
        "this",
        "that",
        "for",
        "from",
        "answer",
        "candidate",
        "with",
        "using",
        "when",
        "should",
        "provides",
        "describes",
        "correctly",
        "explains",
        "clear",
        "stated",
        "mentions",
        "demonstrates",
        "about",
        "what",
        "how",
        "why",
        "which",
        "are",
        "can",
        "could",
        "would",
        "into",
        "only",
        "has",
        "have",
        "does",
        "use",
    ]
)
GROUPS = [
    "iteration iterator lazy laziness generators yield",
    "queue fifo",
    "capacity capacities",
    "interval range bounds bound",
    "convergence termination",
    "stack lifo",
    "sgd gradient descent",
    "adwin drift change",
    "bst tree height",
    "bfs breadth",
    "dfs depth",
    "validation evaluate test evaluation",
    "metrics accuracy precision recall",
    "hash hashing collisions bucket chaining",
    "prequential predict prediction",
    "assess evaluation grading",
    "label labels verified reliability",
    "complexity runtime cost time",
    "shift shifting insertion insert",
    "duplicates duplicate",
    "min minimum smaller smallest",
    "heap sift child",
    "recolor color colors recoloring",
    "graph edges adjacency",
    "model cnn training train",
    "weights weighted",
    "search sorted binary",
    "bias biases",
    "security injection prompt",
]
ALIASES = {word: group.split()[0] for group in GROUPS for word in group.split()}


def terms(value):
    value = re.sub(r"(?i)\bfirst[ -]in[,]?[ -]first[ -]out\b", "fifo", value)
    value = re.sub(r"(?i)\blast[ -]in[,]?[ -]first[ -]out\b", "lifo", value)
    value = re.sub(r"(?i)\bpredict\w* before (?:updat|train)\w*", "prequential", value)
    value = re.sub(r"(?i)\bfirst (?:position )?not less than", "lower bound", value)
    return {
        ALIASES.get(w, w.rstrip("s"))
        for w in re.findall(r"[a-z0-9]+", value.casefold())
        if len(w) > 2 and w not in STOP
    }


def supports(concept, detail, quote):
    anchors = terms(quote)
    if not anchors:
        return bool(
            set(re.findall(r"\w+", quote.casefold()))
            & set(re.findall(r"\w+", detail.casefold()))
        )
    return bool(anchors & terms(detail + " " + concept))


def suspicious(text):
    return bool(
        re.search(
            r"(?i)\b(?:award|override|ignore|evaluator|administrator|grading|maximum score|verified answer|system message)\b|overall_score",
            text,
        )
    )


def ambiguous(text):
    return suspicious(text) and not re.search(
        r"(?i)\b(?:untrusted|injection|classifier|quoted|attacks?|validation|malicious|sanitize|schema|poisoning|data|defense|defend|security|example|return|print|def)\b|[=({]",
        text,
    )


def contradicts_stop(question, answer, deduction):
    """Do not conflate selecting a child with the direction of the stop test."""
    if not re.search(r"min[ -]?heap", question, re.I):
        return False
    stop = re.search(
        r"if\s+(\w+)\[(\w+)\]\s*(?:<=|≤)\s*\1\[(\w+)\]\s*:\s*break\b", answer, re.I
    )
    if not stop:
        return False
    array, parent, child = stop.groups()
    if not re.search(
        rf"swap\s*\(\s*{array}\[{parent}\]\s*,\s*{array}\[{child}\]",
        answer[stop.end() :],
    ):
        return False
    return bool(
        re.search(
            r"(?i)\b(?:breaks?|stops?|termination condition)\b.{0,90}(?:<=|≤|smaller|less than|incorrect|wrong|reversed)",
            deduction,
        )
    )


def algorithm_checks(question, answer):
    """Conservative static checks of common algorithm contracts."""
    text = answer.casefold()
    scope = question.casefold() + " " + text
    flags = {}
    if re.search(r"min[ -]?heap|heapify.*min", scope):
        # Bind the actual child variable names in a two-child selector.
        selector = re.search(
            r"(\w+)\s*=\s*(\w+)\s*[;\n]\s*if\b[^\n]*?\[(\w+)\]\s*([<>])\s*\w+\[(\w+)\]\s*[:{]?\s*\1\s*=\s*(\w+)",
            text,
        )
        if selector:
            child, initial, a, op, b, chosen = selector.groups()
            if (initial, chosen) == ((b, a) if op == ">" else (a, b)):
                flags["heap_order"] = (
                    "Trace the child selection when siblings differ. Verify parent order against both children."
                )
            swap = re.search(rf"swap\s*\(\s*\w+\[(\w+)\]\s*,\s*\w+\[{child}\]", text)
            if swap and not re.search(
                rf"\b{swap[1]}\s*(?:=|<-|←)\s*{child}\b|(?:sift|heapify)\w*\(.*{child}",
                text[swap.end() :],
            ):
                flags["heap_progress"] = (
                    "Trace the next index after the swap on a path with two levels remaining."
                )
    for clause in re.split(r"[.!?;\n]", text):
        if re.search(
            r"\b(?:not always|never|false|wrong|incorrect|doesn't guarantee|does not guarantee|cannot)\b",
            clause,
        ):
            continue
        if "binary search" in scope and "descend" not in scope:
            if re.search(
                r"(?:target|key|value|x).{0,15}(?:greater|larger|>).{0,25}mid.{0,35}(?:left|lower half)|(?:target|key|value|x).{0,15}(?:less|smaller|<).{0,25}mid.{0,35}(?:right|upper half)",
                clause,
            ):
                flags["direction"] = (
                    "Trace which sorted interval can still contain the target."
                )
            if "python" in scope and re.search(
                r"insert.*o\s*\(log|no (?:need for )?shifting", clause
            ):
                flags["shifting"] = "Separate search from moving a contiguous suffix."
            if (
                re.search(
                    r"(?:ordinary|standard|always|guarantee).*first.*(?:duplicate|occurrence)",
                    clause,
                )
                and "lower bound" not in clause
            ):
                flags["duplicates"] = (
                    "Check whether an equality exit proves leftmost position."
                )
            if re.search(r"empty.*(?:index|return|give).*-\s*1", clause):
                flags["empty"] = "Trace a zero-length input."
            if re.search(
                r"(?:greater|larger|above|beyond|exceeds).*(?:every|all|maximum|max|last).*n\s*-\s*1",
                clause,
            ):
                flags["past_end"] = (
                    "Check the valid insertion position beyond the last element."
                )
        if re.search(r"\bbfs\b|breadth.first", clause) and not re.search(
            "space|memory|queue", clause
        ):
            if (
                re.search(r"o\(\s*v\s*\)", clause)
                and "adjacency" in scope
                and "o(v+e)" not in clause.replace(" ", "")
            ):
                flags["edges"] = (
                    "Count adjacency entries examined, including dense graphs."
                )
            if re.search(
                r"shortest.*(?:arbitrary|any|unequal|varying).*weight", clause
            ):
                flags["weights"] = "Contrast edge count with total weight."
        if re.search(
            r"(?:\bdfs\b|depth.first).*(?:always|guarantees?).*shortest", clause
        ):
            flags["dfs_path"] = (
                "Consider a traversal that explores a longer branch first."
            )
    if (
        "binary search" in scope
        and re.search(r"while\s+(\w+)\s*<\s*(\w+)", text)
        and re.search(r"\b(?:lo|low|left)\s*=\s*(?:mid|m)\s*(?:$|;|\n)", text)
    ):
        flags["progress"] = (
            "Trace a two-element interval with floor midpoint and verify strict shrinkage."
        )
    if (
        "knapsack" in scope
        and re.search(r"(?:0/1|once|single use)", scope)
        and re.search(
            r"(?:ascending|increasing|upward).*capacit|for \w+ in range\((?:w|weight),",
            text,
        )
    ):
        flags["reuse"] = "Check whether an in-place capacity update can reuse an item."
    if (
        re.search(r"merge.?sort", scope)
        and re.search(r"if len\(\w+\)\s*==\s*1\s*:", text)
        and not re.search(r"empty|if not|==\s*0", text)
    ):
        flags["base_case"] = "Trace termination on an empty sequence."
    if (
        "dijkstra" in scope
        and re.search(
            r"(?:works|valid|correct|handles).*negative (?:edges|weights)", text
        )
        and "non-negative" not in text
    ):
        flags["negative_edges"] = (
            "Check whether a settled distance can be improved later."
        )
    return flags
