import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from aiogram import Bot, Dispatcher
from aiogram.types import Update
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import settings
from database.db import init_db, close_db
from handlers.user import router as user_router
from handlers.admin import router as admin_router
from services.telegram import split_message

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("jisan-ai")

bot = Bot(
    token=settings.TELEGRAM_BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher()
dp.include_router(admin_router)
dp.include_router(user_router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    if settings.WEBHOOK_URL:
        await bot.set_webhook(
            url=f"{settings.WEBHOOK_URL.rstrip('/')}/telegram/webhook/{settings.WEBHOOK_SECRET_PATH}",
            secret_token=settings.WEBHOOK_SECRET_TOKEN or None,
            drop_pending_updates=False,
        )
        log.info("Telegram webhook configured")
    else:
        log.warning("WEBHOOK_URL is empty; set it to your public HTTPS service URL")
    yield
    if settings.WEBHOOK_URL:
        await bot.delete_webhook(drop_pending_updates=False)
    await close_db()
    await bot.session.close()


app = FastAPI(title="JISAN AI Bot", version="1.0.0", lifespan=lifespan)


@app.get("/")
async def home():
    return {
        "name": "JISAN AI Bot",
        "status": "online",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health():
    return {"ok": True, "service": "jisan-ai-bot"}


@app.post("/telegram/webhook/{path_secret}")
async def telegram_webhook(path_secret: str, request: Request):
    if path_secret != settings.WEBHOOK_SECRET_PATH:
        raise HTTPException(status_code=404, detail="Not found")

    if settings.WEBHOOK_SECRET_TOKEN:
        supplied = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if supplied != settings.WEBHOOK_SECRET_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid webhook secret")

    try:
        payload = await request.json()
        update = Update.model_validate(payload, context={"bot": bot})
        await dp.feed_update(bot, update)
    except Exception:
        log.exception("Failed to process Telegram update")
        # Return 200 to avoid an endless Telegram retry loop for malformed updates.
    return {"ok": True}
