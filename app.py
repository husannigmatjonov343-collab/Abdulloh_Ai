"""ABDULLOH AI — Vercel uchun webhook server (FastAPI).

Manzillar:
  GET  /                      — bot ishlayotganini tekshirish
  GET  /setup?key=SECRET      — webhookni Telegram'ga ulash (bir marta ochiladi)
  POST /webhook               — Telegram yangilanishlari shu yerga keladi
"""
import logging
import os

from aiogram.types import Update
from fastapi import FastAPI, Header, HTTPException, Request

from config import config
from runtime import dp, get_runtime, setup_bot_profile

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s: %(message)s")
log = logging.getLogger("abdulloh_ai")

app = FastAPI(title="ABDULLOH AI", docs_url=None, redoc_url=None)


@app.get("/")
async def health() -> dict:
    return {"status": "ok", "bot": "ABDULLOH AI", "mode": "webhook"}


@app.post("/webhook")
async def webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict:
    if config.webhook_secret and x_telegram_bot_api_secret_token != config.webhook_secret:
        raise HTTPException(status_code=403, detail="forbidden")

    rt = await get_runtime()
    update = Update.model_validate(await request.json(), context={"bot": rt.bot})
    try:
        await dp.feed_update(rt.bot, update, **rt.kwargs)
    except Exception:
        # Telegram bir xil xabarni qayta-qayta yubormasligi uchun baribir 200 qaytaramiz
        log.exception("Yangilanishni qayta ishlashda xato")
    return {"ok": True}


@app.get("/setup")
async def setup(request: Request, key: str = "") -> dict:
    if not config.webhook_secret or key != config.webhook_secret:
        raise HTTPException(status_code=403, detail="WEBHOOK_SECRET noto'g'ri yoki ko'rsatilmagan")

    rt = await get_runtime()
    base = os.getenv("PUBLIC_URL", "").rstrip("/") or f"https://{request.headers['host']}"
    url = f"{base}/webhook"
    await rt.bot.set_webhook(
        url,
        secret_token=config.webhook_secret,
        drop_pending_updates=True,
        allowed_updates=dp.resolve_used_update_types(),
    )
    await setup_bot_profile(rt.bot)
    me = await rt.bot.get_me()
    info = await rt.bot.get_webhook_info()
    return {
        "ok": True,
        "bot": f"@{me.username}",
        "webhook": info.url,
        "pending_updates": info.pending_update_count,
        "message": "✅ Webhook ulandi! Endi Telegram'da botga /start yuboring.",
    }
