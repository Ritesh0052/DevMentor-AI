"""Versioned local content. Only counts cross the setup API."""

import json
import random
from collections import Counter
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, TypeAdapter, model_validator

from .config import Problem
from .rubric import LEVELS, Contract

SUBJECTS = {
    "dsa": "Data Structures and Algorithms",
    "ai": "Artificial Intelligence",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "py": "Python",
    "db": "Database Management Systems",
    "rag": "RAG and AI engineering",
}
Name = Annotated[str, Field(pattern=r"^[a-z][a-z_]{1,30}$")]
Text = Annotated[str, Field(min_length=5, max_length=700)]


class Requirement(Contract):
    id: Name
    expected: Text
    misconception: Text
    weight: int = Field(strict=True, ge=1, le=10)
    criterion: Literal["Technical correctness"] = "Technical correctness"
    partial: Text = (
        "A correct component without the complete stated mechanism or conditions."
    )


class Question(Contract):
    id: Name
    version: Literal[1]
    rubric_version: Literal[1]
    subject: str
    level: str
    topic: str = Field(min_length=2)
    assumptions: Text
    question: Text
    requirements: list[Requirement] = Field(min_length=1, max_length=10)
    alternative: Text
    optional: Text
    review: Literal["Draft", "AI checked"]

    @model_validator(mode="after")
    def valid(self):
        if self.subject not in SUBJECTS or self.level not in LEVELS:
            raise ValueError("Unsupported subject or level")
        if any(r.id in {"why", "clear", "detail"} for r in self.requirements):
            raise ValueError("Reserved quality field")
        for field in ("id", "expected", "misconception"):
            if len({getattr(r, field) for r in self.requirements}) != len(
                self.requirements
            ):
                raise ValueError("Duplicate requirement or misconception")
        if any(r.expected == r.misconception for r in self.requirements):
            raise ValueError("Conflicting key")
        return self

    @property
    def reference(self):
        return " ".join(r.expected for r in self.requirements)

    @property
    def prompt(self):
        return f"{self.assumptions}. {self.question} Explain your reasoning clearly using words or pseudocode."


def load(rows):
    items = TypeAdapter(list[Question]).validate_python(rows)
    if (
        len(items) > 50
        or len({q.id for q in items}) != len(items)
        or len({q.question for q in items}) != len(items)
    ):
        raise ValueError("Duplicate question or pilot limit exceeded")
    return tuple(items)


BANK = load(
    json.loads(Path(__file__).with_name("questions.json").read_text(encoding="utf8"))
)


def active():
    return [q for q in BANK if q.review == "AI checked"]


def coverage():
    return {
        name: dict(Counter(q.level for q in active() if q.subject == k))
        for k, name in SUBJECTS.items()
    }


def snapshot(setup):
    pool = [
        q.model_dump()
        for q in active()
        if SUBJECTS[q.subject] in setup.topics and setup.level in ("Adaptive", q.level)
    ]
    if len(pool) < setup.count or set(setup.topics) - {
        SUBJECTS[q["subject"]] for q in pool
    }:
        raise Problem(
            "Insufficient curated coverage. Choose fewer questions, other subjects or Adaptive difficulty."
        )
    random.SystemRandom().shuffle(pool)
    return pool


def select(body):
    pool = body["bank"]
    rounds = body["rounds"]
    seen = {r["question_id"] for r in rounds}
    counts = Counter(r["subject"] for r in rounds)
    desired = body["level"]
    if body["setup"]["level"] == "Adaptive" and rounds:
        last = rounds[-1]
        desired = last["level"]

    def priority(q):
        distance = abs(LEVELS.index(q["level"]) - LEVELS.index(desired))
        # Reinforce a locally flagged issue without inferring skill or lowering difficulty.
        reinforce = bool(
            rounds
            and any(
                o.get("verdict") == "potential"
                for o in rounds[-1].get("observations", [])
            )
        )
        return (
            distance,
            counts[q["subject"]],
            int(reinforce and q["subject"] != rounds[-1]["subject"]),
        )

    q = Question.model_validate(
        min((q for q in pool if q["id"] not in seen), key=priority)
    )
    if q.review != "AI checked":
        raise Problem("Question unavailable. Review session coverage.")
    body["level"] = q.level
    body["current"] = dict(
        question_id=q.id,
        rubric_version=q.rubric_version,
        question_version=q.version,
        question=q.prompt,
        subject=q.subject,
        topic=q.topic,
        topic_id=q.id,
        level=q.level,
        rubric="Technical",
        concepts=[q.topic],
    )


def pinned(body):
    return Question.model_validate(
        next(q for q in body["bank"] if q["id"] == body["current"]["question_id"])
    )
