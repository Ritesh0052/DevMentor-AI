import json

import pytest

from backend import bank, llm, store
from backend.tests.test_structured import Q, full, start
from backend.tests.test_studio import BASE, move, prompt
from backend.tests.test_studio import client as studio_fixture

client = studio_fixture


@pytest.mark.parametrize("claim", ["yes:E1", "wrong:E1", "unsure"])
def test_classification_estimate_or_abstention(client, monkeypatch, claim):
    monkeypatch.setattr(bank, "BANK", [Q["fifo"]])

    async def model(p, instruction, data, schema, info):
        return schema(**full(order=claim))

    monkeypatch.setattr(llm, "generate", model)
    item = start(client, count=1, topics=[bank.SUBJECTS["dsa"]])
    a = "The queue has a first entry."
    b = move(client, item, "answer", a)["body"]
    t = b["rounds"][0]
    report = b["report"]
    assert t["reference"] == Q["fifo"].reference
    assert report["attempted"] == 1 and report["overall"] == t["score"]
    if claim == "unsure":
        assert t["score"] is None and report["scored"] == 0
        assert not t["observations"] and report["reference_only"] == 1
    else:
        assert t["grading_status"] == "estimated" and len(t["criteria"]) == 5
        assert t["score"] == (100 if claim == "yes:E1" else 30)
        assert t["observations"][0]["quote"] == a
    assert store.get("local", "interview", item["id"])["body"]["rounds"] == [t]


def test_no_free_form_claims_with_estimate(client, monkeypatch):
    item = client.post("/api/studio", json=BASE).json()

    async def model(p, instruction, data, schema, info):
        return schema(
            status="responsive",
            credit=["E1"],
            errors=[],
            missing=[],
            ratings=[100] * 5,
            reference="The candidate has mastered generators and is ready for hiring.",
            next_question=prompt(1),
        )

    monkeypatch.setattr(llm, "generate", model)
    b = move(client, item, "answer", "Generators produce lazy values.")["body"]
    t = b["rounds"][0]
    assert t["observations"][0]["quote"] == t["answer"]
    assert not t["reference"] and "mastered" not in json.dumps(b)
    assert t["score"] == 100 and len(t["criteria"]) == 5 and b["level"] == "Advanced"
    assert b["current"]["question"] == prompt(1).question


def test_history_isolated(client):
    old = dict(
        version=2,
        status="complete",
        setup=dict(BASE, assessment="exploratory"),
        rounds=[dict(score=92, grading_status="provisional")],
        report=dict(overall=92, assessment="exploratory"),
    )
    item = store.create("local", "interview", "Saved", old)
    s = client.post("/api/studio", json=BASE).json()
    s = move(client, move(client, s, "answer", "lazy"), "end")
    assert s["body"]["report"]["overall"] == 80
    stats = client.get("/api/performance").json()
    assert stats["completed"] == 2 and stats["overall"] is None and not stats["trend"]
    assert (
        client.get("/api/interviews/" + item["id"] + "/report").json() == old["report"]
    )
    assert store.get("local", "interview", item["id"])["body"] == old


def test_project_unknowns():
    from backend.studio import practice_feedback

    unsafe = dict(
        score=15,
        missing=["architecture"],
        reference="Uses a private GPU cluster.",
        observations=[dict(verdict="missing", quote="", detail="No experience")],
    )
    t = practice_feedback(
        {"question": "Describe your project."},
        "Architecture unavailable.",
        unsafe,
        project=True,
    )
    assert t["grading_status"] == "reference_only" and not t["observations"]
    assert "Hypothetical" in t["reference"] and "GPU" not in json.dumps(t)
    assert "missing" not in t and t["score"] is None


def test_estimate_aggregation_excludes_history_and_unavailable():
    from backend.reports import estimated_report

    def estimate(value):
        return dict(
            topic="Python",
            score=value,
            level="Intermediate",
            assessment_version="4.5",
            grading_status="estimated",
            evaluation_version="4.3",
            rubric_version=1,
            criteria={"Reasoning": {"score": value}},
            observations=[],
        )

    rounds = [
        estimate(90),
        dict(score=None, skipped=True),
        dict(topic="SQL", score=None, evaluation_failed=True),
        dict(topic="SQL", score=25, assessment_version="4.3.2"),
        estimate(51),
        dict(topic="Python", score=None, disposition="manipulation"),
    ]
    report = estimated_report(dict(version=2, rounds=rounds, setup={"count": 10}))
    assert report["overall"] == 70.5 and report["topics"] == {"Python": 70.5}
    assert report["criteria"] == {"Reasoning": 70.5}
    assert (
        report["scored"] == 2 and report["attempted"] == 5 and report["completed"] == 6
    )
    assert (
        report["failed"]
        == report["skipped"]
        == report["excluded"]
        == report["nonresponsive"]
        == 1
    )
    assert rounds[3]["score"] == 25
