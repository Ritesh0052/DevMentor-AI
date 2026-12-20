import json

import pytest

from backend import bank, llm, store
from backend.tests.test_structured import Q, full, start
from backend.tests.test_studio import BASE, move, prompt
from backend.tests.test_studio import client as studio_fixture

client = studio_fixture


@pytest.mark.parametrize("claim", ["yes:E1", "wrong:E1", "unsure"])
def test_untrusted_classification(client, monkeypatch, claim):
    monkeypatch.setattr(bank, "BANK", [Q["fifo"]])

    async def model(p, instruction, data, schema, info):
        return schema(**full(order=claim))

    monkeypatch.setattr(llm, "generate", model)
    item = start(client, count=1, topics=[bank.SUBJECTS["dsa"]])
    a = "The queue has a first entry."
    b = move(client, item, "answer", a)["body"]
    t = b["rounds"][0]
    assert t["score"] is None and t["score_source"] is None
    assert not {"criteria", "correct", "incorrect", "missing", "partial"}.intersection(
        t
    )
    assert t["reference"] == Q["fifo"].reference
    assert b["report"]["overall"] is None and b["report"]["answered"] == 1
    if claim == "unsure":
        assert not t["observations"] and b["report"]["reference_only"] == 1
    else:
        assert t["observations"] == [
            dict(quote=a, verdict="compare", detail=t["reference"])
        ]
    assert store.get("local", "interview", item["id"])["body"]["rounds"] == [t]


def test_no_free_form_claims_or_ratings(client, monkeypatch):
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
    assert t["score"] is None and "criteria" not in t and b["level"] == "Intermediate"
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
    assert s["body"]["report"]["overall"] is None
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
