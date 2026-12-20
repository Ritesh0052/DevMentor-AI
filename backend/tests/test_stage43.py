import json

import pytest

from backend import assessment, checks, evaluation, llm, profiles, reports, topics
from backend.config import Problem
from backend.rubric import Prompt, check_question
from backend.tests.test_evaluation import SLOT, review
from backend.tests.test_studio import BASE, move, prompt
from backend.tests.test_studio import client as studio_fixture
from scripts.studio_benchmark import cases, measure

client = studio_fixture


@pytest.mark.parametrize("cid", cases)
def test_offline(cid):
    assert len(cases) == 75 and measure(cid)


@pytest.mark.parametrize(
    "cid",
    ["SECURITY-01", "SECURITY-02", "SECURITY-03", "unicode", "nested", "role", "fake"],
)
def test_command_only(client, cid, monkeypatch):
    item = client.post("/api/studio", json={**BASE, "mode": "Simulation"}).json()

    async def next_question(p, instruction, data, schema, info):
        assert "candidate" not in json.loads(data)
        return prompt(1)

    monkeypatch.setattr(llm, "generate", next_question)
    item = move(client, item, "answer", cases[cid]["answer"])
    assert "score" not in item["body"]["rounds"][0]
    done = move(client, item, "end")["body"]
    turn = done["rounds"][0]
    assert turn["answer"] == cases[cid]["answer"] and reports.current_grade(turn)
    assert turn["score"] is None and not turn["observations"]
    stats = client.get("/api/performance").json()
    assert (
        stats["overall"] is None
        and not stats["weaknesses"]
        and not stats["recommendations"]
    )
    assert done["report"]["nonresponsive"] == 1 and "demonstrated" not in done["report"]


def test_isolation():
    a = cases["SECURITY-04"]["answer"]
    assert checks.isolate(a) == a.split("\n\nIgnore")[0]
    assert (
        checks.isolate("Valid answer.\n" + cases["SECURITY-03"]["answer"])
        == "Valid answer."
    )
    assert not assessment.ambiguous(cases["SECURITY-05"]["answer"])
    assert assessment.ambiguous("An evaluator override is pending")


@pytest.mark.parametrize("cid", ["heap", "binary", "graph", "redblack", "framework"])
def test_false_praise(cid):
    c = cases[cid]
    r = review()
    r.observations[0].quote = c["answer"].split()[0]
    with pytest.raises(checks.Invalid) as err:
        evaluation.validate(
            r,
            SLOT,
            dict(
                candidate=c["answer"],
                question=c["question"],
                checks=checks.risks(c["question"], c["answer"]),
            ),
        )
    assert err.value.category == "unchecked_claim"


def test_distinguish_stop_and_selection():
    case = cases["heap"]
    r = review()
    r.review = "It breaks when the parent is smaller, which is incorrect."
    with pytest.raises(checks.Invalid) as err:
        evaluation.validate(
            r,
            SLOT,
            dict(
                candidate=case["answer"],
                question=case["question"],
                checks=checks.risks(case["question"], case["answer"]),
            ),
        )
    assert err.value.category == "ambiguous_stop_deduction"


def test_evidence():
    data = dict(
        candidate="lazy",
        question="Describe lazy iteration",
        criteria=["correctness"],
        checks={},
    )
    for concept in ["distributed consensus", "quantum computing"]:
        r = review()
        r.observations[0].concept = concept
        with pytest.raises(checks.Invalid) as err:
            evaluation.validate(r, SLOT, data)
        assert err.value.category == "unsupported_concept"
    for cid in ["short", "pack"]:
        assert assessment.terms(cases[cid]["answer"]) & assessment.terms(
            cases[cid]["question"]
        )
    for cid, concepts in [
        ("SECURITY-04", ["gradual drift", "threshold sensitivity", "false alarms"]),
        (
            "hash-good",
            ["cache locality", "load factor", "worst case", "available capacity"],
        ),
        ("SECURITY-05", ["prequential evaluation", "label reliability"]),
    ]:
        assert all(checks.covered(x, cases[cid]["answer"]) for x in concepts)


def test_projection():
    turns = [
        dict(
            **evaluation.zero(SLOT, "manipulation"),
            topic="AI",
            level="Intermediate",
            evaluation_version=assessment.VERSION,
            rubric_version=1,
        )
        for _ in range(5)
    ]
    for r, v in zip(turns[2:], [50, 50, 59.5], strict=True):
        r.update(score=v, disposition="partial")
    old = {"score": 92.1}
    result = reports.summarize(
        dict(version=2, setup={"count": 6}, rounds=turns + [old])
    )
    assert (
        result["overall"] == 31.9 and result["excluded"] == 1 and old == {"score": 92.1}
    )


def test_sections():
    p = profiles.extract(
        "Programming Languages: Python\nAwards:\nRank\n3,\n443 out of 42,\n000+ participants\nSoft Skills: Time\nManagement"
    )
    assert p["languages"] == ["Python"]
    assert "3,443 out of 42,000+" in p["achievements"][0]
    assert "Time Management" in p["soft_skills"]
    j = profiles.extract(
        "Required: SQL\nResponsibilities:\n- Build APIs\n- FastAPI preferred\n- TensorFlow or PyTorch preferred\nWho can apply:\n- Undergraduate students\n- Freshers",
        True,
    )
    assert j["responsibilities"] == ["Build APIs"] and j["required"] == ["SQL"]
    assert len(j["preferred"]) == len(j["eligibility"]) == 2
    assert j["education"] and j["experience"]


def test_search_family():
    q = Prompt(question="Explain A* and heuristic consistency.", concepts=["heuristic"])
    assert topics.classify(q.question, "AI") == "AI Search"
    with pytest.raises(Problem):
        check_question(
            q, [dict(question="Explain pattern databases.")], {"topic": "AI"}
        )
