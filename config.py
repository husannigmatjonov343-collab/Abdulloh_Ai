"""Sozlamalar: barcha maxfiy ma'lumotlar .env (yoki Vercel Environment Variables) dan o'qiladi."""
import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _parse_ids(raw: str) -> tuple[int, ...]:
    return tuple(int(p) for p in raw.replace(" ", "").split(",") if p.lstrip("-").isdigit())


def _clean_db_url(url: str) -> str:
    """Neon havolasidagi asyncpg tushunmaydigan parametrlarni olib tashlaydi."""
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query) if k not in {"channel_binding"}]
    return urlunsplit(parts._replace(query=urlencode(query)))


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: tuple[int, ...]
    database_url: str
    webhook_secret: str
    ai_api_key: str
    ai_base_url: str | None
    ai_model: str
    timezone: str
    history_limit: int


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN topilmadi. .env faylida yoki Vercel sozlamalarida ko'rsating.")

    db_url = os.getenv("DATABASE_URL", "").strip()
    if not db_url:
        raise RuntimeError("DATABASE_URL topilmadi. Neon bazasining havolasini ko'rsating.")

    secret = os.getenv("WEBHOOK_SECRET", "").strip()
    if secret and not re.fullmatch(r"[A-Za-z0-9_-]{8,256}", secret):
        raise RuntimeError(
            "WEBHOOK_SECRET faqat lotin harflari, raqamlar, _ va - dan iborat bo'lishi "
            "va kamida 8 belgi bo'lishi kerak."
        )

    return Config(
        bot_token=token,
        admin_ids=_parse_ids(os.getenv("ADMIN_IDS", "")),
        database_url=_clean_db_url(db_url),
        webhook_secret=secret,
        ai_api_key=os.getenv("AI_API_KEY", "").strip(),
        ai_base_url=os.getenv("AI_BASE_URL", "").strip() or None,
        ai_model=os.getenv("AI_MODEL", "openai/gpt-oss-120b").strip(),
        timezone=os.getenv("TIMEZONE", "Asia/Tashkent").strip(),
        history_limit=int(os.getenv("HISTORY_LIMIT", "10")),
    )


config = load_config()


def is_admin(user_id: int) -> bool:
    return user_id in config.admin_ids
