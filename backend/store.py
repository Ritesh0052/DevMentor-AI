"""Owner-scoped aggregates. A turn and its complete tool transcript commit together."""

import json
import sqlite3
import time
from contextlib import contextmanager
from uuid import uuid4

from .config import FAST, settings
from .llm import Preferences, Problem


@contextmanager
def db():
    settings.data.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(settings.data / "mentor.sqlite", timeout=5)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys=ON")
        with con:
            yield con
    finally:
        con.close()


def init():
    with db() as c:
        c.execute("PRAGMA journal_mode=WAL")
        if c.execute("PRAGMA user_version").fetchone()[0] > 1:
            raise RuntimeError("Newer database")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, password TEXT, prefs TEXT NOT NULL DEFAULT '{}');
        INSERT OR IGNORE INTO users(id) VALUES('local');
        CREATE TABLE IF NOT EXISTS tokens(hash TEXT PRIMARY KEY, owner TEXT REFERENCES users(id) ON DELETE CASCADE, expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS items(
         id TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
         kind TEXT NOT NULL, name TEXT NOT NULL, created REAL NOT NULL, updated REAL NOT NULL,
         body TEXT NOT NULL, digest TEXT, UNIQUE(owner,kind,digest));
        CREATE INDEX IF NOT EXISTS by_user ON items(owner,kind,updated);
        CREATE TABLE IF NOT EXISTS turns(
         seq INTEGER PRIMARY KEY, chat TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
         request TEXT NOT NULL, body TEXT NOT NULL, UNIQUE(chat,request));
        PRAGMA user_version=1;
        """)


def prefs(owner: str, value: Preferences | None = None) -> Preferences:
    with db() as c:
        if value:
            c.execute(
                "UPDATE users SET prefs=? WHERE id=?", (value.model_dump_json(), owner)
            )
        raw = c.execute("SELECT prefs FROM users WHERE id=?", (owner,)).fetchone()[0]
        if raw == "{}" and settings.provider == "groq":
            return Preferences(provider="groq", model=FAST)
        return Preferences.model_validate_json(raw)


def create(owner, kind, name, body=None, digest=None):
    uid = uuid4().hex
    now = time.time()
    try:
        with db() as c:
            c.execute(
                "INSERT INTO items VALUES(?,?,?,?,?,?,?,?)",
                (uid, owner, kind, name, now, now, json.dumps(body or {}), digest),
            )
    except sqlite3.IntegrityError as e:
        raise Problem("Already uploaded.", 409) from e
    return get(owner, kind, uid)


def unpack(row):
    if not row:
        raise Problem("Item not found.", 404)
    data = dict(row)
    data.pop("owner")
    data["body"] = json.loads(data["body"])
    return data


def get(owner, kind, uid):
    with db() as c:
        return unpack(
            c.execute(
                "SELECT * FROM items WHERE owner=? AND kind=? AND id=?",
                (owner, kind, uid),
            ).fetchone()
        )


def listing(owner, kind):
    with db() as c:
        return [
            unpack(r)
            for r in c.execute(
                "SELECT * FROM items WHERE owner=? AND kind=? ORDER BY updated DESC",
                (owner, kind),
            )
        ]


def save(owner, item):
    with db() as c:
        n = c.execute(
            "UPDATE items SET body=?,name=?,updated=? WHERE id=? AND owner=? AND updated=?",
            (
                json.dumps(item["body"]),
                item["name"],
                time.time(),
                item["id"],
                owner,
                item["updated"],
            ),
        )
        if not n.rowcount:
            raise Problem("Item changed. Refresh and retry.", 409)
    return get(owner, item["kind"], item["id"])


def delete(owner, kind, uid):
    with db() as c:
        if kind == "resume":
            # Leave previous questions and grades intact. Future questions
            # must not depend on a deleted profile.
            c.execute(
                """UPDATE items SET body=json_set(body,'$.setup.resume',''),updated=?
                    WHERE owner=? AND kind='interview' AND json_extract(body,'$.setup.resume')=?""",
                (time.time(), owner, uid),
            )
        if not c.execute(
            "DELETE FROM items WHERE owner=? AND kind=? AND id=?", (owner, kind, uid)
        ).rowcount:
            raise Problem("Item not found.", 404)


def history(owner, uid):
    get(owner, "chat", uid)
    with db() as c:
        return [
            json.loads(r[0])
            for r in c.execute(
                "SELECT body FROM turns WHERE chat=? ORDER BY seq", (uid,)
            )
        ]


def commit_turn(owner, chat, request, turn, replace=False):
    uid = chat["id"]
    with db() as c:
        if not c.execute(
            "UPDATE items SET updated=? WHERE owner=? AND id=? AND updated=?",
            (time.time(), owner, uid, chat["updated"]),
        ).rowcount:
            raise Problem("Conversation changed. Reload.", 409)
        if replace:
            c.execute(
                "DELETE FROM turns WHERE seq=(SELECT max(seq) FROM turns WHERE chat=?)",
                (uid,),
            )
        c.execute(
            "INSERT INTO turns(chat,request,body) VALUES(?,?,?)",
            (
                uid,
                request,
                json.dumps({**turn, "created": time.time(), "request": request}),
            ),
        )


def context(turns, budget=6000):
    groups = []
    for turn in reversed(turns[-10:]):
        pair = [
            {"role": "user", "content": turn["question"]},
            *turn.get("trace", []),
            {"role": "assistant", "content": turn["answer"]},
        ]
        cost = len(json.dumps(pair, ensure_ascii=False))
        if cost > budget:
            # Never drop the cutoff point when the latest partial exceeds history.
            if (
                not groups
                and turn.get("finish_reason") == "length"
                and not turn.get("trace")
            ):
                question = turn["question"][: budget // 3]
                return [
                    {"role": "user", "content": question},
                    {
                        "role": "assistant",
                        "content": turn["answer"][-(budget - len(question)) :],
                    },
                ]
            break
        budget -= cost
        groups.append(pair)
    return [msg for group in reversed(groups) for msg in group]
