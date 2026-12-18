"""Interview planning, provider contracts and deterministic scoring."""

import re
from difflib import SequenceMatcher
from statistics import mean
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import checks
from .config import Problem
from .profiles import Job

SUBJECTS = {
    "Data Structures and Algorithms": "invariants, complexity, edge cases",
    "Python": "mutability, iteration, exceptions",
    "C++": "ownership, object lifetime, containers",
    "Java": "interfaces, collections, concurrency",
    "Object-Oriented Programming": "encapsulation, polymorphism, composition",
    "Database Management Systems": "keys, indexing, transactions",
    "Operating Systems": "scheduling, memory, synchronization",
    "Computer Networks": "transport, addressing, reliability",
    "Software Engineering": "testing, design decisions, maintenance",
    "Artificial Intelligence": "search, representation, decision making",
    "Machine Learning": "generalization, data leakage, model evaluation",
    "Deep Learning": "gradients, optimization, regularization",
    "Generative AI and LLMs": "tokenization, attention, generation limits",
    "RAG and AI engineering": "retrieval, grounding, evaluation",
    "System Design": "capacity, consistency, failure handling",
}
LEVELS = ["Beginner", "Intermediate", "Advanced"]
TECH = {
    "Technical correctness": 40,
    "Completeness": 20,
    "Reasoning": 20,
    "Communication": 10,
    "Technical depth": 10,
}
HR = {
    "Relevance": 25,
    "Specificity": 25,
    "Structure": 20,
    "Communication": 15,
    "Reflection": 15,
}
OBJECTIVES = [
    "Explain the underlying mechanism",
    "Apply to a practical example",
    "Diagnose a failure",
    "Compare alternatives",
    "Defend a trade-off",
    "Test a boundary condition",
    "Improve reliability",
    "Review a design decision",
]
BEHAVIOR = [
    "Teamwork",
    "Ownership",
    "Conflict resolution",
    "Learning from failure",
    "Prioritization",
    "Communication",
]
PROJECT = [
    "Personal contribution",
    "Architecture",
    "Technology choice",
    "Challenges",
    "Testing and debugging",
    "Alternative approaches",
    "Technical skills",
]


class Setup(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    role: str = Field(min_length=1, max_length=120)
    kind: Literal["Technical", "Resume", "Job description", "Mixed placement", "HR"]
    level: Literal["Beginner", "Intermediate", "Advanced", "Adaptive"]
    count: Literal[5, 10, 15, 20]
    topics: list[str] = Field(default_factory=list, max_length=15)
    resume: str = Field("", max_length=64)
    profile_revision: float | None = None
    job: Job | None = None
    mode: Literal["Practice", "Simulation"]
    model: str = Field(min_length=1, max_length=100)
    provider: Literal["groq", "local"]
    request: str = Field(pattern=r"^[a-zA-Z0-9-]{8,64}$")

    @model_validator(mode="after")
    def review(self):
        if len(set(self.topics)) != len(self.topics) or any(
            t not in SUBJECTS for t in self.topics
        ):
            raise ValueError("Invalid subjects")
        if self.job and len(self.job.model_dump_json()) > 15000:
            raise ValueError("Job too large")
        if self.kind == "Technical" and not self.topics:
            raise ValueError("Select a topic")
        if self.kind == "Resume" and not self.resume:
            raise ValueError("Confirm a profile")
        if self.kind == "Job description" and not (
            self.job
            and (self.job.required or self.job.responsibilities or self.job.topics)
        ):
            raise ValueError("Confirm job requirements")
        if self.resume and self.profile_revision is None:
            raise ValueError("Confirm profile revision")
        return self


def plan(s: Setup) -> list[dict]:
    topics = s.topics or list(SUBJECTS)
    if s.kind == "HR":
        topics = BEHAVIOR
    elif s.kind == "Resume":
        topics = PROJECT
    elif s.kind == "Job description":
        topics = list(
            dict.fromkeys(
                x
                for x in s.job.topics
                + s.job.required
                + s.job.responsibilities
                + s.job.preferred
                if x
            )
        )
        if not topics:
            raise Problem("Add job topics before starting.")
    elif s.kind == "Mixed placement":
        topics = list(topics)
        topics.insert(2, "Ownership")
        topics.insert(4, "Teamwork")
    slots = []
    for i in range(s.count):
        topic = topics[i % len(topics)][:120]
        behavioral = s.kind == "HR" or (
            s.kind == "Mixed placement" and topic in BEHAVIOR
        )
        goal = OBJECTIVES[(i // len(topics) + i % len(topics)) % len(OBJECTIVES)]
        if behavioral:
            goal = "Describe a specific incident, your action, result and reflection"
        elif s.kind == "Resume":
            goal = (
                "Ask for clarification about "
                + topic.lower()
                + " in a confirmed project or skill"
            )
        slots.append(
            dict(
                topic=topic,
                objective=goal,
                expected="specific actions, outcome, learning"
                if behavioral
                else SUBJECTS.get(
                    topic, "mechanism, evidence, trade-offs, verification"
                ),
                rubric="HR" if behavioral else "Technical",
                level="Intermediate" if s.level == "Adaptive" else s.level,
            )
        )
    return slots


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Prompt(Contract):
    question: str = Field(min_length=10, max_length=850)
    concepts: list[Annotated[str, Field(min_length=1, max_length=150)]] = Field(
        min_length=1, max_length=6
    )


class Criterion(Contract):
    score: int = Field(ge=0, le=100, strict=True)
    reason: str = Field(min_length=3, max_length=450)
    quote: str = Field(max_length=350)


Point = Annotated[str, Field(min_length=1, max_length=400)]


class Assessment(Contract):
    criteria: list[Criterion] = Field(min_length=5, max_length=5)
    correct: list[Point] = Field(max_length=16)
    incorrect: list[Point] = Field(max_length=16)
    missing: list[Point] = Field(max_length=16)
    review: str = Field(min_length=3, max_length=600)
    reference: str = Field(min_length=3, max_length=1800)
    uncertainty: str = Field(max_length=400)
    next_question: Prompt | None
    probe: Prompt | None


class LocalContinuation(Assessment):
    # Constrain the Ollama grammar when more questions remain.
    next_question: Prompt


def rubric(slot):
    return HR if slot["rubric"] == "HR" else TECH


def check_question(prompt: Prompt, rounds: list[dict]):
    def words(s):
        return " ".join(re.findall(r"\w+", s.lower()))

    text = words(prompt.question)
    if (
        not text
        or any(not x.strip() for x in prompt.concepts)
        or re.search(
            r"(?i)\b(?:solution|answer key|expected answer|sample answer)\s*:",
            prompt.question,
        )
    ):
        raise Problem("Unsafe or incomplete question. Retry.", 502)
    if any(
        SequenceMatcher(None, text, words(r["question"])).ratio() > 0.9 for r in rounds
    ):
        raise Problem("Repeated question. Retry for a different one.", 502)


def evaluate(slot, answer: str, grade: Assessment) -> dict:
    for c in grade.criteria:
        if not checks.supported(c.quote, answer) or (c.score > 0 and not c.quote):
            raise checks.Invalid("criterion_evidence")
    weights = rubric(slot)
    score = round(
        sum(w * c.score for w, c in zip(weights.values(), grade.criteria, strict=True))
        / 100,
        2,
    )
    if (
        (score == 0 and grade.correct)
        or (score >= 80 and not grade.correct)
        or (score < 50 and not (grade.missing or grade.incorrect))
    ):
        raise Problem("Inconsistent feedback. Retry evaluation.", 502)
    if slot["rubric"] == "Technical" and grade.criteria[0].score < 30 and score >= 60:
        raise Problem("Contradictory correctness assessment. Retry.", 502)
    if not slot.get("project"):
        checks.reference(slot.get("question", ""), answer, grade.reference)
    return {
        **grade.model_dump(exclude={"next_question", "probe", "criteria"}),
        "incorrect": checks.unique(grade.incorrect),
        "missing": checks.unique(grade.missing),
        "correct": checks.unique(grade.correct),
        "criteria": {
            label: c.model_dump()
            for label, c in zip(weights, grade.criteria, strict=True)
        },
        "score": score,
    }


def adapt(body, turn, grade):
    setup = body["setup"]
    index = len(body["rounds"])
    if index >= setup["count"]:
        return None
    slot = body["plan"][index]
    score = turn["score"]
    if setup["level"] == "Adaptive":
        change = int(score >= 80) - int(score < 50)
        body["level"] = LEVELS[min(2, max(0, LEVELS.index(turn["level"]) + change))]
    slot["level"] = body["level"]
    # Never spend a first encounter with a new topic on a follow-up.
    visited = {r["topic"] for r in body["rounds"]}
    if (
        grade.probe
        and 50 <= score < 80
        and grade.missing
        and not turn.get("followup")
        and slot["topic"] in visited
        and slot["rubric"] == turn["rubric"]
    ):
        slot.update(topic=turn["topic"], objective="Clarify a gap", followup=True)
        return grade.probe
    return grade.next_question


def summarize(body):
    rounds = body["rounds"]
    graded = [r for r in rounds if r["score"] is not None]
    topics = {}
    criteria = {}
    for r in graded:
        topics.setdefault(r["topic"], []).append(r["score"])
        for k, c in r["criteria"].items():
            criteria.setdefault(k, []).append(c["score"])

    def averages(groups):
        return {k: round(mean(v), 1) for k, v in groups.items()}

    scores = averages(topics)
    weakest = sorted(graded, key=lambda r: r["score"])
    return dict(
        overall=round(mean(r["score"] for r in graded), 1) if graded else None,
        topics=scores,
        criteria=averages(criteria),
        answered=len(graded),
        skipped=len(rounds) - len(graded),
        unanswered=body["setup"]["count"] - len(rounds),
        hints=sum(bool(r.get("hint")) for r in rounds)
        + int(bool((body.get("current") or {}).get("hint"))),
        strengths=[k for k, v in scores.items() if v >= 75],
        weaknesses=[k for k, v in scores.items() if v < 75],
        gaps=list(dict.fromkeys(x for r in weakest for x in r["missing"]))[:8],
        recommendations=[r["review"] for r in weakest[:3]],
        suggested=(weakest[0]["topic"] + " · " + weakest[0]["level"] + " practice")
        if weakest
        else "Try a five-question practice round",
    )
