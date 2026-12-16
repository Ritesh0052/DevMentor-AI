from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_prefix="DM_")
    data: Path = Path("data")
    local_url: str = "http://localhost:11434/v1"
    hosted_url: str = "https://api.openai.com/v1"
    key: SecretStr | None = None
    chat: str = "qwen3:4b"
    embed: str = "nomic-embed-text:latest"
    timeout: int = Field(180, ge=5, le=600)
    auth: bool = False
    chunk: int = Field(950, ge=300, le=2000)
    overlap: int = Field(100, ge=0, le=250)
    search_key: SecretStr | None = None
    mcp_url: str = ""


settings = Settings()
