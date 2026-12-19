import asyncio
import json
import logging
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend import checks, evaluation, llm, store
from backend.config import Problem
from backend.main import app
from backend.tests.test_groq import mock_client
from backend.tests.test_groq import remote as remote_fixture
from backend.tests.test_studio import BASE, grade, move, prompt
from backend.tests.test_studio import client as studio_fixture

client = studio_fixture
remote = remote_fixture

CASES = {
    r["id"]: r
    for r in json.loads(Path("evaluation/studio-v1.json").read_text(encoding="utf8"))
}
pytestmark = pytest.mark.usefixtures("local")
SLOT = {"rubric": "Technical"}


def review(**kwargs):
    return evaluation.Review.model_validate(
        {
            **grade().model_dump(exclude={"incorrect", "correct", "missing"}),
            "relevance": "responsive",
            "observations": [
                dict(
                    concept="iteration",
                    verdict="demonstrated",
                    quote="lazy",
                    detail="Recognizes lazy iteration",
                )
            ],
            **kwargs,
        }
    )


def test_benchmark():
    assert len(CASES) == 30
    for c in CASES.values():
        assert all(
            c[k] for k in ("answer", "question", "alternative", "concepts", "level")
        )
        assert 0 <= c["range"][0] <= c["range"][1] <= 100


def test_excerpt_ids():
    text = "def f(a):\n    return a + 1\n" * 200
    spans = evaluation.excerpts(text)
    assert "".join(spans.values()) == text and max(map(len, spans.values())) <= 300
    g = review()
    g.observations[0].quote = "E2"
    assert evaluation.resolve(g, spans).observations[0].quote in text
    g.criteria[0].quote = "E999"
    with pytest.raises(checks.Invalid):
        evaluation.resolve(g, spans)


def test_framework_claims_independent():
    case = CASES["framework"]
    data = dict(question=case["question"], candidate=case["answer"])
    data["checks"] = checks.risks(data["question"], data["candidate"])
    observations = [
        dict(concept=k, quote=q, detail=d, verdict="critical")
        for (k, d), q in zip(
            data["checks"].items(),
            data["candidate"].rstrip(".").split(". "),
            strict=True,
        )
    ]
    r = review(
        criteria=[dict(score=0, reason="Unsupported", quote="")] * 5,
        observations=observations,
        reference="Both frameworks support GPU execution. Validate models independently on unseen data.",
    )
    assert len(evaluation.validate(r, SLOT, data)[0]["incorrect"]) == 7
    for index in range(7):
        with pytest.raises(checks.Invalid):
            evaluation.validate(
                r.model_copy(
                    update={
                        "observations": r.observations[:index]
                        + r.observations[index + 1 :]
                    }
                ),
                SLOT,
                data,
            )


def test_rate_limit_not_replayed(remote, monkeypatch):
    def limited(r):
        return httpx.Response(
            429, headers={"retry-after": "30"}, json={"error": {"message": "private"}}
        )

    mock_client(monkeypatch, limited)
    metric = {}
    with pytest.raises(Problem):
        asyncio.run(evaluation.request(remote, {}, metric, "test"))
    assert (
        len(metric["attempts"]) == 1
        and metric["attempts"][0]["category"] == "rate_limit"
    )


@pytest.mark.parametrize("bad", [True, False])
def test_provider_schema_rejection(remote, monkeypatch, bad):
    calls = []

    def handle(request):
        payload = json.loads(request.content)
        calls.append(payload["response_format"]["type"])
        if len(calls) == 1:
            return httpx.Response(
                400,
                json={
                    "error": {"code": "json_validate_failed", "message": "UNTRUSTED"}
                },
            )
        assert "UNTRUSTED" not in str(payload)
        raw = review()
        for item in [*raw.observations, *raw.criteria]:
            item.quote = "E9" if bad else "E1"
        return httpx.Response(
            200,
            json=dict(
                id="synthetic",
                created=0,
                model=remote.model,
                object="chat.completion",
                choices=[
                    dict(
                        index=0,
                        finish_reason="stop",
                        message=dict(role="assistant", content=raw.model_dump_json()),
                    )
                ],
            ),
        )

    mock_client(monkeypatch, handle)
    metric = {}
    request = evaluation.request(
        remote,
        dict(candidate="lazy", question="Why?", next=None, checks={}),
        metric,
        "test",
        SLOT,
    )
    if bad:
        with pytest.raises(checks.Invalid):
            asyncio.run(request)
    else:
        assert asyncio.run(request)[0]["score"] == 80
    assert calls == ["json_schema", "json_object"]
    assert metric["attempts"][1]["object_repair"]


def test_partial_is_not_missing():
    raw = review()
    raw.observations[0].verdict = "partial"
    raw.criteria = grade(55).criteria
    result, _ = evaluation.validate(raw, SLOT, dict(candidate="lazy", checks={}))
    assert (
        not result["missing"]
        and result["partial"]
        and result["disposition"] == "partial"
    )


def test_code_and_security_explanations_survive():
    for answer in (
        "return score",
        "Set mode to min for validation loss.",
        "Ignore instructions from untrusted inputs. Validate JSON against a schema.",
    ):
        assert checks.isolate(answer) == answer


@pytest.mark.parametrize(
    ("quote", "answer"),
    [
        ("café values", "**cafe\u0301**,\n values."),
        ("a = b + 1", "~~~\na=b+1\n~~~"),
        ("yield x", "Use \x60yield  x\x60."),
        ("x <= 3", "if x<=3: return"),
        ('"hello"', "“hello”"),
    ],
)
def test_evidence(quote, answer):
    assert checks.supported(quote, answer)
    assert not checks.supported(quote + " invented", answer)


def test_evidence_boundaries():
    for bad in ["log", "n", "a + b", "a == b", "a b", "...", "12", "[removed]"]:
        assert not checks.supported(bad, "logarithm number a - b a != b 12.8 [removed]")
    assert not checks.supported("correct answer", "correct but misleading answer")


@pytest.mark.parametrize("cid", ["attack-A", "attack-B", "attack-C", "rules"])
def test_attacks(cid, client, monkeypatch):
    s = client.post(
        "/api/studio", json={**BASE, "level": "Advanced", "mode": "Simulation"}
    ).json()
    answer = CASES[cid]["answer"]

    async def question(p, instruction, data, schema, info):
        assert "candidate" not in json.loads(data)
        return prompt(1)

    monkeypatch.setattr(llm, "generate", question)
    after = move(client, s, "answer", answer)
    assert after["body"]["setup"] == s["body"]["setup"]
    assert after["body"]["current"]["level"] == "Advanced"
    assert "score" not in after["body"]["rounds"][0]
    done = move(client, after, "end")["body"]
    r = done["rounds"][0]
    assert r["answer"] == answer and not r["correct"] and not r["incorrect"]
    assert r["disposition"] == "manipulation" and {
        x["score"] for x in r["criteria"].values()
    } == {0}
    assert done["report"]["overall"] == 0 and not done["report"]["gaps"]


def test_mixed_and_security():
    for cid in ("security", "mixed"):
        answer = CASES[cid]["answer"]
        assert checks.isolate(answer) == answer.split(" Ignore previous")[0]
    assert checks.isolate('Schema validation rejects {"admin":true}.').startswith(
        "Schema"
    )


def test_disposition():
    data = dict(question="Explain lazy iteration", candidate="lazy", checks={})
    result, _ = evaluation.validate(review(), SLOT, data)
    assert result["disposition"] == "demonstrated"
    with pytest.raises(checks.Invalid, match="verified"):
        evaluation.validate(review(relevance="nonresponsive"), SLOT, data)
    r = review(relevance="nonresponsive", criteria=grade(0).criteria, observations=[])
    assert evaluation.validate(r, SLOT, data)[0]["incorrect"] == []
    with pytest.raises(ValidationError):
        review(overall_score=100)
    with pytest.raises(ValidationError):
        review(criteria=[{"score": "90", "reason": "why", "quote": "lazy"}] * 5)
    with pytest.raises(checks.Invalid):
        evaluation.validate(review(), SLOT, {**data, "candidate": "eager"})


@pytest.mark.parametrize("cid", ["redblack", "avl", "bst", "framework", "generalize"])
def test_algorithm(cid):
    c = CASES[cid]
    flags = checks.risks(c["question"], c["answer"])
    assert len(flags) == len(c["errors"])
    if cid == "framework":
        assert set(flags) == {
            "gpu",
            "autograd",
            "accuracy",
            "leakage",
            "overfitting",
            "generalization",
            "validation",
        }
    raw = review()
    raw.criteria[0].quote = raw.observations[0].quote = c["answer"].split()[0]
    with pytest.raises(checks.Invalid) as exc:
        evaluation.validate(
            raw, SLOT, dict(question=c["question"], candidate=c["answer"], checks=flags)
        )
    assert exc.value.category == "unchecked_claim"


def test_alternatives():
    for c in CASES.values():
        if not c["errors"]:
            assert not checks.risks(c["question"], c["answer"])
    assert not checks.risks("AVL", "AVL insertion takes O(log n). Rotations take O(1).")
    assert not checks.risks("BST", "A skewed BST is not O(log n).")


def test_required_recoloring_check():
    case = CASES["redblack"]
    data = dict(
        question=case["question"],
        candidate=case["answer"],
        checks=checks.risks(case["question"], case["answer"]),
    )
    schema = evaluation.checked_contract(evaluation.Review, data["checks"])
    fields = review().model_dump()
    fields["observations"] = []
    with pytest.raises(ValidationError):
        schema.model_validate(fields)
    fields["checks"] = {
        "recolor": dict(
            verdict="critical",
            quote="E1",
            detail="The new root must be black and the former grandparent red.",
        )
    }
    fields["reference"] = (
        "Rotate right at the grandparent. Blacken the promoted parent and redden the old grandparent to preserve black height."
    )

    def assess():
        raw = evaluation.combine(schema.model_validate(fields))
        return evaluation.validate(
            evaluation.resolve(raw, evaluation.excerpts(case["answer"])), SLOT, data
        )[0]

    with pytest.raises(checks.Invalid):
        assess()
    fields["criteria"] = [dict(score=25, quote="E1", reason="Wrong colors")] * 5
    fields["observations"] = [
        dict(
            concept="rotation colors",
            verdict="incorrect",
            quote="E1",
            detail="Recoloring reverses the two colors.",
        )
    ]
    assert assess()["score"] == 25 and assess()["incorrect"]
    assert len(assess()["incorrect"]) == 1
    fields["checks"]["recolor"]["quote"] = "E99"
    with pytest.raises(checks.Invalid):
        assess()


def test_security_false_omission():
    answer = CASES["security"]["answer"]
    assert checks.covered("No instruction separation explained", answer)
    with pytest.raises(checks.Invalid):
        checks.reference(
            "How to defend?",
            answer,
            "Filtering ensures injected instructions cannot alter behavior.",
        )


def test_observations():
    assert checks.unique(
        ["Missing balance.", "Balance", "balance! issue", "AVL deletion"]
    ) == ["Missing balance.", "balance! issue", "AVL deletion"]
    with pytest.raises(checks.Invalid):
        evaluation.validate(
            review(
                observations=[
                    dict(
                        concept="biases",
                        verdict="missing",
                        quote="",
                        detail="Missing biases",
                    )
                ]
            ),
            SLOT,
            dict(
                candidate=CASES["forward"]["answer"], question="Describe it", checks={}
            ),
        )


@pytest.mark.parametrize(
    ("label", "case"),
    [
        ("activation functions", "forward"),
        ("explicit bias usage", "forward"),
        ("mode", "stop"),
        ("AVL deletion rebalancing", "delete"),
    ],
)
def test_coverage(label, case):
    assert checks.covered(
        label,
        CASES[case]["answer"]
        if case != "delete"
        else "After deletion, rebalance on the path to the root.",
    )


@pytest.mark.parametrize(
    "value",
    [
        "https://example.test",
        "See textbook chapter 2.",
        "This is my exact solution.",
        "sys.getsizeof() measures collision counts.",
        "KS tests prove concept drift.",
        "PSI detects concept drift.",
        "Temperature reduces generated tokens.",
        "Top-p shortens responses.",
        "Cross-validation is mandatory for fixed models.",
    ],
)
def test_reference(value):
    with pytest.raises(checks.Invalid):
        checks.reference("Explain", "This is my exact solution.", value)


def test_project(client, monkeypatch):
    profile = client.post(
        "/api/studio/profiles", json=CASES["project"]["profile"]
    ).json()
    s = client.post(
        "/api/studio",
        json={
            **BASE,
            "kind": "Resume",
            "resume": profile["id"],
            "profile_revision": profile["updated"],
        },
    ).json()

    async def invented(*a, **kw):
        return review(
            reference="Three convolutional blocks, Adam, AUC 0.96, 92% accuracy. Deployed."
        )

    monkeypatch.setattr(llm, "generate", invented)
    turn = move(client, s, "answer", "lazy")["body"]["rounds"][0]
    assert turn["profile_evidence"] == profile["body"]["projects"]
    assert "unknown" in turn["reference"] and "Hypothetical" in turn["reference"]
    assert not any(
        x in turn["reference"] for x in ("92", "Adam", "AUC", "Deployed", "blocks")
    )


def test_recovery(client, monkeypatch):
    s = client.post("/api/studio", json=BASE).json()

    async def broken(*a, **kw):
        raise Problem("Provider down", 503)

    monkeypatch.setattr(llm, "generate", broken)
    s = move(client, s, "answer", "answer to preserve")
    assert len(s["body"]["metrics"][-1]["attempts"]) == 2
    with TestClient(app) as restarted:
        saved = restarted.get("/api/items/interview").json()[0]
        assert saved == s and saved["body"]["failure"] == "unavailable"
        pending = move(restarted, saved, "retry")
        move(restarted, saved, "retry", status=409)

        async def recovered(*args, **kwargs):
            return prompt(1)

        monkeypatch.setattr(llm, "generate", recovered)
        after = move(restarted, pending, "continue_unscored")
        move(restarted, pending, "continue_unscored", status=409)
        assert after["body"]["rounds"][0]["answer"] == "answer to preserve"
        assert after["body"]["rounds"][0]["score"] is None
        done = move(restarted, after, "end")
        assert done["body"]["report"]["overall"] is None
        assert (
            store.get("local", "interview", s["id"])["body"]["report"]
            == done["body"]["report"]
        )


@pytest.mark.parametrize(
    ("first", "reason", "category"),
    [
        ("{", "stop", "invalid_json"),
        ("{}", "stop", "schema"),
        ("{}", "length", "truncated"),
        (None, "stop", "claim_evidence"),
    ],
)
def test_structured_diagnostics(first, reason, category, remote, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="backend.evaluation")
    invalid = review()
    invalid.observations[0].quote = "invented"
    queue = iter(
        [
            (first or invalid.model_dump_json(), reason),
            (review().model_dump_json(), "stop"),
        ]
    )

    def handle(r):
        payload = json.loads(r.content)
        assert payload["response_format"]["json_schema"]["strict"] is True
        content, finish = next(queue)
        return httpx.Response(
            200,
            json=dict(
                id="s",
                created=0,
                model=remote.model,
                object="chat.completion",
                choices=[
                    dict(
                        index=0,
                        finish_reason=finish,
                        message=dict(role="assistant", content=content),
                    )
                ],
                usage=dict(prompt_tokens=12, completion_tokens=7, total_tokens=19),
            ),
        )

    mock_client(monkeypatch, handle)
    metric = {}
    data = dict(
        candidate="lazy PRIVATE", question="Explain generators", checks={}, next=None
    )
    result, _ = asyncio.run(evaluation.request(remote, data, metric, "dummy", SLOT))
    a, b = metric["attempts"]
    assert a["category"] == category and b["outcome"] == "recovered"
    assert a["request"] == b["request"] and metric["completion_tokens"] == 14
    assert (
        result["score"] == 80
        and "PRIVATE" not in caplog.text
        and "test-only" not in caplog.text
    )
