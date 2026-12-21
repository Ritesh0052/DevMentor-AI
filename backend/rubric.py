"""Interview planning, provider contracts and deterministic scoring."""

import re
from difflib import SequenceMatcher
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import checks
from . import topics as taxonomy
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
    assessment: Literal["exploratory", "structured"] = "exploratory"
    count: Literal[1, 3, 5, 10, 15, 20]
    topics: list[str] = Field(default_factory=list, max_length=15)
    repository: str = Field("", pattern="^(?:[0-9a-f]{32})?$")
    resume: str = Field("", max_length=64)
    profile_revision: float | None = None
    job: Job | None = None
    mode: Literal["Practice", "Simulation"]
    model: str = Field(min_length=1, max_length=100)
    provider: Literal["groq", "local"]
    request: str = Field(pattern=r"^[a-zA-Z0-9-]{8,64}$")

    @model_validator(mode="after")
    def review(self):
        if self.repository:
            if (
                self.assessment != "exploratory"
                or self.kind != "Technical"
                or self.job
                or self.resume
            ):
                raise ValueError("Use technical Exploratory Practice for projects")
        elif self.assessment == "structured":
            if self.kind != "Technical" or self.resume or self.job:
                raise ValueError(
                    "Structured assessment uses curated technical subjects only"
                )
        elif self.count < 5:
            raise ValueError("Choose at least five exploratory questions")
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
        required = taxonomy.labels(s.job.required)
        preferred = taxonomy.labels(s.job.preferred)
        topics = list(
            dict.fromkeys(required + taxonomy.labels(s.job.topics) + preferred)
        )
        if not topics:
            topics = taxonomy.labels(s.job.responsibilities) or [
                "Role responsibilities"
            ]
        if len(topics) > s.count and preferred and s.count > 1:
            topics[s.count - 1] = next(
                (x for x in preferred if x not in required), topics[s.count - 1]
            )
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
        focuses = taxonomy.FOCUS.get(topic, SUBJECTS.get(topic, goal).split(", "))
        cycle = i // len(topics)
        focus = focuses[cycle % len(focuses)]
        slots.append(
            dict(
                topic=topic,
                topic_id=taxonomy.identifier(topic),
                focus=focus,
                source=(
                    "required"
                    if topic in required
                    else "preferred"
                    if topic in preferred
                    else "reviewed"
                )
                if s.kind == "Job description"
                else s.kind,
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


def check_question(prompt: Prompt, rounds: list[dict], slot=None):
    def words(s):
        return " ".join(re.findall(r"\w+", s.lower()))

    text = words(prompt.question)
    if (
        slot
        and not slot.get("followup")
        and taxonomy.search_family(prompt.question)
        and (
            slot["topic"] == "Machine Learning"
            or any(taxonomy.search_family(r["question"]) for r in rounds[-2:])
        )
    ):
        raise Problem("Search question outside the planned focus. Retry question.", 502)
    if (
        not text
        or any(not x.strip() for x in prompt.concepts)
        or re.search(
            r"(?i)\b(?:solution|answer key|expected answer|sample answer)\s*:",
            prompt.question,
        )
    ):
        raise Problem("Unsafe or incomplete question. Retry.", 502)
    if slot and slot["topic"] == taxonomy.DSA and not slot.get("followup"):
        family = taxonomy.family(prompt.question)
        if family and any(
            taxonomy.family(r["question"]) == family
            for r in rounds[-4:]
            if r["topic"] == taxonomy.DSA
        ):
            raise Problem(
                "Repeated algorithm family. Retry for a different question.", 502
            )
    if any(
        SequenceMatcher(None, text, words(r["question"])).ratio() > 0.9 for r in rounds
    ):
        raise Problem("Repeated question. Retry for a different one.", 502)


def weighted_score(weights, ratings):
    return round(
        sum(w * v for w, v in zip(weights.values(), ratings, strict=True)) / 100, 2
    )


def evaluate(slot, answer: str, grade: Assessment) -> dict:
    for c in grade.criteria:
        if not checks.supported(c.quote, answer) or (c.score > 0 and not c.quote):
            raise checks.Invalid("criterion_evidence")
    weights = rubric(slot)
    score = weighted_score(weights, [c.score for c in grade.criteria])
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
    score = turn.get("score")
    if setup["level"] == "Adaptive" and score is not None:
        change = int(score >= 80) - int(score < 50)
        body["level"] = LEVELS[min(2, max(0, LEVELS.index(turn["level"]) + change))]
    slot["level"] = body["level"]
    # Never spend a first encounter with a new topic on a follow-up.
    visited = {r["topic"] for r in body["rounds"]}
    if (
        grade.probe
        and score is not None
        and 50 <= score < 80
        and all(r["question"] != grade.probe.question for r in body["rounds"])
        and grade.missing
        and not turn.get("followup")
        and slot["topic"] in visited
        and slot["topic"] == turn.get("planned_topic", turn["topic"])
        and (slot["topic"] != taxonomy.DSA or len(visited) > 1 or index >= 5)
        and slot["rubric"] == turn["rubric"]
    ):
        slot.update(
            topic=turn["topic"],
            topic_id=taxonomy.identifier(turn["topic"]),
            focus=turn.get("focus", turn["topic"]),
            objective="Explore the answer with an example",
            followup=True,
        )
        return grade.probe
    return grade.next_question
