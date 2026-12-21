"""Version two interviews. Each durable step uses the item's revision."""

import asyncio
import logging
import re
import time
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, UploadFile
from pydantic import BaseModel, ConfigDict, Field

from . import (
    assessment,
    bank,
    checks,
    evaluation,
    groq,
    profiles,
    projects,
    rag,
    store,
    topics,
)
from .api import Owner
from .config import Problem, settings
from .reports import estimated_report
from .rubric import (
    SUBJECTS,
    Assessment,
    Setup,
    adapt,
    check_question,
    plan,
    rubric,
)

router = APIRouter(prefix="/api/studio")
running: set[str] = set()


@router.get("/coverage")
def coverage(owner: Owner):
    return bank.coverage()


@router.get("/options")
def options(owner: Owner):
    return list(SUBJECTS)


@router.post("/profile")
async def preview(owner: Owner, file: UploadFile):
    links = []
    pages = await asyncio.to_thread(
        rag.extract,
        file.filename or "",
        await file.read(settings.upload_bytes + 1),
        profile_links=links,
    )
    return profiles.extract("\n".join(pages), targets=links)


@router.post("/profiles")
def confirm(owner: Owner, profile: profiles.Profile, uid: str = ""):
    fields = profile.model_dump()
    if (
        not any(
            x for key, v in fields.items() if key not in ("github", "links") for x in v
        )
        or len(profile.model_dump_json()) > 18000
    ):
        raise Problem(
            "Add profile details and keep the profile under 18,000 characters."
        )
    if uid:
        item = store.get(owner, "resume", uid)
        item["body"] = fields
        return store.save(owner, item)
    return store.create(owner, "resume", "Candidate profile", fields)


class Description(BaseModel):
    text: str = Field(min_length=1, max_length=14000)


@router.post("/job")
def job(owner: Owner, data: Description):
    return profiles.extract(data.text, True)


def public(item):
    b = item["body"]
    visible = {
        k: b[k]
        for k in (
            "version",
            "evaluation_version",
            "status",
            "rounds",
            "metrics",
            "current",
            "level",
            "setup",
            "report",
            "error",
            "failure",
            "comparison",
            "repository",
            "early",
        )
        if k in b
    }
    visible["working"] = item["id"] in running

    if visible["working"]:
        visible["phase"] = evaluation.active.get(item["id"], "preparing")

    def question(q):
        return {
            k: q[k]
            for k in (
                "question",
                "topic",
                "level",
                "answer",
                "skipped",
                "followup",
                "evaluation_failed",
                "topic_id",
            )
            if k in q
        }

    simulation = b["setup"]["mode"] == "Simulation"
    if q := b["current"]:
        visible["current"] = question(q)
        if not simulation and q.get("hint"):
            visible["current"]["hint"] = q["hint"]
    if b.get("failure"):
        visible["grading_status"] = "unavailable"
    if simulation and b["status"] != "complete":
        if b.get("failure") == "failed":
            visible["error"] = (
                "Evaluation could not be verified. Retry or continue unscored."
            )
        visible["rounds"] = [question(r) for r in b["rounds"]]
        visible["metrics"] = [
            {k: v for k, v in m.items() if k != "attempts"} for m in b["metrics"]
        ]
    return {**item, "body": visible}


def provider(owner, s):
    p = store.prefs(owner)
    if p.provider != s["provider"] or p.provider == "hosted":
        raise Problem("Restore this interview's provider in Settings.", 409)
    if p.provider == "groq":
        p.model = s["model"]
        groq.validate(p)
    elif p.model != s["model"]:
        raise Problem("Restore this local model in Settings.", 409)
    return p


def context(owner, s):
    data = {"role": s["role"], "type": s["kind"], "difficulty_policy": s["level"]}
    if s["job"]:
        data["requirements"] = s["job"]
    if s["resume"]:
        profile = store.get(owner, "resume", s["resume"])
        if profile["updated"] == s["profile_revision"]:
            data["confirmed"] = {
                k: v[:4]
                for k, v in profile["body"].items()
                if k
                in {
                    "projects",
                    "skills",
                    "languages",
                    "frameworks",
                    "technologies",
                    "tools",
                    "databases",
                    "experience",
                    "internships",
                }
                and v
            }

    def redact(v):
        if isinstance(v, dict):
            return {k: redact(x) for k, x in v.items()}
        if isinstance(v, list):
            return [redact(x) for x in v]
        return profiles.clean(v)[:500]

    return redact(data)


def safe_slot(slot: dict) -> dict:
    # A job requirement can itself become a plan topic.
    return {**slot, "topic": profiles.clean(slot["topic"])}


def reconcile_local(grade: Assessment) -> Assessment:
    # Some small models put the reference solution in the candidate's positives.
    # Keep every rating unchanged. Never attribute these unsupported claims.
    if grade.correct and all(c.score == 0 for c in grade.criteria):
        warning = "Local feedback conflicted with five zero ratings. Unsupported positive claims were excluded. Verify the reference independently."
        return grade.model_copy(
            update={
                "correct": [],
                "uncertainty": (warning + " " + grade.uncertainty)[:400],
            }
        )
    return grade


def practice_feedback(q, answer, result, question=None, project=False):
    """Release validated estimates or keep the unscored practice path."""
    status = result.get("disposition")
    control = status in ("manipulation", "nonresponsive")
    reference = question.reference if question else result.get("reference", "")
    if project and not control:
        reference = checks.project_reference(
            q["question"], result.get("profile_evidence", [])
        )
    elif not question and reference:
        # Free-form candidate judgments cannot be smuggled in as an example.
        try:
            reference = checks.reference(q["question"], answer, reference)
        except checks.Invalid:
            reference = ""
        if re.search(
            r"(?i)\b(you|your|candidate|applicant|interviewee|answer|response|score|grade|rating|mastery|hire|hiring|I|my|we|our)\b|/100|%",
            reference,
        ):
            reference = ""
    if (
        not control
        and status != "qualitative"
        and not result.get("disputed")
        and result.get("score") is not None
        and result.get("criteria")
    ):
        # The grader already validated the five dimensions and computed the total.
        feedback = dict(result)
        if project:
            # Ratings describe the explanation. Never publish generated personal
            # details, memories, or missing profile attributes as candidate facts.
            excerpts = [
                o["quote"]
                for o in result.get("observations", [])
                if o["verdict"] == "demonstrated"
                and o.get("quote")
                and o["quote"] in answer
            ]
            feedback.update(
                correct=excerpts,
                observations=[],
                incorrect=[],
                partial=[],
                missing=[],
                criteria={
                    k: dict(
                        score=v["score"],
                        quote=v["quote"],
                        reason="Estimate for the submitted explanation only.",
                    )
                    for k, v in result["criteria"].items()
                },
                review="Separate your contribution from proposed work. Give one documented outcome or explain how you would test it.",
                uncertainty="Experience and results are self-reported.",
                disposition="self_reported",
            )
        return dict(
            feedback,
            grading_status="estimated",
            score_source="bank-v1" if question else "exploratory",
            reference=reference,
            reference_source="bank"
            if question
            else "hypothetical"
            if project
            else "generated",
            supplement_available=bool(reference),
        )
    kind = status if control else "reference_only" if reference else "uncertain"
    review = (
        "Try answering in your own words with one concrete example."
        if control
        else "Separate what you did from what you would try. State which results are undocumented."
        if project
        else "Rehearse a specific situation, your actions and the outcome."
        if q.get("rubric") == "HR"
        else "Try a small example and explain each step. What changes in an edge case?"
    )
    return dict(
        score=None,
        score_source=None,
        assessment_version="4.3.3",
        grading_status=kind,
        disposition=kind,
        observations=[],
        reference=reference,
        reference_source="bank"
        if question
        else "hypothetical"
        if project
        else "generated",
        supplement_available=bool(reference),
        review=review,
        profile_evidence=result.get("profile_evidence", []),
        control_filtered=bool(result.get("control_filtered")),
        uncertainty="No assessable response."
        if control
        else "This answer could not be assessed confidently.",
    )


async def generate(owner, b, uid):
    s = b["setup"]
    p = provider(owner, s)
    rounds = b["rounds"]
    index = len(rounds)
    slot = b["plan"][index]
    slot["level"] = b["level"]
    q = b["current"]
    structured = s.get("assessment") == "structured"
    if structured and not q:
        bank.select(b)
        return
    data = context(owner, s)
    if "repository" in b:
        data["repository"] = {
            k: b["repository"][k] for k in ("repo", "description", "files")
        }
    data["avoid"] = [profiles.clean(r["question"])[:160] for r in rounds]
    metric = b["metrics"][-1]
    if q:
        redacted = profiles.CONTACT.sub("[removed]", q["answer"])
        answer = checks.isolate(redacted)
        project = "repository" not in b and (
            s["kind"] == "Resume"
            or bool(s["resume"])
            or bool(
                re.search(
                    r"(?i)\b(?:your|previous|personal)\s+(?:\w+ ){0,3}project\b",
                    q["question"],
                )
            )
        )
        if assessment.ambiguous(answer):
            raise checks.Invalid("ambiguous_input")
        if not answer or re.fullmatch(
            r"(?i)(?:i (?:do not|don't) know|no idea|pass|not sure|my favou?rite (?:food|fruit|color) is [\w ]+)[.!]?",
            answer,
        ):
            # No model can convert the isolated control payload into marks.
            result = evaluation.zero(
                slot, "manipulation" if not answer else "nonresponsive"
            )
            grade = None
        else:
            data.update(
                question=profiles.clean(q["question"]),
                concepts=q["concepts"],
                candidate=answer,
                level=q["level"],
                criteria=list(rubric(slot)),
                topic=q["topic"],
                checks=checks.risks(q["question"], answer)
                if slot["rubric"] == "Technical"
                else {},
                next=safe_slot(b["plan"][index + 1])
                if index + 1 < s["count"]
                else None,
            )
            result, grade = await evaluation.request(
                p,
                data,
                metric,
                uid,
                {
                    **slot,
                    "question": q["question"],
                    "project": project,
                    "bank_question": bank.pinned(b) if structured else None,
                },
            )
            if answer != redacted.strip():
                result["control_filtered"] = True
        if project and answer and not structured:
            confirmed = data.get("confirmed", {}).get("projects", [])
            result["profile_evidence"] = confirmed
        result = practice_feedback(
            q, answer, result, bank.pinned(b) if structured else None, project
        )
        turn = {
            "assessment": s.get("assessment", "exploratory"),
            **q,
            **result,
            "assessment_version": "4.5",
            "evaluation_version": assessment.VERSION,
            "rubric_version": 1,
            "graded_at": time.time(),
        }
        rounds.append(turn)
        b["current"] = None
        index += 1
        if index == s["count"]:
            finish(b)
            return
        if structured:
            bank.select(b)
            return
        slot = b["plan"][index]
        if grade is None or result.get("disposition") == "manipulation":
            return await generate(owner, b, uid)
        prompt = adapt(b, turn, grade)
        if not prompt:
            raise Problem("Answer saved. Request the next question.", 502)
    else:
        data["slot"] = safe_slot(slot)
        prompt = await evaluation.request(p, data, metric, uid)
    if "repository" in b:
        prompt = projects.ground(prompt, slot, b["repository"])
    check_question(prompt, rounds, slot)
    label = (
        slot["topic"]
        if "repository" in b
        else topics.classify(prompt.question, slot["topic"])
        if slot["rubric"] == "Technical"
        else slot["topic"]
    )
    b["current"] = {
        **slot,
        **prompt.model_dump(),
        "asked_at": time.time(),
        "planned_topic": slot["topic"],
        "topic": label,
        "topic_id": topics.identifier(label),
    }


def finish(b):
    b.update(
        status="complete",
        early=len(b["rounds"]) < b["setup"]["count"],
        report=estimated_report(b),
        current=None,
        completed_at=time.time(),
    )
    if "repository" in b:
        b["report"]["repository"] = {k: b["repository"][k] for k in ("repo", "commit")}


async def advance(owner, item):
    uid = item["id"]
    b = item["body"]
    running.add(uid)
    start = time.monotonic()
    metric = {"operation": "evaluate" if b["current"] else "question"}
    metric["evaluation_id"] = uuid4().hex
    b["metrics"].append(metric)
    try:
        await generate(owner, b, uid)
    except Problem as exc:
        metric["error"] = exc.status
        b["error"] = str(exc)
        if b.get("current") and "answer" in b["current"]:
            b["failure"] = (
                "unavailable" if exc.status in (429, 503, 504, 403, 409) else "failed"
            )
    finally:
        metric["ms"] = round((time.monotonic() - start) * 1000)
        metric["outcome"] = "failed" if "error" in metric else "saved"
        logging.getLogger("uvicorn.error").info("studio_operation %s", metric)
        running.discard(uid)
        evaluation.active.pop(uid, None)
    return public(store.save(owner, item))


@router.post("")
async def start(owner: Owner, s: Setup):
    setup = s.model_dump()
    prefs = provider(owner, setup)
    slots = plan(s)
    b = dict(
        version=2,
        score_policy="4.5",
        evaluation_version=assessment.VERSION,
        setup=setup,
        status="active",
        level=slots[0]["level"],
        plan=slots,
        current=None,
        rounds=[],
        metrics=[],
    )
    if s.repository:
        sample = projects.snapshot(owner, s.repository, prefs)
        b["repository"] = sample
        projects.prepare(slots, sample)
    if s.assessment == "structured":
        b["bank"] = bank.snapshot(s)
    if s.resume:
        profile = store.get(owner, "resume", s.resume)
        if profile["updated"] != s.profile_revision:
            raise Problem("Review the updated profile.", 409)
        if s.job:
            b["comparison"] = profiles.matches(profile["body"], setup["job"])
    item = store.create(
        owner,
        "interview",
        b["repository"]["repo"] if s.repository else s.role + " · " + s.kind,
        b,
        digest=s.request,
    )
    return await advance(owner, item)


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal[
        "answer", "pause", "resume", "end", "hint", "skip", "retry", "continue_unscored"
    ]
    answer: str = Field("", max_length=8000)
    revision: float


@router.post("/{uid}")
async def act(owner: Owner, uid: str, action: Action):
    item = store.get(owner, "interview", uid)
    b = item["body"]
    op = action.action
    if (
        b.get("version") != 2
        or uid in running
        or item["updated"] != action.revision
        or b["status"] == "complete"
    ):
        raise Problem("Interview busy, changed or complete. Refresh.", 409)
    q = b["current"]
    pending = q and "answer" in q
    if op == "end":
        if pending:
            raise Problem("Retry the saved evaluation first.")
        finish(b)
    elif b["status"] == "paused":
        if op != "resume":
            raise Problem("Resume first.")
        b["status"] = "active"
    elif op == "pause":
        b["status"] = "paused"
    elif op == "resume":
        raise Problem("Already active.")
    elif op == "retry":
        if q and not pending:
            raise Problem("Nothing to retry.")
    elif op == "continue_unscored":
        if not pending:
            raise Problem("No pending answer.")
        b["rounds"].append(
            {
                **q,
                "assessment": b["setup"].get("assessment", "exploratory"),
                "grading_status": "unavailable",
                "evaluation_failed": True,
                "reference": bank.pinned(b).reference
                if b["setup"].get("assessment") == "structured"
                else "",
                "disposition": "evaluation_failed",
                "score": None,
            }
        )
        b["current"] = None
        if len(b["rounds"]) == b["setup"]["count"]:
            finish(b)
    elif not q or pending:
        raise Problem("Use retry for this step.")
    elif op == "hint":
        if b["setup"]["mode"] != "Practice":
            raise Problem("Hints only in Practice.")
        q["hint"] = (
            "Consider " + q["concepts"][0] + ". Explain with a concrete example."
        )
    elif op == "skip":
        b["rounds"].append(
            {
                **q,
                "answer": "",
                "assessment": b["setup"].get("assessment", "exploratory"),
                "grading_status": "skipped",
                "skipped": True,
                "score": None,
                "submitted_at": time.time(),
            }
        )
        b["current"] = None
        if len(b["rounds"]) == b["setup"]["count"]:
            finish(b)
    elif op == "answer":
        if not action.answer.strip():
            raise Problem("Enter an answer or skip.")
        q.update(answer=action.answer, submitted_at=time.time())
    proceed = (
        op in ("answer", "skip", "retry", "continue_unscored")
        and b["status"] != "complete"
    )
    if proceed or op == "end":
        b.pop("error", None)
        b.pop("failure", None)
    item = store.save(owner, item)
    return await advance(owner, item) if proceed else public(item)
