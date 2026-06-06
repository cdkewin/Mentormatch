"""Application settings.

Values can be overridden with environment variables. Defaults are fine for the
MVP / local development.
"""
import os


class Settings:
    # In production this MUST come from the environment, not the default.
    secret_key: str = os.getenv("MENTORMATCH_SECRET_KEY", "dev-secret-change-me")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = int(
        os.getenv("MENTORMATCH_TOKEN_MINUTES", "1440")  # 24h
    )
    database_url: str = os.getenv(
        "MENTORMATCH_DATABASE_URL", "sqlite:///./mentormatch.db"
    )


settings = Settings()
