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
    booty_bucks_address: str = os.getenv(
        "HYDRA_BOOTYBUCKS_ADDRESS",
        "0x72fe72Bd95D98383bF13A48d3B4e6E9Cd260dE7a",
    )
    hydra_token_address: str = os.getenv(
        "HYDRA_TOKEN_ADDRESS",
        "0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91",
    )
    hydra_pool_address: str = os.getenv(
        "HYDRA_POOL_ADDRESS",
        "0xa4785b0053f9967f78745d359f12df6915fffe33",
    )
    base_rpc_urls: tuple[str, ...] = tuple(
        value.strip()
        for value in os.getenv("HYDRA_BASE_RPC_URLS", "").split(",")
        if value.strip()
    )

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


settings = Settings()
