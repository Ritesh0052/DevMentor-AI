"""The server owns transitions, scores, and feedback visibility."""

import json
import re
import statistics
from typing import Annotated, Literal

from fastapi import APIRouter, UploadFile
from pydantic import BaseModel, ConfigDict, Field

from . import llm, rag, store
from .api import Owner
from .llm import Problem
from .reports import INVALID, current_grade

router = APIRouter(prefix="/api")


class Profile(BaseModel):
    skills: list[str] = []
    languages: list[str] = []
    frameworks: list[str] = []
    projects: list[str] = []
    technologies: list[str] = []
    education: list[str] = []
    experience: list[str] = []
    internships: list[str] = []
    certifications: list[str] = []
    achievements: list[str] = []
    github: list[str] = []


@router.post("/resumes")
async def parse(owner: Owner, file: UploadFile):
    text = "\n".join(rag.extract(file.filename or "", await file.read(5000001)))
    if len(text) > 14000:
        raise Problem(
            "Use a resume under 14,000 characters. Put supporting material in the library."
        )
    profile = await llm.generate(
        store.prefs(owner),
        "Extract exact verbatim spans per category. Use empty arrays for missing details.",
        text,
        Profile,
    )
    fields = {
        key: [s for s in values if s.strip() and s.casefold() in text.casefold()]
        for key, values in profile.model_dump().items()
    }
    # Retain explicit section content the smaller model might omit.
    for block in re.split(r"(?m)^#{1,5} +", text):
        heading, _, value = block.strip().partition("\n")
        category = heading.strip().lower()
        if category in fields and not fields[category] and value.strip():
            fields[category] = [value.strip()]
    for key, terms in {
        "languages": [
            "Python",
            "Java",
            "JavaScript",
            "TypeScript",
            "Go",
            "C++",
            "Rust",
            "SQL",
            "Kotlin",
        ],
        "frameworks": ["FastAPI", "React", "Django", "Vue", "Flask", "Spring"],
    }.items():
        for term in terms:
            if (
                re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text)
                and term not in fields[key]
            ):
                fields[key].append(term)
    fields["github"] = re.findall(r"https://github\.com/[\w./-]+", text)
    return store.create(owner, "resume", file.filename, fields)


@router.put("/resumes/{uid}")
def correct(owner: Owner, uid: str, profile: Profile):
    item = store.get(owner, "resume", uid)
    item["body"] = profile.model_dump()
    return store.save(owner, item)


levels = ["Beginner", "Intermediate", "Advanced"]


class Setup(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    role: str = Field(min_length=1, max_length=120)
    kind: Literal[
        "Resume",
        "Project",
        "Technical",
        "DSA",
        "Core CS",
        "AI/ML",
        "System design",
        "HR",
        "Job description",
    ]
    level: Literal["Beginner", "Intermediate", "Advanced"]
    count: int = Field(ge=1, le=20)
    topics: str = Field("", max_length=400)
    description: str = Field("", max_length=3500)
    resume: str = ""
    immediate: bool = True


class Question(BaseModel):
    question: str = Field(min_length=8, max_length=850)
    topic: str = Field(min_length=1, max_length=100)


class Hint(BaseModel):
    hint: str = Field(min_length=1, max_length=400)


class Grade(BaseModel):
    scores: list[Annotated[int, Field(ge=0, le=100, strict=True)]] = Field(
        min_length=4, max_length=4
    )
    feedback: str = Field(min_length=1, max_length=1000)
    reference: str = Field(min_length=1, max_length=1800)
    review: str = Field(min_length=1, max_length=400)
    followup: bool


class Action(BaseModel):
    action: Literal["answer", "skip", "pause", "resume", "end", "hint"]
    answer: str = Field("", max_length=5000)
    revision: float


rubrics = {
    "HR": "specific example, personal contribution, impact, clarity",
    "System design": "architecture, tradeoffs, scalability, clarity",
}


def weighted(values):
    if len(values) != 4 or any(type(x) is not int or not 0 <= x <= 100 for x in values):
        raise Problem("Invalid scores from evaluator.", 502)
    return round(
        sum(x * w for x, w in zip(values, [40, 25, 20, 15], strict=True)) / 100, 2
    )


def report(rounds):
    values = {}
    for q in rounds:
        values.setdefault(q["topic"], []).append(q["score"])
    topics = {k: round(statistics.mean(v), 1) for k, v in values.items()}
    return {
        "overall": round(statistics.mean(q["score"] for q in rounds), 1)
        if rounds
        else None,
        "topics": topics,
        "strengths": [k for k, v in topics.items() if v >= 75],
        "weaknesses": [k for k, v in topics.items() if v < 75],
        "recommendations": [
            q["review"] for q in sorted(rounds, key=lambda r: r["score"])[:3]
        ],
    }


def view(item):
    body = item["body"]
    if body.get("version") == 2:
        from .studio import public

        return public(item)
    if body["status"] != "complete" and not body["setup"]["immediate"]:
        body = {
            **body,
            "rounds": [
                {k: q[k] for k in ("question", "answer", "topic")}
                for q in body["rounds"]
            ],
        }
    return {**item, "body": body}


async def question(owner, b):
    s = b["setup"]
    profile = store.get(owner, "resume", s["resume"])["body"] if s["resume"] else {}
    prior = [q["question"] for q in b["rounds"]]
    last = b["rounds"][-1] if prior else {}
    context = {
        "config": s,
        "current difficulty": b["level"],
        "verified profile": str(profile)[:4000],
        "previous": prior[-6:],
        "follow up on": last.get("answer", "")[:1000] if last.get("followup") else "",
    }
    for _ in range(2):
        q = await llm.generate(
            store.prefs(owner),
            "Ask ONE new interview question. Follow up on gaps when provided. Only attribute facts explicitly present in profile. Never include solutions.",
            json.dumps(context),
            Question,
        )
        if q.question.strip().casefold() not in [x.strip().casefold() for x in prior]:
            return {**q.model_dump(), "level": b["level"]}
    raise Problem("Model repeated a question. Retry.", 502)


@router.post("/interviews")
async def start(owner: Owner, s: Setup):
    if s.kind == "Resume" and not s.resume:
        raise Problem("Select a reviewed resume.")
    if s.kind == "Job description" and not s.description:
        raise Problem("Enter a job description.")
    b = {"setup": s.model_dump(), "level": s.level, "status": "active", "rounds": []}
    b["current"] = await question(owner, b)
    return view(store.create(owner, "interview", s.role + " · " + s.kind, b))


@router.post("/interviews/{uid}")
async def act(owner: Owner, uid: str, action: Action):
    item = store.get(owner, "interview", uid)
    b = item["body"]
    if b.get("version") == 2:
        raise Problem("Use Studio actions.", 409)
    op = action.action
    if item["updated"] != action.revision or b["status"] == "complete":
        raise Problem("Session changed or complete. Reload.", 409)
    if op == "end":
        b["status"] = "complete"
    elif b["status"] == "paused":
        if op != "resume":
            raise Problem("Resume first.")
        b["status"] = "active"
    elif op == "pause":
        b["status"] = "paused"
    elif op == "resume":
        raise Problem("Already active.")
    elif op == "hint":
        q = b["current"]
        if not q.get("hint"):
            q["hint"] = (
                await llm.generate(
                    store.prefs(owner),
                    "Give a short hint without revealing the solution.",
                    q["question"],
                    Hint,
                )
            ).hint
    else:
        q = b["current"]
        skipped = op == "skip"
        answer = "" if skipped else action.answer.strip()
        if not answer and not skipped:
            raise Problem("Type an answer or skip.")
        rubric = rubrics.get(
            b["setup"]["kind"], "correctness, depth, relevance, clarity"
        )
        grade = await llm.generate(
            store.prefs(owner),
            f"Assess candidate. Return four integer scores 0-100 in order: {rubric}. Irrelevant or skipped earns zero. Include feedback, example reference answer, review advice and whether to follow up.",
            json.dumps({"question": q["question"], "answer": answer or "(skipped)"}),
            Grade,
        )
        values = grade.model_dump()
        if skipped:
            values.update(scores=[0] * 4, followup=False)
        score = weighted(values["scores"])
        b["rounds"].append({**q, **values, "answer": answer, "score": score})
        b["level"] = levels[
            min(
                2, max(0, levels.index(b["level"]) + int(score >= 80) - int(score < 50))
            )
        ]
        if len(b["rounds"]) >= b["setup"]["count"]:
            b["status"] = "complete"
        else:
            b["current"] = await question(owner, b)
    if b["status"] == "complete":
        b["current"] = None
        b["report"] = report(b["rounds"])
    return view(store.save(owner, item))


@router.get("/interviews/{uid}/report")
def results(owner: Owner, uid: str):
    item = store.get(owner, "interview", uid)
    if "report" not in item["body"]:
        raise Problem("Finish first.")
    return item["body"]["report"]


@router.get("/performance")
def performance(owner: Owner):
    sessions = store.listing(owner, "interview")
    completed = [s for s in reversed(sessions) if s["body"]["status"] == "complete"]
    rounds = [
        q
        for s in completed
        if s["body"]["setup"].get("assessment") != "structured"
        for q in s["body"]["rounds"]
        if q["score"] is not None
        and (s["body"].get("version") != 2 or current_grade(q))
    ]
    knowledge = report([q for q in rounds if q.get("disposition") not in INVALID])
    misses = {}
    for q in rounds:
        if q["score"] < 60:
            misses[q["topic"]] = misses.get(q["topic"], 0) + 1
    trend = [
        {
            "id": s["id"],
            "updated": s["updated"],
            "score": s["body"]["report"]["overall"],
        }
        for s in completed
        if s["body"]["setup"].get("assessment") != "structured"
        and s["body"]["report"]["overall"] is not None
        and (
            s["body"].get("version") != 2
            or s["body"]["report"].get("evaluation_version")
        )
    ]
    return {
        **report(rounds),
        **{k: knowledge[k] for k in ("strengths", "weaknesses", "recommendations")},
        "completed": len(completed),
        "unfinished": len(sessions) - len(completed),
        "trend": trend,
        "misses": misses,
    }
