import sqlite3

import pytest

from backend import store as s
from backend.llm import Problem


def test_turns(local):
    a, b = [s.create(local, "chat", x) for x in ("A", "B")]
    turn = {
        "question": "why",
        "answer": "because",
        "trace": [
            {"role": "assistant", "tool_calls": []},
            {"role": "tool", "content": "42"},
        ],
    }
    s.commit_turn(local, a, "1", turn)
    s.init()
    assert not s.history(local, b["id"])
    assert len(s.context(s.history(local, a["id"]))) == 4
    assert not s.context([turn], 5)
    with pytest.raises(Problem):
        s.commit_turn(local, a, "2", turn)
    a = s.get(local, "chat", a["id"])
    with pytest.raises(sqlite3.IntegrityError):
        s.commit_turn(local, a, "1", turn)
    a["name"] = "renamed"
    assert s.save(local, a)["name"] == "renamed"
    with pytest.raises(Problem):
        s.history("other", a["id"])
    s.delete(local, "chat", a["id"])
    with s.db() as c:
        assert not c.execute("SELECT * FROM turns").fetchall()
