"""Kompyuterda sinash uchun (polling rejimi):  python bot.py

⚠️ Bu buyruq Vercel'dagi webhookni o'chiradi. Sinab bo'lgach, webhookni qayta ulash uchun
brauzerda  https://SIZNING-LOYIHA.vercel.app/setup?key=WEBHOOK_SECRET  manzilini oching.
"""
import asyncio
import logging
import sys

from config import config
from runtime import dp, get_runtime, setup_bot_profile


async def main() -> None:
    logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                        format="%(asctime)s | %(levelname)-7s | %(name)s: %(message)s")
    rt = await get_runtime()
    me = await rt.bot.get_me()
    logging.info("✅ @%s ishga tushdi (polling) | adminlar: %s | AI: %s",
                 me.username, list(config.admin_ids) or "yo'q",
                 f"yoqilgan ({config.ai_model})" if rt.ai.enabled else "o'chiq")
    await setup_bot_profile(rt.bot)
    await rt.bot.delete_webhook(drop_pending_updates=True)
    try:
        await dp.start_polling(rt.bot, allowed_updates=dp.resolve_used_update_types(), **rt.kwargs)
    finally:
        await rt.db.close()
        await rt.bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi")
