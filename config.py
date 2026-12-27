import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    ARENA_API_KEY: str = os.getenv("ARENA_API_KEY", "")
    ARENA_BASE_URL: str = os.getenv("ARENA_BASE_URL", "https://api.arena.ai/v1")
    ARENA_MODEL: str = os.getenv("ARENA_MODEL", "arena-auto")
    WEBHOOK_URL: str = os.getenv("WEBHOOK_URL", "")
    WEBHOOK_SECRET_PATH: str = os.getenv("WEBHOOK_SECRET_PATH", "change-this-long-random-path")
    WEBHOOK_SECRET_TOKEN: str = os.getenv("WEBHOOK_SECRET_TOKEN", "")
    ADMIN_IDS: str = os.getenv("ADMIN_IDS", "")
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "data/jisan_ai.sqlite3")
    MAX_HISTORY_MESSAGES: int = env_int("MAX_HISTORY_MESSAGES", 16)
    MAX_REPLY_TOKENS: int = env_int("MAX_REPLY_TOKENS", 1200)
    USER_COOLDOWN_SECONDS: int = env_int("USER_COOLDOWN_SECONDS", 2)
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @property
    def admin_ids(self) -> set[int]:
        result = set()
        for item in self.ADMIN_IDS.split(","):
            item = item.strip()
            if item.isdigit():
                result.add(int(item))
        return result


settings = Settings()

if not settings.TELEGRAM_BOT_TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN environment variable")
if not settings.ARENA_API_KEY:
    raise RuntimeError("Missing ARENA_API_KEY environment variable")
