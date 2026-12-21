import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from chromadb.errors import ChromaError
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import analytics, api, auth, interview, rag, store, studio, workbench
from .config import ADVANCED, FAST, settings
from .llm import Problem


@asynccontextmanager
async def lifespan(app):
    store.init()
    rag.recover()
    async with rag.embedding_session():
        yield


app = FastAPI(title="DevMentor AI", lifespan=lifespan)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
app.include_router(auth.router)
app.include_router(api.router)
app.include_router(analytics.router)
app.include_router(interview.router)
app.include_router(studio.router)
app.include_router(workbench.router)


@app.middleware("http")
async def protect(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin not in {
        f"http://{host}:{port}"
        for host in ["localhost", "127.0.0.1"]
        for port in (5173, 8000)
    }:
        return JSONResponse({"detail": "Invalid origin."}, 403)
    if (
        int(request.headers.get("content-length", "0")) > 5200000
        or "transfer-encoding" in request.headers
    ):
        return JSONResponse({"detail": "Request too large or missing length."}, 413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.exception_handler(Problem)
async def problem(request, e):
    return JSONResponse({"detail": str(e)}, e.status)


@app.exception_handler(RequestValidationError)
async def invalid(request, e):
    return JSONResponse(
        {"detail": "Invalid input. Check required fields, file and limits."}, 422
    )


@app.exception_handler(sqlite3.Error)
@app.exception_handler(ChromaError)
async def storage(request, e):
    return JSONResponse({"detail": "Storage unavailable. Check disk or retry."}, 503)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/ready")
async def ready() -> dict:
    try:
        async with httpx.AsyncClient(timeout=4, trust_env=False) as client:
            response = await client.get(settings.local_url + "/models")
            response.raise_for_status()
            models = [m["id"] for m in response.json()["data"]]
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        models = []
    return {
        "upload_bytes": settings.upload_bytes,
        "models": models,
        "ready": all(m in models for m in (settings.chat, settings.embed)),
        "auth": settings.auth,
        "hosted": bool(settings.key),
        "groq": bool(settings.groq_key),
        "groq_models": [FAST, ADVANCED],
        "chat": settings.chat,
        "embed": settings.embed,
    }


# Serve the compiled UI from the same origin when available.

dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if (dist / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{page:path}", include_in_schema=False)
    def ui(page: str):
        if page.startswith("api/"):
            raise Problem("Unknown route.", 404)
        return FileResponse(dist / "index.html")
