"""Bot, dispatcher, baza va AI ni bir joyda yaratadi (Vercel va lokal ishga tushirish uchun umumiy)."""
import asyncio
import logging
from dataclasses import dataclass

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeChat, BotCommandScopeDefault

from ai import AIService
from config import config
from database import Database
from handlers import get_routers
from middlewares import UserMiddleware
from storage import PostgresStorage

log = logging.getLogger(__name__)

# Dispatcher va routerlar faqat bir marta yaratiladi
storage = PostgresStorage()
dp = Dispatcher(storage=storage)
_mw = UserMiddleware()
dp.message.outer_middleware(_mw)
dp.callback_query.outer_middleware(_mw)
dp.include_routers(*get_routers())

USER_COMMANDS = [
    BotCommand(command="start", description="🔷 Botni ishga tushirish"),
    BotCommand(command="profile", description="👤 Profilim"),
    BotCommand(command="clear", description="🧹 Suhbatni tozalash"),
    BotCommand(command="help", description="❓ Yordam"),
]
ADMIN_COMMANDS = USER_COMMANDS + [BotCommand(command="admin", description="🛠 Admin panel")]


@dataclass
class Runtime:
    bot: Bot
    db: Database
    ai: AIService
    loop: asyncio.AbstractEventLoop

    @property
    def kwargs(self) -> dict:
        """Handlerlarga uzatiladigan qo'shimcha obyektlar."""
        return {"db": self.db, "ai": self.ai}


_runtime: Runtime | None = None


async def get_runtime() -> Runtime:
    """Serverless muhitda ulanishlarni qayta ishlatadi; event loop o'zgarsa qaytadan yaratadi."""
    global _runtime
    loop = asyncio.get_running_loop()
    if _runtime and _runtime.loop is loop:
        return _runtime

    db = Database(config.database_url, config.timezone)
    await db.connect()
    storage.db = db
    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    _runtime = Runtime(bot=bot, db=db, ai=AIService(config), loop=loop)
    return _runtime


async def setup_bot_profile(bot: Bot) -> None:
    await bot.set_my_commands(USER_COMMANDS, scope=BotCommandScopeDefault())
    for admin_id in config.admin_ids:
        try:
            await bot.set_my_commands(ADMIN_COMMANDS, scope=BotCommandScopeChat(chat_id=admin_id))
        except Exception:
            log.warning("Admin %s uchun buyruqlar o'rnatilmadi (u /start bosmagan bo'lishi mumkin)", admin_id)
    try:
        await bot.set_my_short_description("🔷 ABDULLOH AI — o'zbek tilidagi aqlli AI yordamchingiz")
        await bot.set_my_description(
            "🔷 ABDULLOH AI\n\nSun'iy intellektga asoslangan shaxsiy yordamchi: savollarga javob, "
            "matn yozish, tarjima va g'oyalar.\n\nBoshlash uchun «Start» tugmasini bosing 👇"
        )
    except Exception:
        log.warning("Bot tavsifini o'rnatib bo'lmadi")
