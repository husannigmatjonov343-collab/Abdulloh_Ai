"""Bot holatlarini (FSM) PostgreSQL'da saqlash — Vercel har so'rovdan keyin xotirani o'chiradi."""
import json
from typing import Any, Mapping

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StateType, StorageKey

from database import Database


def _key(k: StorageKey) -> str:
    return ":".join(str(p) for p in (
        k.bot_id, k.chat_id, k.user_id, k.thread_id, k.business_connection_id, k.destiny
    ))


class PostgresStorage(BaseStorage):
    def __init__(self) -> None:
        self.db: Database | None = None  # runtime.py ulaydi

    async def set_state(self, key: StorageKey, state: StateType = None) -> None:
        value = state.state if isinstance(state, State) else state
        await self.db.pool.execute(
            "INSERT INTO fsm (key, state) VALUES ($1, $2) "
            "ON CONFLICT (key) DO UPDATE SET state = EXCLUDED.state",
            _key(key), value,
        )

    async def get_state(self, key: StorageKey) -> str | None:
        return await self.db.pool.fetchval("SELECT state FROM fsm WHERE key = $1", _key(key))

    async def set_data(self, key: StorageKey, data: Mapping[str, Any]) -> None:
        await self.db.pool.execute(
            "INSERT INTO fsm (key, data) VALUES ($1, $2) "
            "ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data",
            _key(key), json.dumps(dict(data), ensure_ascii=False),
        )

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        raw = await self.db.pool.fetchval("SELECT data FROM fsm WHERE key = $1", _key(key))
        return json.loads(raw) if raw else {}

    async def close(self) -> None:
        pass
