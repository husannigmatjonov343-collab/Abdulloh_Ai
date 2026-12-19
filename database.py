"""PostgreSQL ma'lumotlar bazasi (asyncpg). Neon, Supabase va boshqa Postgres bilan ishlaydi."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import asyncpg

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id           BIGINT PRIMARY KEY,
    username     TEXT,
    full_name    TEXT,
    joined_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_active  TIMESTAMPTZ NOT NULL DEFAULT now(),
    ai_requests  INTEGER NOT NULL DEFAULT 0,
    is_banned    BOOLEAN NOT NULL DEFAULT FALSE,
    is_blocked   BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE IF NOT EXISTS messages (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT NOT NULL,
    role        TEXT NOT NULL,
    content     TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    archived    BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX IF NOT EXISTS idx_messages_user ON messages(user_id, id);
CREATE TABLE IF NOT EXISTS kv (
    key    TEXT PRIMARY KEY,
    value  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fsm (
    key    TEXT PRIMARY KEY,
    state  TEXT,
    data   TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS broadcasts (
    id            SERIAL PRIMARY KEY,
    admin_id      BIGINT NOT NULL,
    from_chat     BIGINT NOT NULL,
    message_id    BIGINT NOT NULL,
    last_user_id  BIGINT NOT NULL DEFAULT 0,
    total         INTEGER NOT NULL DEFAULT 0,
    ok            INTEGER NOT NULL DEFAULT 0,
    blocked       INTEGER NOT NULL DEFAULT 0,
    failed        INTEGER NOT NULL DEFAULT 0,
    status        TEXT NOT NULL DEFAULT 'running',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""


class Database:
    def __init__(self, url: str, tz: str = "Asia/Tashkent"):
        self.url = url
        self.tz = ZoneInfo(tz)
        self.pool: asyncpg.Pool | None = None

    # --- ulanish ---------------------------------------------------------
    async def connect(self) -> None:
        # statement_cache_size=0 — Neon "pooler" (pgbouncer) bilan ishlash uchun shart
        self.pool = await asyncpg.create_pool(
            self.url, min_size=1, max_size=5, statement_cache_size=0, command_timeout=15
        )
        async with self.pool.acquire() as conn:
            await conn.execute(SCHEMA)

    async def close(self) -> None:
        if self.pool:
            await self.pool.close()

    # --- vaqt ------------------------------------------------------------
    def to_local(self, dt: datetime) -> str:
        return dt.astimezone(self.tz).strftime("%d.%m.%Y %H:%M")

    def _day_start(self, days_ago: int = 0) -> datetime:
        now = datetime.now(self.tz)
        return now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days_ago)

    # --- foydalanuvchilar ------------------------------------------------
    async def upsert_user(self, user_id: int, username: str | None, full_name: str) -> bool:
        """Foydalanuvchini qo'shadi yoki yangilaydi. Yangi bo'lsa True qaytaradi."""
        return await self.pool.fetchval(
            """
            INSERT INTO users (id, username, full_name) VALUES ($1, $2, $3)
            ON CONFLICT (id) DO UPDATE
               SET username = EXCLUDED.username, full_name = EXCLUDED.full_name,
                   last_active = now(), is_blocked = FALSE
            RETURNING (xmax = 0)
            """,
            user_id, username, full_name,
        )

    async def get_user(self, user_id: int) -> asyncpg.Record | None:
        return await self.pool.fetchrow("SELECT * FROM users WHERE id = $1", user_id)

    async def is_banned(self, user_id: int) -> bool:
        return bool(await self.pool.fetchval("SELECT is_banned FROM users WHERE id = $1", user_id))

    async def set_banned(self, user_id: int, banned: bool) -> bool:
        res = await self.pool.execute("UPDATE users SET is_banned = $1 WHERE id = $2", banned, user_id)
        return res.endswith(" 1")

    async def set_blocked(self, user_id: int, blocked: bool) -> None:
        await self.pool.execute("UPDATE users SET is_blocked = $1 WHERE id = $2", blocked, user_id)

    async def recent_users(self, limit: int = 10) -> list[asyncpg.Record]:
        return await self.pool.fetch("SELECT * FROM users ORDER BY joined_at DESC LIMIT $1", limit)

    async def all_users(self) -> list[asyncpg.Record]:
        return await self.pool.fetch("SELECT * FROM users ORDER BY joined_at")

    async def count_broadcast_targets(self) -> int:
        return await self.pool.fetchval(
            "SELECT COUNT(*) FROM users WHERE NOT is_blocked AND NOT is_banned"
        )

    async def broadcast_targets_after(self, last_id: int, limit: int) -> list[int]:
        rows = await self.pool.fetch(
            "SELECT id FROM users WHERE NOT is_blocked AND NOT is_banned AND id > $1 "
            "ORDER BY id LIMIT $2",
            last_id, limit,
        )
        return [r["id"] for r in rows]

    # --- AI suhbat tarixi -----------------------------------------------
    async def add_message(self, user_id: int, role: str, content: str) -> None:
        async with self.pool.acquire() as conn, conn.transaction():
            await conn.execute(
                "INSERT INTO messages (user_id, role, content) VALUES ($1, $2, $3)",
                user_id, role, content,
            )
            if role == "user":
                await conn.execute(
                    "UPDATE users SET ai_requests = ai_requests + 1 WHERE id = $1", user_id
                )

    async def get_history(self, user_id: int, limit: int) -> list[dict]:
        rows = await self.pool.fetch(
            "SELECT role, content FROM ("
            "  SELECT id, role, content FROM messages WHERE user_id = $1 AND NOT archived "
            "  ORDER BY id DESC LIMIT $2"
            ") t ORDER BY id",
            user_id, limit,
        )
        return [{"role": r["role"], "content": r["content"]} for r in rows]

    async def clear_history(self, user_id: int) -> None:
        # O'chirmaymiz — faqat AI kontekstidan chiqaramiz (statistika saqlanib qoladi)
        await self.pool.execute("UPDATE messages SET archived = TRUE WHERE user_id = $1", user_id)

    # --- kalit-qiymat (masalan, banner file_id) ---------------------------
    async def kv_get(self, key: str) -> str | None:
        return await self.pool.fetchval("SELECT value FROM kv WHERE key = $1", key)

    async def kv_set(self, key: str, value: str | None) -> None:
        if value is None:
            await self.pool.execute("DELETE FROM kv WHERE key = $1", key)
        else:
            await self.pool.execute(
                "INSERT INTO kv (key, value) VALUES ($1, $2) "
                "ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value",
                key, value,
            )

    # --- rassilka ----------------------------------------------------------
    async def create_broadcast(self, admin_id: int, from_chat: int, message_id: int, total: int) -> int:
        return await self.pool.fetchval(
            "INSERT INTO broadcasts (admin_id, from_chat, message_id, total) "
            "VALUES ($1, $2, $3, $4) RETURNING id",
            admin_id, from_chat, message_id, total,
        )

    async def get_broadcast(self, bc_id: int) -> asyncpg.Record | None:
        return await self.pool.fetchrow("SELECT * FROM broadcasts WHERE id = $1", bc_id)

    async def save_broadcast(self, bc_id: int, last_user_id: int, ok: int, blocked: int,
                             failed: int, status: str) -> None:
        await self.pool.execute(
            "UPDATE broadcasts SET last_user_id = $2, ok = $3, blocked = $4, failed = $5, "
            "status = $6 WHERE id = $1",
            bc_id, last_user_id, ok, blocked, failed, status,
        )

    # --- statistika ------------------------------------------------------
    async def stats(self) -> dict:
        row = await self.pool.fetchrow(
            """
            SELECT
              (SELECT COUNT(*) FROM users)                                          AS total,
              (SELECT COUNT(*) FROM users WHERE NOT is_blocked AND NOT is_banned)   AS active,
              (SELECT COUNT(*) FROM users WHERE joined_at >= $1)                    AS today_new,
              (SELECT COUNT(*) FROM users WHERE joined_at >= $2)                    AS week_new,
              (SELECT COUNT(*) FROM users WHERE joined_at >= $3)                    AS month_new,
              (SELECT COUNT(*) FROM users WHERE last_active >= $1)                  AS today_active,
              (SELECT COALESCE(SUM(ai_requests), 0) FROM users)                     AS ai_total,
              (SELECT COUNT(*) FROM messages WHERE role = 'user' AND created_at >= $1) AS ai_today,
              (SELECT COUNT(*) FROM users WHERE is_banned)                          AS banned,
              (SELECT COUNT(*) FROM users WHERE is_blocked)                         AS blocked
            """,
            self._day_start(0), self._day_start(6), self._day_start(29),
        )
        return {k: int(v) for k, v in dict(row).items()}
