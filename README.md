# JISAN AI Telegram Bot

Python + Aiogram 3 + FastAPI + Arena API. This project uses Telegram webhooks and can run on a Python-compatible host with a public HTTPS URL.

## 1) Security first

The Telegram bot token and Arena API key previously pasted into chat should be treated as exposed:
- Revoke the Telegram token with `@BotFather` and create a replacement.
- Revoke the exposed Arena key in your Arena dashboard and create a replacement.
- Do not paste the replacements into chat or commit them to GitHub.
- Put secrets only in your hosting provider's Environment Variables.

## 2) Configure environment

Copy `.env.example` to `.env` for local testing, then fill in the new values. On a hosting platform, add the same values in its Environment Variables panel.

Required:
- `TELEGRAM_BOT_TOKEN`
- `ARENA_API_KEY`
- `WEBHOOK_URL`: public HTTPS root URL of this service
- `WEBHOOK_SECRET_PATH`: long random path segment
- `WEBHOOK_SECRET_TOKEN`: long random value sent in Telegram's webhook header
- `ADMIN_IDS`: your numeric Telegram user ID

Arena defaults:
- Base URL: `https://api.arena.ai/v1`
- Model: `arena-auto`

Arena documents OpenAI-compatible `POST /v1/chat/completions` and `GET /v1/models`. Check your account's model list if you want to use a specific model.

## 3) Deploy

1. Upload the extracted project folder to a private GitHub repository.
2. Create a Python Web Service on your chosen host.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add the environment variables listed above.
6. Set `WEBHOOK_URL` to the HTTPS service URL and redeploy.
7. Open `https://YOUR-SERVICE/health`; expected response: `{"ok":true,"service":"jisan-ai-bot"}`.
8. Open your Telegram bot and send `/start`.

The app registers its webhook on startup. The host must provide a stable public HTTPS URL and keep the process running.

## 4) Database persistence

SQLite stores user profiles and recent conversation messages in `DATABASE_PATH`. On hosts with ephemeral filesystems, data can disappear after redeploy/restart. Attach a persistent disk/volume and set `DATABASE_PATH` to a path on that volume, or replace SQLite with a managed database before production use.

## 5) Admin commands

- `/stats` — total users and stored messages
- `/broadcast Your announcement` — send a text announcement to registered users
- `ADMIN_IDS` accepts comma-separated numeric Telegram user IDs.

## 6) Local run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill .env with your own secrets and a public HTTPS tunnel/domain for webhook testing.
uvicorn main:app --host 0.0.0.0 --port 8000
```

## 7) Notes

- `arena-auto` is the default model ID documented by Arena. You can change `ARENA_MODEL` to a model ID available to your key.
- Requests can incur API charges according to your Arena account balance and model pricing. Set sensible usage limits in your provider account.
- This starter does not include a public web chat UI; it is the backend service for the Telegram bot.
- Keep dependencies updated and review access to admin commands before inviting users.
