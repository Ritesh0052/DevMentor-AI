import secrets

from fastapi.testclient import TestClient

from backend import analytics as a
from backend import store
from backend.main import app


def turn(score, topic="Python", **kw):
    t = dict(
        topic=topic,
        score=score,
        grading_status="estimated",
        assessment_version="4.5",
        rubric="Technical",
        answer="PRIVATE",
        level="Intermediate",
    )
    t.update(kw)
    return t


def session(*rows, stamp=100, kind="Technical", mode="Practice", count=None, **changes):
    setup = dict(
        kind=kind,
        count=count or len(rows),
        mode=mode,
        assessment="exploratory",
        level="Adaptive",
    )
    body = dict(rounds=list(rows), setup=setup, status="complete")
    body.update(changes)
    return dict(id=str(stamp), updated=stamp, body=body)


def run(*items, **kw):
    return a.dashboard(items, a.Filters(**kw))


def test_empty_single_zero_and_weighting():
    assert run().average is None and not run().history
    first = session(turn(0, criteria={"Technical correctness": {"score": 0}}))
    assert run(first).average == 0
    second = session(
        turn(100, criteria={"Reasoning": {"score": 90}}), turn(80), stamp=101
    )
    result = run(first, second)
    assert result.average == 60 and result.total == result.completed == 2
    assert [(c.count, c.average) for c in result.criteria] == [(1, 90), (1, 0)]
    assert result.topics[0].level == "Developing"
    assert result.history[0].date == 101


def test_sample_network():
    rows = []
    for title, value in zip(
        ["Implementation", "Data flow", "Test behavior", "Design", "Boundaries"],
        [84.0, 48.0, 88.0, None, 95.1],
        strict=True,
    ):
        path = "model/network.py"
        t = turn(
            value,
            title + " · " + path,
            focus=path,
            correct=["PRIVATE"],
            observations=[
                dict(verdict="demonstrated", concept="logic", quote="PRIVATE")
            ],
        )
        if value is None:
            t = dict(
                topic=t["topic"],
                evaluation_failed=True,
                grading_status="unavailable",
                score=None,
                missing=["phantom"],
            )
        if value == 48.0:
            t.update(
                correct=[],
                observations=[
                    dict(verdict="incorrect", concept=x)
                    for x in (
                        "Bias is subtracted.",
                        "Claims bias is subtracted from the total",
                        "Says activation is calculated as sum of weights and inputs minus the bias",
                        "Activation is calculated using subtraction of bias.",
                        "Incorrect activation threshold",
                    )
                ],
            )
        rows.append(t)
    data = run(
        session(
            *rows,
            repository={"repo": "test/model", "commit": "a" * 40, "files": ["PRIVATE"]},
        )
    )
    assert (
        data.attempted,
        data.scored,
        data.counts["Unavailable"],
        data.availability,
    ) == (5, 4, 1, 80)
    assert data.average == 78.775 and f"{data.average:.1f}" == "78.8"
    assert len(data.topics) == 4 and all(
        t.level == "Insufficient evidence" for t in data.topics
    )
    assert sum(t.high and bool(t.strengths) for t in data.topics) == 3
    assert len(next(t for t in data.topics if "Data flow" in t.name).findings) == 2
    assert "Data flow" in data.plan[0].topic and data.plan[0].priority == "High"
    assert "model/network.py" in data.plan[0].exercise and data.plan[0].question == 2
    assert "bias sign" in data.plan[0].exercise
    assert "Design" not in str(data.plan) and "PRIVATE" not in data.model_dump_json()
    assert data.history[0].commit == "a" * 40


def test_states_and_provenance():
    old = session(dict(score=20), report=dict(overall=20))
    qual = session(
        dict(assessment_version="4.3.3", grading_status="feedback"),
        report=dict(formative=True),
        stamp=102,
    )
    assert run(old, qual).availability is None
    assert run(old).history[0].historical == 20
    mixed = session(
        turn(75),
        turn(0, skipped=True),
        turn(0, disposition="manipulation"),
        turn(None, grading_status="uncertain"),
        turn(None, grading_status="reference_only"),
        turn(93, evaluation_failed=True),
        count=7,
        stamp=103,
    )
    result = run(old, qual, mixed)
    assert result.scored == 1 and result.average == 75 and result.availability == 25
    assert result.counts == {
        "Scored": 1,
        "Non-assessable": 1,
        "Skipped": 1,
        "Uncertain": 1,
        "Feedback only": 2,
        "Unavailable": 1,
        "Unanswered": 1,
        "Earlier scores": 1,
    }
    assert result.attempted == 7 and len(result.plan) == 1
    assert not run(session(dict(score=None, evaluation_failed=True))).denominator
    assert (
        run(
            session(dict(score=None, evaluation_failed=True), score_policy="4.5")
        ).availability
        == 0
    )
    assert run(session(turn(99, rubric_version=2))).average is None


def test_simulation_and_pending():
    item = session(
        turn(13, "hidden label", missing=["secret"]),
        mode="Simulation",
        status="paused",
        count=3,
        current=dict(answer="pending"),
    )
    result = run(item)
    assert result.attempted == 2 and result.counts["Withheld"] == 2
    assert (
        result.average is None
        and not result.plan
        and "hidden label" not in result.model_dump_json()
    )
    item["body"].update(status="complete", current=None)
    assert run(item).average == 13
    p = session(
        status="active",
        score_policy="4.5",
        count=2,
        current={"answer": "saved"},
        failure="failed",
    )
    assert run(p).counts["Unavailable"] == 1
    p["body"]["setup"] = {"immediate": False}
    assert run(p).counts["Withheld"] == 1


def test_filters_and_criteria():
    one = session(turn(80, criteria={"Communication": {"score": 90}}))
    two = session(
        turn(50, rubric="HR", criteria={"Communication": {"score": 60}}),
        stamp=200,
        kind="HR",
    )
    assert run(one, two, start=100, end=200).average == 80
    assert run(one, two, kind="HR").average == 50
    assert len(run(one, two).criteria) == 2
    assert run(one, two, cohort=a.CURRENT).total == 2
    assert run(one, two, assessment="structured").total == 0


def test_repeated_and_resolved():
    miss = turn(40, missing=["loop invariant"])
    result = run(session(miss, miss))
    assert "2 answers" in result.plan[0].reason
    fixed = turn(
        90,
        observations=[
            dict(
                verdict="demonstrated",
                concept="loop invariant",
                quote="preserved after every step",
            )
        ],
    )
    assert not run(session(miss, miss, fixed)).topics[0].findings


def test_private_analytics(local, monkeypatch):
    monkeypatch.setattr(store.settings, "auth", True)
    with TestClient(app) as first, TestClient(app) as other:
        assert first.get("/api/analytics").status_code == 401
        for c, name in ((first, "alice"), (other, "bravo")):
            c.post(
                "/api/auth/register",
                json=dict(username=name, password=secrets.token_urlsafe()),
            ).raise_for_status()
        for extra in (
            dict(kind="Resume"),
            dict(repository={"repo": "example/demo", "commit": "a" * 40}),
        ):
            item = store.create(
                "alice",
                "interview",
                "PRIVATE",
                session(turn(50), report={"overall": 50}, **extra)["body"],
            )
            assert (
                other.get("/api/interviews/" + item["id"] + "/report").status_code
                == 404
            )
        assert other.get("/api/analytics").json()["total"] == 0
        r = first.get("/api/analytics")
        assert r.json()["total"] == 2 and "PRIVATE" not in r.text
        for params in ("owner=alice", "start=2&end=1", "mode=Bad"):
            assert first.get("/api/analytics?" + params).status_code == 422
