"""Environment-backed application settings."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True, slots=True)
class Settings:
    environment: str = os.getenv("HYDRA_ENV", "development")
    database_path: Path = Path(os.getenv("HYDRA_DATABASE_PATH", "./data/hydra.sqlite3"))
    currency_name: str = os.getenv("HYDRA_CURRENCY_NAME", "Booty Bucks")
    currency_symbol: str = os.getenv("HYDRA_CURRENCY_SYMBOL", "BB")
    ai_enabled: bool = os.getenv("HYDRA_AI_ENABLED", "false").lower() == "true"

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


settings = Settings()
