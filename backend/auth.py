"""Local accounts. Only a digest of each random session cookie is stored."""

import secrets
import sqlite3
import time
from collections import deque
from hashlib import sha256
from threading import Lock

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, Field, SecretStr

from .config import settings
from .llm import Problem
from .store import db

router = APIRouter(prefix="/api/auth")
hasher = PasswordHasher()
recent = deque()
lock = Lock()
cookie = "devmentor_session"


class Login(BaseModel):
    username: str = Field(pattern="^[a-z0-9_-]{3,40}$")
    password: SecretStr = Field(min_length=10, max_length=128)


def digest(token):
    return sha256(token.encode()).hexdigest()


def current(request: Request):
    with db() as c:
        row = c.execute(
            "SELECT owner FROM tokens WHERE hash=? AND expires>?",
            (digest(request.cookies.get(cookie, "")), time.time()),
        ).fetchone()
        if not row:
            raise Problem("Please sign in.", 401)
        return row[0]


@router.post("/register")
@router.post("/login")
def sign_in(request: Request, data: Login, response: Response):
    if not settings.auth or data.username == "local":
        raise Problem("Account unavailable.", 403)
    now = time.time()
    with lock:
        while recent and recent[0] < now - 60:
            recent.popleft()
        if len(recent) >= 15:
            raise Problem("Too many attempts. Wait a minute.", 429)
        recent.append(now)
    password = data.password.get_secret_value()
    with db() as c:
        if request.url.path.endswith("/register"):
            try:
                c.execute(
                    "INSERT INTO users(id,password) VALUES(?,?)",
                    (data.username, hasher.hash(password)),
                )
            except sqlite3.IntegrityError as e:
                raise Problem("Name unavailable.", 409) from e
        else:
            row = c.execute(
                "SELECT password FROM users WHERE id=?", (data.username,)
            ).fetchone()
            if not row:
                raise Problem("Invalid credentials.", 401)
            try:
                hasher.verify(row[0], password)
            except VerifyMismatchError as e:
                raise Problem("Invalid credentials.", 401) from e
        token = secrets.token_urlsafe(32)
        c.execute(
            "DELETE FROM tokens WHERE expires<=? OR hash=?",
            (now, digest(request.cookies.get(cookie, ""))),
        )
        c.execute(
            "INSERT INTO tokens VALUES(?,?,?)",
            (digest(token), data.username, now + 28800),
        )
    response.set_cookie(
        cookie,
        token,
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
        max_age=28800,
    )
    return {"user": data.username}


@router.post("/logout")
def logout(request: Request, response: Response):
    with db() as c:
        c.execute(
            "DELETE FROM tokens WHERE hash=?",
            (digest(request.cookies.get(cookie, "")),),
        )
    response.delete_cookie(cookie)
    return {"ok": True}
