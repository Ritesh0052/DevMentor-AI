import httpx
from fastapi import FastAPI

from .config import settings

app = FastAPI(title="DevMentor AI")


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
        "models": models,
        "ready": all(m in models for m in (settings.chat, settings.embed)),
        "auth": settings.auth,
        "hosted": bool(settings.key),
        "chat": settings.chat,
        "embed": settings.embed,
    }
