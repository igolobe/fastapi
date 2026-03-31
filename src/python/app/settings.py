from __future__ import annotations

from pydantic import BaseModel, Field

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ModuleNotFoundError:  # pragma: no cover
    BaseSettings = BaseModel  # type: ignore[misc,assignment]

    class SettingsConfigDict(dict):  # type: ignore[no-redef]
        pass


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", extra="ignore")

    service_name: str = Field(default="banking-rag-fastapi")
    environment: str = Field(default="dev")

    log_level: str = Field(default="INFO")

    # Retrieval defaults
    rag_top_k: int = Field(default=5, ge=1, le=50)

    # Governance defaults
    pii_redaction_enabled: bool = Field(default=True)


settings = Settings()
