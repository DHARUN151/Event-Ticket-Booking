"""Application settings, read from environment variables with safe dev defaults."""
import os


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
    secret_key: str = os.getenv("SECRET_KEY", "dev-only-change-me")
    jwt_algorithm: str = "HS256"
    token_ttl_minutes: int = int(os.getenv("TOKEN_TTL_MINUTES", "120"))
    cors_origins: list[str] = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")


settings = Settings()
