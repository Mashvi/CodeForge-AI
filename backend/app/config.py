
import os
from pathlib import Path

from dotenv import load_dotenv

# Load backend/.env regardless of the working directory
BACKEND_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BACKEND_DIR / ".env")


class Settings:
    APP_NAME = os.getenv("APP_NAME", "CodeForge-AI")
    APP_ENV = os.getenv("APP_ENV", "development")

    DATABASE_URL = os.getenv("DATABASE_URL")

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    FRONTEND_URL = os.getenv(
        "FRONTEND_URL",
        "http://localhost:5173"
    )


settings = Settings()


def validate_settings():
    missing = []

    if not settings.DATABASE_URL:
        missing.append("DATABASE_URL")

    if not settings.JWT_SECRET_KEY:
        missing.append("JWT_SECRET_KEY")

    if settings.JWT_SECRET_KEY and len(settings.JWT_SECRET_KEY) < 32:
        missing.append("JWT_SECRET_KEY (must be at least 32 characters)")

    if missing:
        raise RuntimeError(
            "Missing or invalid configuration: " + ", ".join(missing)
        )
