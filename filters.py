from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message

from config import is_admin


class IsAdmin(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        return bool(event.from_user) and is_admin(event.from_user.id)
