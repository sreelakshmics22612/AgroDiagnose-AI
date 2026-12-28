
import os
from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)


class Settings:

    APP_NAME = "AgroDiagnose AI"
    APP_VERSION = "1.0.0"

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

    JWT_ALGORITHM = os.getenv(
        "JWT_ALGORITHM", "HS256"
    )

    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )


settings = Settings()

if not settings.JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing")

if len(settings.JWT_SECRET_KEY) < 32:
    raise RuntimeError("JWT_SECRET_KEY is too short")
