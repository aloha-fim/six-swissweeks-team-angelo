from functools import cached_property

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://aura:aura@localhost:5432/aura"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # Copilot. Empty key -> deterministic mock answers.
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-6"

    @cached_property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
