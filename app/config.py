from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Store application settings loaded from environment variables."""

    app_name: str = "Canadian Immigration Policy RAG API"
    environment: str = "dev"
    allowed_origins: str = "http://127.0.0.1:5173,http://localhost:5173"
    enable_local_ingest: bool = False
    openai_api_key: str | None = None
    openai_model: str = "gpt-5.2"
    rate_limit_enabled: bool = True
    rate_limit_max_requests: int = 10
    rate_limit_window_seconds: int = 60
    trust_proxy_headers: bool = False

    model_config = SettingsConfigDict(env_file=".env")

    def get_allowed_origins(self) -> list[str]:
        """Return CORS origins as a clean list for FastAPI."""
        # The .env file stores origins as one comma-separated string because it
        # is beginner-friendly and easy to override during deployment.
        origins = self.allowed_origins.split(",")

        return [
            origin.strip()
            for origin in origins
            if origin.strip()
        ]


settings = Settings()
