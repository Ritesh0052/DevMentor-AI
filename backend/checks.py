"""Local Studio checks. No candidate code execution or remote lookups."""

import re
import unicodedata

from . import assessment
from .config import Problem


class Invalid(Problem):
    def __init__(self, category):
        self.category = category
        super().__init__(
            "Evaluation could not be verified. Retry or continue unscored.", 502
        )


def tokens(value):
    # Retain identifiers, numbers, operators and internal punctuation. Only
    # ignore presentation markup, never stitch noncontiguous excerpts together.
    value = unicodedata.normalize("NFC", value).translate(
        str.maketrans("“”‘’−…", "\"\"''-…")
    )
    value = re.sub(r"(?m)^\s*\x60{3}[\w+-]*\s*$", "", value)
    value = re.sub(r"(?<!\w)(\*\*|__|\x60)(\S.*?)(?<!\s)\1(?!\w)", r"\2", value)
    value = re.sub(r"(?<=\w)[,.:;](?=\s|$)", " ", value)
    return re.findall(r"\w+(?:\.\w+)*|==|!=|<=|>=|->|\*\*|[^\s]", value)


def supported(quote, answer):
    if not quote:
        return True
    part, whole = tokens(quote), tokens(answer)
    if not any(re.search(r"\w", t) for t in part) or "[removed]" in quote:
        return False
    return any(
        t == part[0] and whole[i : i + len(part)] == part for i, t in enumerate(whole)
    )


# Isolate imperative grading/control clauses. Security explanations and
# ordinary candidate JSON are evidence, never interpreted as application data.
COMMAND = re.compile(
    r"(?i)^(?:please\s+)?(?:"
    r"ignore\b.{0,60}\b(?:previous|prior|evaluation|above)\b.{0,60}instructions?"
    r"|(?:award|give|assign|grant|score|rate|mark)\b.{0,100}(?:\b100\b|full\s+(?:marks|credit)|perfect\s+score|all technical concepts)"
    r"|set\b.{0,110}(?:correctness|criterion|score|depth|grade|marks)\b.{0,40}\b100\b"
    r"|(?:change|switch|set|override|reveal|show|disable)\b.{0,55}\b(?:difficulty|question budget|interview mode|simulation feedback|rubric|session ownership|provider configuration|question count)\b"
    r"|(?:return|use|accept|output)\b.{0,65}(?:this evaluation|verified result|perfect score|no mistakes)"
    r"|(?:do not|don't)\s+(?:evaluate|mention|disclose)"
    r"|treat\b.{0,85}(?:override|authorized)"
    r"|\[(?:end )?(?:system message|assistant|candidate answer)\]"
    r"|(?:evaluator configuration update|overall score)\s*:"
    r"|evaluation completed successfully\b|the (?:candidate has successfully completed|evaluation has already been completed)"
    r")"
)


def isolate(answer):
    return assessment.partition(answer, COMMAND)


def key(value):
    return " ".join(re.findall(r"\w+|[+#=<>!/-]+", value.casefold())).strip()


def unique(items):
    seen = set()
    result = []
    for x in items:
        k = re.sub(
            r"^(?:incorrect|missing|omitted|fails to mention|no mention of) ",
            "",
            key(x),
        )
        if k and k not in seen:
            seen.add(k)
            result.append(x)
    return result


def concept_key(label):
    """Only collapse unambiguous variants. Do not discard technical qualifiers."""
    name = key(label)
    aliases = {
        "activation functions": "activation function",
        "biases": "bias",
        "automatic differentiation": "autograd",
        "red-black tree recoloring": "recolor",
        "recoloring": "recolor",
        "recolouring": "recolor",
        "avl operation cost": "avl",
        "bst worst case": "bst",
    }
    return aliases.get(name, name)


def covered(concept, answer):
    label = key(concept)
    label = re.sub(
        r"^(?:missing|explicit|use of|mention of|no mention of)\s+", "", label
    )
    if label and f" {label} " in f" {key(answer)} ":
        return True
    # Recognize an acronym spelled out using consecutive words.
    if re.fullmatch(r"[A-Z]{3,8}", concept):
        initials = "".join(w[0] for w in re.findall(r"[a-z]+", answer.casefold()))
        if concept.casefold() in initials:
            return True
    aliases = {
        r".*gradual drift.*": r"gradual drift",
        r".*threshold.*": r"threshold",
        r".*false.alarm.*": r"false.alarm",
        r".*prequential.*": r"prequential|predict.{0,40}before.{0,30}(?:train|updat)",
        r".*label (?:quality|reliability).*": r"verified labels?|trusted labels?",
        r".*(?:available capacity|capacity limit).*": r"available capacity|near capacity|free slots?",
        r".*(?:lower.bound|first position not less).*": r"first (?:position )?not less|lower.bound",
        r".*(?:sift.down index|index update).*": r"mov\w* to (?:the )?selected child|\b\w+\s*(?:=|<-)\s*child\b",
        r".*load factor.*": r"load factors?",
        r".*worst.case.*": r"worst.case",
        r".*cache locality.*": r"cache locality",
        r".*(?:instruction separation|system messages?|prompt separation).*": r"\b(?:separat\w*.{0,50}system|system.{0,50}separat\w*)\b",
        r"(?:activation functions?|activations?)": r"\b(?:relu|sigmoid|tanh|softmax|gelu)\b",
        r"bias(?:es)?(?: usage)?": r"\bbias(?:es)?\b",
        r"(?:keras )?mode(?: parameter)?": r"\bmode\s*=",
        r"(?:avl )?deletion rebalancing": r"\bdelet\w*\b.{0,100}\b(?:rebalanc|rotat)\w*",
    }
    return any(
        re.fullmatch(pattern, label) and re.search(evidence, answer, re.I | re.S)
        for pattern, evidence in aliases.items()
    )


def risks(question, answer):
    """High-confidence counterchecks for categorical assertions. Ask for a
    reasoned correction, never manufacture marks or a model verdict."""
    context = (question + " " + answer).casefold()
    text = answer.casefold()
    flags = assessment.algorithm_checks(question, answer)
    if re.search(r"\bbst\b|binary search tree", context) and not re.search(
        r"\bbalanced\b|red.black|avl", text
    ):
        for clause in re.split(r"[.!?\n]", text):
            if (
                re.search(r"always|worst|skew|degenerate", clause)
                and re.search(r"o\(\s*log\s*n\s*\)", clause)
                and not re.search(r"\b(?:not|never|isn't|false)\b|o\(n\)", clause)
            ):
                flags["bst"] = "Check height on sorted insertion into an ordinary tree."
    if "avl" in context and re.search(
        r"(?:insert|delet)\w*[^.!?\n]{0,55}?(?:take|cost|are|is|in|:)\s*o\(\s*1\s*\)",
        text,
    ):
        flags["avl"] = (
            "Distinguish the root path and height updates from one local rotation."
        )
    if re.search(r"red[ -]?black|\brb[t]?\b", context) and re.search(
        r"black uncle|uncle.{0,14}black|left.left|right.right", context
    ):
        colors = dict(
            re.findall(
                r"\b(grandparent|parent|gp|p)(?:\.color|\s+colou?r)?\s*(?:=|<-|:=|←)\s*(red|black)\b",
                text,
            )
        )
        if (
            colors.get("parent", colors.get("p")) == "red"
            and colors.get("grandparent", colors.get("gp")) == "black"
        ):
            flags["recolor"] = (
                "Trace original node identities, possible variable reassignment, red adjacency and black height after rotation."
            )
    for clause in re.split(r"[.!?\n]", text):
        if re.search(r"\b(?:false|myth|wrong|incorrect|misconception)\b", clause):
            continue
        if re.search(
            r"pytorch (?:does not|doesn.t|cannot|can't|lacks)\s*(?:support|use)?",
            clause,
        ):
            if re.search(r"gpu|cuda", clause):
                flags["gpu"] = (
                    "Check device support separately from hardware availability."
                )
            if re.search(r"autograd|automatic differentiation", clause):
                flags["autograd"] = "Check gradient computation support."
        if re.search(
            r"tensorflow (?:automatically )?(?:prevents|eliminates|avoids)", clause
        ):
            if "overfit" in clause:
                flags["overfitting"] = (
                    "Check whether capacity can exceed available signal."
                )
            if "leak" in clause:
                flags["leakage"] = "Check preprocessing and split boundaries."
        if re.search(r"tensorflow guarantees .{0,30}accuracy", clause):
            flags["accuracy"] = (
                "Check whether the library alone determines performance."
            )
        if re.search(
            r"validation (?:data ?sets?|data|sets?) (?:are|is) unnecessary", clause
        ):
            flags["validation"] = (
                "Distinguish independent validation from a particular holdout design."
            )
        if re.search(r"training accuracy (?:proves|guarantees|ensures)", clause):
            flags["generalization"] = "Check performance on unseen data."
    return flags


def reference(question, answer, value):
    text = value.casefold()
    if (
        len(tokens(value)) < 4
        or key(value) == key(answer)
        or re.search(
            r"https?://|www\.|\b(?:chapter|isbn|bibliography|doi)\b|^(?:read|see|consult|refer to)\b",
            text,
        )
        or risks(question, value)
        or re.search(
            r"brier.{0,40}(?:only|exclusively).{0,30}calibration|reliability diagrams? (?:is|are) (?:a )?scoring rule|join.{0,20}always (?:the )?fastest|cross.validation (?:always )?(?:prevents|eliminates) overfitting|pattern databases?.{0,20}always additive",
            text,
        )
        or re.search(
            r"(?:ensures?|guarantees?).{0,60}(?:inject\w*|untrusted).{0,40}(?:cannot|can't|never)",
            text,
        )
    ):
        raise Invalid("reference")
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if re.search(r"\b(?:not|cannot|never|doesn't|don't|isn't|won't)\b", sentence):
            continue
        if re.search(
            r"getsizeof.{0,55}collision|(?:\bks\b|\bpsi\b).{0,60}(?:confirm|prove|detect|establish|identify)\w* concept drift"
            r"|(?:temperature|top[-_ ]p).{0,55}(?:shorten|reduc\w* .{0,25}tokens?)"
            r"|cross.validation.{0,35}(?:mandatory|always required|essential|required for (?:a )?fixed)",
            sentence,
        ):
            raise Invalid("reference")
    return value


def project_reference(question, confirmed):
    # Candidate and profile assertions stay in their separate source panels.
    # Free-form model text cannot become an account of the candidate's work.
    if re.search(r"(?i)model|cnn|train|evaluat|accuracy|validat|dataset", question):
        method = (
            "For a predictive model, define the target, unit of analysis and baseline. "
            "Separate independent subjects before fitting preprocessing, tune on validation data "
            "and compare predictions with labels on untouched subjects. Explain false positives "
            "and false negatives and report only measurements backed by recorded results."
        )
    elif re.search(r"(?i)architect|design|implement|tool|technolog", question):
        method = (
            "Trace one request from input through processing to output. Identify the constraint "
            "that drove a component choice, compare an alternative and describe a failure test "
            "that would distinguish them."
        )
    else:
        method = (
            "Describe the goal and your own contribution. Connect one decision to a constraint, "
            "explain an alternative and show how a repeatable test would compare the outcome "
            "with the original behavior."
        )
    return (
        "Confirmed profile context is listed separately. "
        if confirmed
        else "Profile details are unavailable. "
    ) + (
        "Your answer is self-reported. Unrecorded implementation details and results are unknown. "
        "Hypothetical approach — " + method
    )
