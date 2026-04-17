# backend/app/core/config.py

from pydantic_settings import BaseSettings
from typing import Literal
from functools import lru_cache


class Settings(BaseSettings):
    # --- App ---
    APP_ENV: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True
    APP_NAME: str = "FamilyConnect"
    API_V1_PREFIX: str = "/api/v1"

    # --- Database ---
    DATABASE_URL: str

    # --- JWT ---
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Mavjud Settings classga:
    TELEGRAM_BOT_TOKEN: str = ""
    OPERATOR_CHAT_ID: str = ""

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379"

    # --- CORS ---
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
