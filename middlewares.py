"""Har bir xabarda foydalanuvchini bazaga yozadi va ban holatini tekshiradi."""
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, User

import texts as t
from config import is_admin
from database import Database


class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        db: Database = data["db"]

        if user and not user.is_bot:
            data["is_new_user"] = await db.upsert_user(user.id, user.username, user.full_name)

            if not is_admin(user.id) and await db.is_banned(user.id):
                if isinstance(event, Message):
                    await event.answer(t.BANNED)
                elif isinstance(event, CallbackQuery):
                    await event.answer(t.BANNED, show_alert=True)
                return None

        return await handler(event, data)
