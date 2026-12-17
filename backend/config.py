from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_prefix="DM_")
    provider: Literal["groq", "local"] = "groq"
    groq_key: SecretStr | None = Field(
        default=None, validation_alias="GROQ_API_KEY", repr=False
    )
    groq_rpm: int = Field(6, ge=1, le=1000)
    groq_timeout: int = Field(35, ge=5, le=120)
    groq_fast_output: int = Field(2048, ge=128, le=8192)
    groq_advanced_output: int = Field(4096, ge=128, le=8192)
    # Retain the original limit for nonstreaming structured operations.
    groq_output: int = Field(1200, ge=128, le=4096)
    history_chars: int = Field(6000, ge=500, le=20000)
    data: Path = Path("data")
    local_url: str = "http://localhost:11434/v1"
    hosted_url: str = "https://api.openai.com/v1"
    key: SecretStr | None = None
    chat: str = "qwen3:4b"
    embed: str = "nomic-embed-text:latest"
    timeout: int = Field(180, ge=5, le=600)
    auth: bool = False
    upload_bytes: int = Field(5_000_000, ge=1024, le=5_000_000)
    embed_timeout: int = Field(60, ge=5, le=180)
    chunk: int = Field(950, ge=300, le=2000)
    overlap: int = Field(100, ge=0, le=250)
    search_key: SecretStr | None = None
    mcp_url: str = ""


FAST = "openai/gpt-oss-20b"
ADVANCED = "openai/gpt-oss-120b"
GROQ_URL = "https://api.groq.com/openai/v1"


class Problem(Exception):
    def __init__(self, message: str, status: int = 400):
        self.status = status
        super().__init__(message)


settings = Settings()
