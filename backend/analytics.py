"""Owner-scoped, read-only practice analytics. No generation or score reconstruction."""

import re
from collections import Counter, defaultdict
from statistics import mean
from typing import Annotated, Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import store
from .api import Owner
from .checks import concept_key
from .rubric import HR, SUBJECTS, TECH
from .topics import ALIASES, identifier

router = APIRouter(prefix="/api")
CURRENT = "4.5 estimates"
HIDDEN = "Withheld"
UNKNOWN = "Unknown"
HISTORICAL = "Earlier scores"
FORMATIVE = "Formative"
CANONICAL = {identifier(name): name for name in (*SUBJECTS, *ALIASES)}
DIMENSIONS = (
    "kind",
    "assessment",
    "mode",
    "difficulty",
    "provider",
    "model",
    "cohort",
    "repository",
)


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid", str_max_length=160)
    start: float | None = Field(None, ge=0, le=253402300799)
    end: float | None = Field(None, ge=0, le=253402300799)
    kind: str = ""
    assessment: Literal["", "structured", "exploratory", "Unknown"] = ""
    mode: Literal["", "Practice", "Simulation", "Unknown"] = ""
    difficulty: str = ""
    provider: str = ""
    model: str = ""
    cohort: str = ""
    repository: str = ""

    @model_validator(mode="after")
    def ordered(self):
        if self.start is not None and self.end is not None and self.start >= self.end:
            raise ValueError("Invalid date range")
        return self


class Group(BaseModel):
    name: str
    count: int
    average: float


class Topic(Group):
    latest: float
    level: str
    high: bool
    findings: list[str]
    strengths: list[str]


class Session(BaseModel):
    id: str
    date: float
    kind: str
    role: str
    assessment: str
    status: str
    mode: str
    difficulty: str
    provider: str
    model: str
    repository: str
    commit: str
    cohort: str
    provenance: list[str]
    topics: list[str]
    attempted: int
    scored: int
    average: float | None
    earlier_scored: int
    historical: float | None
    denominator: int
    availability: float | None


class Activity(BaseModel):
    topic: str
    concept: str
    priority: str
    reason: str
    session: str
    question: int
    difficulty: str
    exercise: str
    objective: str
    subject: str
    repository: str


class Dashboard(BaseModel):
    options: dict[str, list[str]]
    total: int
    completed: int
    attempted: int
    scored: int
    average: float | None
    availability: float | None
    denominator: int
    counts: dict[str, int]
    topics: list[Topic]
    criteria: list[Group]
    types: list[Group]
    plan: list[Activity]
    history: list[Session]


def number(value):
    return type(value) in (int, float) and 0 <= value <= 100


def label(value, limit=120):
    if not isinstance(value, str):
        return ""
    value = " ".join(value.split())
    if re.search(
        r"(?i)gsk_|gh[pousr]_|github_pat_|sk-[\w-]{16}|bearer\s|api[_ -]?key|password|BEGIN .*PRIVATE KEY|[\w.+-]+@[\w.-]+\.",
        value,
    ):
        return ""
    return value[:limit]


def classify(t):
    status = t.get("grading_status")
    disposition = t.get("disposition")
    if t.get("skipped") or status == "skipped":
        return "Skipped"
    if t.get("unanswered") or status == "unanswered":
        return "Unanswered"
    if status in ("manipulation", "nonresponsive", "non_assessable") or disposition in (
        "manipulation",
        "nonresponsive",
        "non_assessable",
    ):
        return "Non-assessable"
    if (
        t.get("evaluation_failed")
        or status == "unavailable"
        or disposition == "evaluation_failed"
    ):
        return "Unavailable"
    if status in ("qualitative", "reference_only", "feedback"):
        return "Feedback only"
    if status == "uncertain" or t.get("disputed"):
        return "Uncertain"
    if number(t.get("score")):
        if (
            t.get("assessment_version") == "4.5"
            and status == "estimated"
            and t.get("rubric_version", 1) == 1
            and t.get("evaluation_version", "4.3") == "4.3"
        ):
            return "Scored"
        return HISTORICAL
    return "Uncertain"


def rate(n, d):
    return 100 * n / d if d else None


def summarize(item):
    b = item["body"]
    s = b.get("setup") or {}
    report = b.get("report") or {}
    repo = b.get("repository") or report.get("repository") or {}
    status = b.get("status", UNKNOWN)
    mode = s.get("mode") or (
        "Practice"
        if s.get("immediate")
        else "Simulation"
        if "immediate" in s
        else UNKNOWN
    )
    hidden = status != "complete" and mode != "Practice"
    rounds = b.get("rounds", [])
    current = b.get("current") or {}
    rows = list(rounds)
    if current.get("answer"):
        rows.append(
            {"grading_status": "unavailable" if b.get("failure") else "pending"}
        )
    policy = (
        b.get("score_policy") == "4.5"
        or report.get("assessment_version") == "4.5"
        or any(t.get("assessment_version") == "4.5" for t in rounds)
    )
    counts = Counter()
    scored = []
    versions = set()
    denominator = 0
    topics = []
    for i, t in enumerate(rows, 1):
        category = classify(t) if t.get("grading_status") != "pending" else "Pending"
        if hidden and category not in ("Skipped", "Unanswered"):
            category = HIDDEN
        counts[category] += 1
        if hidden:
            continue
        topic = label(t.get("topic"), 200)
        if topic and topic not in topics:
            topics.append(topic)
        version = t.get("assessment_version")
        if category == "Scored":
            scored.append((i, t))
        if category in ("Scored", "Unavailable", "Feedback only", "Uncertain") and (
            version == "4.5" or (not version and policy and not report.get("formative"))
        ):
            denominator += 1
        if category not in ("Skipped", "Unanswered", "Pending"):
            parts = [
                label(str(x), 40)
                for x in (version, t.get("score_source"), t.get("grading_status"))
                if x
            ]
            ev = t.get("evaluation_version") or b.get("evaluation_version")
            if ev:
                parts.append(f"evaluator {ev}")
            if t.get("rubric_version"):
                parts.append(f"rubric {t['rubric_version']}")
            if parts:
                versions.add(" · ".join(parts))
    if hidden:
        cohort = HIDDEN
    elif policy:
        cohort = CURRENT
    elif counts[HISTORICAL] or number(report.get("overall")):
        cohort = HISTORICAL
    elif report.get("formative") or any(
        t.get("assessment_version") == "4.3.3" for t in rows
    ):
        cohort = FORMATIVE
    else:
        cohort = UNKNOWN
    attempted = sum(v for k, v in counts.items() if k not in ("Skipped", "Unanswered"))
    counts["Unanswered"] += max(0, (s.get("count") or 0) - len(rows))
    return (
        Session(
            id=item["id"],
            date=b.get("completed_at") or item["updated"],
            kind="GitHub project" if repo else label(s.get("kind")) or UNKNOWN,
            role=label(s.get("role")),
            status=status,
            mode=mode,
            assessment=s.get("assessment") or UNKNOWN,
            difficulty=s.get("level") or UNKNOWN,
            provider=label(s.get("provider")) or UNKNOWN,
            model=label(s.get("model")) or UNKNOWN,
            repository=label(repo.get("repo"), 160),
            commit=label(repo.get("commit"), 40),
            cohort=cohort,
            provenance=sorted(versions),
            topics=topics,
            attempted=attempted,
            scored=len(scored),
            average=mean(t["score"] for _, t in scored) if scored else None,
            earlier_scored=counts[HISTORICAL],
            historical=report.get("overall")
            if cohort == HISTORICAL and number(report.get("overall"))
            else None,
            denominator=denominator,
            availability=rate(len(scored), denominator),
        ),
        counts,
        scored,
    )


def finding_key(text):
    key = concept_key(text)
    if re.fullmatch(
        r"(?:(?:claims|states|says) (?:that )?)?(?:activation (?:is )?(?:calculated )?(?:using |as )?)?"
        r"(?:bias (?:is )?subtracted(?: from (?:the )?(?:total|sum))?|subtraction of (?:the )?bias|bias subtraction|(?:sum of (?:weights and inputs|inputs and weights) )?minus (?:the )?bias)",
        key,
    ):
        return "bias subtraction"
    return key


def evidence(turns):
    unresolved = {}
    strengths = []
    for session, i, t in turns:
        seen = set()
        positives = []
        observations = list(t.get("observations") or [])
        for kind, field in (("missing", "missing"), ("incorrect", "incorrect")):
            if not any(
                o.get("verdict") in (kind, "critical" if kind == "incorrect" else kind)
                for o in observations
            ):
                observations.extend(
                    dict(concept=x, verdict=kind) for x in t.get(field, [])
                )
        for o in observations:
            name = label(o.get("concept"))
            key = finding_key(name)
            if not key or re.search(
                r"(?i)\b(communication|clarity|prompt injection|manipulation|unavailable|not shown|not provided|missing context)\b",
                name,
            ):
                continue
            verdict = o.get("verdict")
            if verdict == "demonstrated" and o.get("quote"):
                positives.append(key)
            elif (
                verdict in ("incorrect", "critical", "missing", "partial")
                and key not in seen
            ):
                seen.add(key)
                old = unresolved.get(key)
                unresolved[key] = (
                    1 + (old[0] if old else 0),
                    name,
                    verdict,
                    session,
                    i,
                    t,
                )
        for key in positives:
            if key not in seen and t["score"] >= 75:
                unresolved.pop(key, None)
        if positives or t.get("correct"):
            strengths.append(
                f"Q{i} · {len(positives) or len(t['correct'])} credited excerpt(s)"
            )
    return sorted(
        unresolved.values(),
        key=lambda x: (-x[0], x[2] not in ("critical", "incorrect"), -x[3].date, x[1]),
    ), strengths


def topic_summary(name, turns):
    last, i, t = turns[-1]
    issues, strengths = evidence(turns)
    scores = [r["score"] for _, _, r in turns]
    recent = mean(scores[-5:])
    level = (
        "Insufficient evidence"
        if len(scores) < 3
        else "Strong recent performance"
        if recent >= 80
        else "Developing"
        if recent >= 60
        else "Needs practice"
    )
    topic = Topic(
        name=name,
        count=len(scores),
        average=mean(scores),
        latest=last.date,
        level=level,
        high=mean(scores) >= 80,
        findings=[v[1] for v in issues],
        strengths=strengths,
    )
    if issues:
        repeats, concept, verdict, last, i, t = issues[0]
        reason = (
            f"{repeats} answers flagged this point."
            if repeats > 1
            else {
                "missing": "A requested concept was missing.",
                "partial": "A recorded explanation was partial.",
            }.get(verdict, "A correction was recorded.")
        )
        rank = 0 if repeats > 1 else 1 if verdict in ("incorrect", "critical") else 2
    else:
        rank = 2 if recent < 60 or scores[-1] < 60 else 3 if recent < 80 else 4
        reason = (
            "Revisit the latest attempt."
            if rank == 2
            else "Reinforce the recorded explanation."
            if rank == 3
            else "Refresh a high estimate with a new example."
        )
        concept = (
            next((label(x) for x in t.get("concepts", []) if label(x)), "")
            or label(t.get("focus"))
            or "Reasoning behind the recorded answer"
        )
    path = label(t.get("focus"), 160)
    if last.repository:
        location = path if "/" in path or "." in path else last.repository
        exercise = f"Review {location}. Trace the relevant operation for one input and check the result against the excerpt."
        if issues and any(finding_key(x[1]) == "bias subtraction" for x in issues):
            concept = "Bias sign in the activation calculation"
            exercise = f"Review {location}. Work through one input, tracing the weighted terms and the bias sign. Compare the result before and after any activation function."
        elif "test" in t.get("topic", "").lower():
            exercise = f"Review {location}. Explain an assertion and propose one case it misses."
        objective = "Distinguish the observed behavior from one proposed change."
    elif t.get("rubric") == "HR" or last.kind == "HR":
        exercise = "Rehearse the linked question with one concrete decision, action and outcome."
        objective = "State your contribution separately from the team's result."
    else:
        exercise = f"Retry question {i} without notes. Explain {concept} through one worked example."
        objective = (
            "Check each step against the saved feedback and justify one assumption."
        )
    reason += f" Linked attempt scored {t['score']:g}/100."
    activity = Activity(
        topic=name,
        concept=concept,
        reason=reason,
        session=last.id,
        question=i,
        priority="High"
        if rank <= 1 or rank == 2 and recent < 60
        else "Medium"
        if rank < 4
        else "Maintenance",
        difficulty=label(t.get("level")),
        exercise=exercise,
        objective=objective,
        subject=t["topic"]
        if not last.repository and t.get("topic") in SUBJECTS
        else "",
        repository=last.repository,
    )
    return topic, (rank, -last.date, name, activity)


def groups(values):
    return [
        Group(name=k, count=len(v), average=mean(v)) for k, v in sorted(values.items())
    ]


def dashboard(items, filters):
    options = {k: set() for k in DIMENSIONS}
    history = []
    counts = Counter()
    topics = defaultdict(list)
    criteria = defaultdict(list)
    kinds = defaultdict(list)
    scores = []
    for item in items:
        session, totals, turns = summarize(item)
        for field in DIMENSIONS:
            value = getattr(session, field)
            if value:
                options[field].add(value)
        if any(
            getattr(filters, k) and getattr(filters, k) != getattr(session, k)
            for k in DIMENSIONS
        ):
            continue
        if (
            filters.start is not None
            and session.date < filters.start
            or filters.end is not None
            and session.date >= filters.end
        ):
            continue
        counts.update(totals)
        history.append(session)
        for i, t in turns:
            score = t["score"]
            scores.append(score)
            kinds[session.kind].append(score)
            name = label(t.get("topic"), 200)
            if not session.repository:
                name = CANONICAL.get(t.get("topic_id"), name)
            if name:
                key = f"{session.repository} · {name}" if session.repository else name
                topics[key].append((session, i, t))
            rubric = t.get("rubric") or (
                "HR"
                if session.kind == "HR"
                else "Technical"
                if session.kind != "Mixed placement"
                else ""
            )
            for k, c in (t.get("criteria") or {}).items():
                if (
                    k in {"HR": HR, "Technical": TECH}.get(rubric, {})
                    and isinstance(c, dict)
                    and number(c.get("score"))
                ):
                    criteria[f"{rubric} · {k}"].append(c["score"])
    history.sort(key=lambda s: (s.date, s.id), reverse=True)
    summaries = []
    tasks = []
    for name, records in sorted(topics.items()):
        topic, task = topic_summary(
            name, sorted(records, key=lambda x: (x[0].date, x[0].id, x[1]))
        )
        summaries.append(topic)
        tasks.append(task)
    denominator = sum(s.denominator for s in history)
    return Dashboard(
        options={k: sorted(v) for k, v in options.items()},
        total=len(history),
        completed=sum(s.status == "complete" for s in history),
        attempted=sum(s.attempted for s in history),
        scored=len(scores),
        average=mean(scores) if scores else None,
        counts=counts,
        denominator=denominator,
        availability=rate(len(scores), denominator),
        topics=summaries,
        criteria=groups(criteria),
        types=groups(kinds),
        plan=[x[-1] for x in sorted(tasks)[:5]],
        history=history,
    )


@router.get("/analytics")
def analytics(owner: Owner, filters: Annotated[Filters, Query()]) -> Dashboard:
    # One indexed owner query. Drop heavy/private fields before Python decoding.
    with store.db() as db:
        rows = db.execute(
            """SELECT id,owner,updated,json_remove(body,
            '$.metrics','$.plan','$.repository.files','$.setup.job','$.setup.resume',
            '$.comparison','$.bank','$.report.study_plan','$.report.demonstrated',
            '$.report.unresolved') AS body FROM items WHERE owner=? AND kind='interview'""",
            (owner,),
        ).fetchall()
    return dashboard((store.unpack(row) for row in rows), filters)
