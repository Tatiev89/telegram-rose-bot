import logging
import os
from urllib.parse import urlparse

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application


# Required environment variables are configured in Render -> Environment.
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
WEBAPP_URL = os.getenv(
    "WEBAPP_URL", "https://radiant-crisp-8fe10a.netlify.app"
).strip()
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
WEBHOOK_PATH = "/webhook"
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip() or None

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is not set")

if not RENDER_EXTERNAL_URL:
    raise RuntimeError(
        "RENDER_EXTERNAL_URL is not set. Deploy this app as a Render Web Service."
    )

webapp_parts = urlparse(WEBAPP_URL)
if webapp_parts.scheme != "https" or not webapp_parts.netloc:
    raise RuntimeError("WEBAPP_URL must be a valid HTTPS URL")

render_parts = urlparse(RENDER_EXTERNAL_URL)
if render_parts.scheme != "https" or not render_parts.netloc:
    raise RuntimeError("RENDER_EXTERNAL_URL must be a valid HTTPS URL")

if WEBHOOK_SECRET and (
    len(WEBHOOK_SECRET) > 256
    or not all(ch.isascii() and (ch.isalnum() or ch in "_-") for ch in WEBHOOK_SECRET)
):
    raise RuntimeError(
        "WEBHOOK_SECRET may contain only letters, numbers, '_' or '-', up to 256 characters"
    )

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("rose_bot")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message) -> None:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🌹 Открыть розу",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ]
    )
    await message.answer(
        "Привет! Нажми кнопку ниже, чтобы открыть нашу 3D-розу 🌹",
        reply_markup=keyboard,
    )


async def health(_: web.Request) -> web.Response:
    return web.Response(text="OK")


async def on_startup(bot: Bot) -> None:
    webhook_url = f"{RENDER_EXTERNAL_URL}{WEBHOOK_PATH}"
    webhook_options = {
        "allowed_updates": dp.resolve_used_update_types(),
    }
    if WEBHOOK_SECRET:
        webhook_options["secret_token"] = WEBHOOK_SECRET

    await bot.set_webhook(webhook_url, **webhook_options)
    logger.info("Webhook configured: %s", webhook_url)


# Register webhook setup as an aiogram startup callback. SimpleRequestHandler
# closes the Bot session during aiohttp shutdown.
dp.startup.register(on_startup)

app = web.Application()
app.router.add_get("/health", health)
SimpleRequestHandler(
    dispatcher=dp,
    bot=bot,
    secret_token=WEBHOOK_SECRET,
).register(app, path=WEBHOOK_PATH)
setup_application(app, dp, bot=bot)


if __name__ == "__main__":
    try:
        port = int(os.getenv("PORT", "10000"))
    except ValueError as exc:
        raise RuntimeError("PORT must be a valid integer") from exc

    web.run_app(app, host="0.0.0.0", port=port)
