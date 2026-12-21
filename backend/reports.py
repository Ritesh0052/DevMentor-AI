"""Deterministic summaries over persisted Studio rounds, including old v2 bodies."""

from statistics import mean

from .assessment import VERSION
from .checks import concept_key, key, unique
from .topics import identifier

INVALID = {"nonresponsive", "manipulation"}


def history(rounds):
    known = {}
    gaps = {}
    improved = {}
    insufficient = []
    for n, r in enumerate(rounds, 1):
        if r["score"] is None or r.get("disposition") in INVALID:
            insufficient.append(n)
            continue
        evidence = r.get("observations")
        if evidence is None:
            # Old grades do not support positive concept attribution.
            evidence = [
                dict(concept=x, verdict="missing", detail=x) for x in r["missing"]
            ]
        for obs in evidence:
            name = obs["concept"]
            if key(name) in {
                "communication",
                "communication clarity",
                "clarity",
                "answer completeness",
                "completeness",
                "technical depth",
                "reasoning",
                "technical correctness",
            }:
                continue
            topic = r["topic"]
            concept = (identifier(topic), concept_key(name))
            entry = dict(
                topic=topic,
                concept=name,
                detail=obs["detail"],
                question=n,
                quote=obs.get("quote", ""),
                score=r["score"],
                verdict=obs["verdict"],
            )
            if obs["verdict"] != "demonstrated":
                gaps[concept] = entry
                known.pop(concept, None)
                improved.pop(concept, None)
                continue
            quote = obs.get("quote", "")
            # A mere mention does not clear an earlier gap. Require an
            # affirmative claim judgement, supporting passage and strong rating.
            rating = next(iter(r["criteria"].values()))["score"]
            if rating < 70 or len(set(key(quote).split()) - set(key(name).split())) < 2:
                continue
            if concept in gaps:
                if gaps[concept]["question"] == n:
                    continue
                improved[concept] = dict(
                    **entry, previous=gaps.pop(concept)["question"]
                )
            known[concept] = entry
    return (
        list(known.values()),
        list(gaps.values()),
        list(improved.values()),
        insufficient,
    )


def practice(topic, turns, gaps, improved):
    last = turns[-1]
    score = last["score"]
    issue = next((o for o in gaps if o["topic"] == topic), None)
    progress = any(o["topic"] == topic for o in improved)
    weakness = (
        issue["concept"]
        if issue
        else min(last["criteria"], key=lambda k: last["criteria"][k]["score"])
    )
    level = "Beginner" if score < 50 else "Intermediate"
    if score >= 80 and not issue:
        level = "Intermediate" if last["level"] == "Beginner" else "Advanced"
    if last.get("source") == "GitHub":
        path = last["focus"]
        weakness = issue["concept"] if issue else "Source interpretation"
        action = (
            f"Review {path} against the correction: {issue['detail']}"
            if issue and issue["verdict"] in ("incorrect", "critical")
            else f"Explain what the test in {path} verifies and where its coverage ends."
            if topic.startswith("Test behavior")
            else f"Trace one visible operation in {path} and explain its responsibility."
            if not topic.startswith("Evidence limits")
            else f"Explain what {path} establishes and what evidence is still needed."
        )
        exercise = "Compare the observed behavior with one hypothetical change."
        target = "Support each claim with a visible line or label it as an inference."
    elif last.get("rubric") == "HR":
        action = "Outline the situation, your decision, outcome and what you learned."
        exercise = "Rehearse a different incident and identify your own contribution."
        target = "Give two examples with concrete actions and outcomes in under two minutes each."
    elif last.get("source") == "Resume":
        action = "Check your project notes for verifiable decisions and mark unknowns explicitly."
        exercise = "Draw the data flow and justify a decision against an alternative."
        target = "Support two decisions with recorded evidence or a clearly labeled proposed test."
    else:
        action = (
            f"Check {weakness} against this observation: {issue['detail']}"
            if issue
            else f"Extend your {topic} solution to a second input size and compare the results."
        )
        number = issue["question"] if issue else last["question_number"]
        exercise = f"Redo question {number} without hints. Change one assumption and trace the result."
        if issue and issue["verdict"] in ("incorrect", "critical"):
            exercise = f"Construct the smallest counterexample to your claim in question {number}. Explain the failure and show how a correction handles it."
        target = (
            "Solve two variants and verify each prediction against a worked example."
        )
    reason = f"Latest estimate {score:g} at {last['level']}."
    if issue:
        reason += " An unresolved concept needs practice."
    if progress:
        reason += " A later answer showed improvement."
    return dict(
        topic=topic,
        weakness=weakness,
        action=action,
        exercise=exercise,
        target=target,
        priority="High"
        if score < 50 or issue
        else "Medium"
        if score < 80
        else "Maintenance",
        difficulty=level,
        reason=reason,
    )


def current_grade(turn):
    return turn.get("evaluation_version") == VERSION and turn.get("rubric_version") == 1


def practice_report(body):
    rounds = body["rounds"]
    attempted = [t for t in rounds if not t.get("skipped")]
    total = body["setup"]["count"]
    return dict(
        formative=True,
        assessment=body["setup"].get("assessment", "exploratory"),
        overall=None,
        total=total,
        answered=len(attempted),
        completed=len(rounds),
        skipped=len(rounds) - len(attempted),
        unanswered=total - len(rounds),
        practiced=list(dict.fromkeys(t["topic"] for t in attempted)),
        hints=sum(bool(t.get("hint")) for t in rounds),
        failed=sum(bool(t.get("evaluation_failed")) for t in rounds),
        qualitative=sum(t.get("grading_status") == "feedback" for t in rounds),
        reference_only=sum(t.get("grading_status") == "reference_only" for t in rounds),
        nonresponsive=sum(t.get("disposition") in INVALID for t in rounds),
        uncertain=sum(t.get("grading_status") == "uncertain" for t in rounds),
        historical=sum(t.get("score") is not None for t in rounds),
    )


def estimated_report(body):
    # An older session can be resumed. Preserve every turn and its position,
    # but average only estimates produced under the current policy.
    rounds = body["rounds"]
    eligible = [
        t
        if t.get("assessment_version") == "4.5"
        and t.get("grading_status") == "estimated"
        else {**t, "score": None}
        for t in rounds
    ]
    report = summarize({**body, "rounds": eligible})
    counts = practice_report(body)
    return dict(
        report,
        assessment_version="4.5",
        score_source="ai-estimate",
        attempted=counts["answered"],
        completed=counts["completed"],
        practiced=counts["practiced"],
        scored=report["answered"],
        excluded=counts["historical"] - report["answered"],
        nonresponsive=counts["nonresponsive"],
        reference_only=counts["reference_only"],
        uncertain=counts["uncertain"],
    )


def summarize(body):
    rounds = body["rounds"]
    excluded = 0
    if body.get("version") == 2:
        # Project old scores out of newly generated summaries without mutating history.
        excluded = sum(
            r.get("score") is not None and not current_grade(r) for r in rounds
        )
        rounds = [
            r if r.get("score") is None or current_grade(r) else {**r, "score": None}
            for r in rounds
        ]
    graded = [r for r in rounds if r["score"] is not None]
    known, gaps, improved, insufficient = history(rounds)
    topics = {}
    criteria = {}
    responsive = {}
    for n, r in enumerate(rounds, 1):
        if r["score"] is None:
            continue
        topics.setdefault(r["topic"], []).append(r["score"])
        for k, c in r["criteria"].items():
            criteria.setdefault(k, []).append(c["score"])
        if r.get("disposition") not in INVALID:
            responsive.setdefault(r["topic"], []).append(dict(**r, question_number=n))

    def averages(groups):
        return {k: round(mean(v), 1) for k, v in groups.items()}

    scores = averages(topics)
    actions = [practice(t, turns, gaps, improved) for t, turns in responsive.items()]
    actions.sort(
        key=lambda a: (
            ["High", "Medium", "Maintenance"].index(a["priority"]),
            responsive[a["topic"]][-1]["score"],
        )
    )
    first = actions[0] if actions else None
    return dict(
        evaluation_version=VERSION,
        excluded=excluded,
        assessment=body["setup"].get("assessment", "exploratory"),
        total=body["setup"]["count"],
        qualitative=sum(r.get("grading_status") == "qualitative" for r in rounds),
        overall=round(mean(r["score"] for r in graded), 1) if graded else None,
        topics=scores,
        topic_ids={k: identifier(k) for k in topics},
        criteria=averages(criteria),
        answered=len(graded),
        skipped=sum(bool(r.get("skipped")) for r in rounds),
        failed=sum(bool(r.get("evaluation_failed")) for r in rounds),
        unanswered=body["setup"]["count"] - len(rounds),
        hints=sum(bool(r.get("hint")) for r in rounds)
        + int(bool((body.get("current") or {}).get("hint"))),
        strengths=[
            t
            for t in responsive
            if scores[t] >= 75 and any(x["topic"] == t for x in known)
        ],
        weaknesses=[
            t
            for t, v in responsive.items()
            if v[-1]["score"] < 75 or any(x["topic"] == t for x in gaps)
        ],
        demonstrated=known,
        improved=improved,
        insufficient=insufficient,
        unresolved=gaps,
        gaps=unique([x["topic"] + " · " + x["concept"] for x in gaps]),
        study_plan=actions[:3],
        recommendations=[x["action"] for x in actions[:3]],
        suggested=(
            first["topic"]
            + " · "
            + first["difficulty"]
            + " practice. "
            + first["reason"]
        )
        if first
        else "Try five practice questions to gather evidence.",
        limitations="Practice estimates only. Evidence shows what was said. It cannot verify experience or prove technical accuracy.",
    )
