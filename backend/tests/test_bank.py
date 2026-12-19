import sqlite3
from bisect import bisect_left
from collections import Counter
from heapq import heapify, heappop

import pytest

from backend import bank
from backend.rubric import TECH


def test_inventory():
    assert Counter(q.subject for q in bank.active()) == dict(
        dsa=15, ai=5, ml=10, dl=5, py=5, db=5, rag=5
    )
    assert sum(TECH.values()) == 100
    for q in bank.BANK:
        assert q.question and q.assumptions and q.optional and q.alternative
        assert all(
            r.criterion in TECH and r.expected in q.reference and r.partial
            for r in q.requirements
        )
        assert q.optional not in q.prompt
        assert bank.Question.model_validate_json(q.model_dump_json()) == q


@pytest.mark.parametrize(
    "bad",
    [
        {"version": 2},
        {"subject": "invented"},
        {"level": "unknown"},
        {"question": ""},
        {"rubric_version": 0},
    ],
)
def test_bad_question(bad):
    row = bank.BANK[0].model_dump()
    with pytest.raises(ValueError):
        bank.load([row | bad])


def test_bad_requirements(monkeypatch):
    q = bank.BANK[0]
    row = q.model_dump()
    with pytest.raises(ValueError):
        bank.load([row, row])
    for bad in (
        {"weight": 0},
        {"criterion": "length"},
        {"expected": ""},
        {"misconception": ""},
    ):
        with pytest.raises(ValueError):
            bank.load([row | {"requirements": [row["requirements"][0] | bad]}])
    with pytest.raises(ValueError):
        bank.load([row | {"requirements": [row["requirements"][0]] * 2}])
    monkeypatch.setattr(bank, "BANK", [q.model_copy(update={"review": "Draft"})])
    assert not bank.active()


def test_examples():
    # Trusted examples only, never interpret submitted code.
    h = [1, 3, 2, 8, 9, 4, 7]
    heapify(h)
    assert heappop(h) == 1 and h[0] == 2 and h[2] == 4
    assert [bisect_left([1, 2, 2, 5], x) for x in [2, 7]] == [1, 4]
    assert bisect_left([], 1) == 0
    a = [[0]]
    b = a[:]
    b[0].append(1)
    b[0] = []
    assert a == [[0, 1]]
    db = sqlite3.connect(":memory:")
    try:
        sql = "with l(id) as (values(1),(2)),r(id) as (values(1)) select l.id,r.id from l left join r on l.id=r.id"
        assert db.execute(sql + " and r.id=1").fetchall() == [(1, 1), (2, None)]
        assert db.execute(sql + " where r.id=1").fetchall() == [(1, 1)]
    finally:
        db.close()
    dp = [0] * 5
    for c in range(4, 1, -1):
        dp[c] = max(dp[c], dp[c - 2] + 3)
    assert dp[4] == 3
