from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    ENV: str = "development"

    OPENAI_API_KEY: str
    REDIS_URL: str

    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", BASE_DIR / ".env"), env_file_encoding="utf-8"
    )


settings = Settings()  # type: ignore
