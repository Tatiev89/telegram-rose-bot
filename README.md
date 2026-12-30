# Telegram Rose Bot

Telegram bot that opens the Rose Mini App.

## Render environment variables

Required:

- `BOT_TOKEN` — token from @BotFather. Keep it secret; never put it in GitHub.
- `WEBAPP_URL` — `https://radiant-crisp-8fe10a.netlify.app`

Render automatically provides `RENDER_EXTERNAL_URL` and `PORT` for a Web Service.

Optional:

- `WEBHOOK_SECRET` — extra protection for the Telegram webhook. Use only letters, numbers, `_` or `-`, up to 256 characters.
- `LOG_LEVEL` — logging level; defaults to `INFO`.

## Render settings

- Service type: **Web Service**
- Build command: `pip install -r requirements.txt`
- Start command: `python bot.py`
- Health check path (optional): `/health`

The bot registers its Telegram webhook during startup and removes it during shutdown.
