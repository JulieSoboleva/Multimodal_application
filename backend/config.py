import os
from functools import lru_cache
from pathlib import Path
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    """Application configuration sourced from environment variables."""

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    text_model: str = os.getenv("OPENAI_TEXT_MODEL", "gpt-4o-mini")
    vision_model: str = os.getenv("OPENAI_VISION_MODEL", "gpt-4o-mini")

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True

    history_file: Path = Field(
        default=Path("history.json"),
        description="Путь к файлу хранения последних запросов.",
    )
    max_history_items: int = Field(
        default=10, description="Сколько записей истории сохранять."
    )
    request_timeout: int = Field(
        default=60, description="Таймаут HTTP-запросов (секунды)."
    )
    selenium_headless: bool = Field(
        default=os.getenv("SELENIUM_HEADLESS", "true").lower() not in {"0", "false", "no"},
        description="Запускать ли Chrome в headless-режиме.",
    )
    selenium_wait_timeout: int = Field(
        default=int(os.getenv("SELENIUM_WAIT_TIMEOUT", 15)),
        description="Таймаут ожидания загрузки страницы Selenium (секунды).",
    )

    model_config = {
        "populate_by_name": True,
        "extra": "ignore",
        "env_file": ".env",
    }

settings = Settings()