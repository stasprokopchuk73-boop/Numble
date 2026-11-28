# Calendar Bot

Telegram-бот, що створює події в Google Calendar з вільного тексту (інвайти, Google Meet).

## Запуск локально
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env   # заповни TELEGRAM_BOT_TOKEN і ALLOWED_USER_IDS
python -m bot.main
pytest
```

## Setup (full)
1. @BotFather -> create bot, put token in `.env`.
2. Send `/whoami` to the bot, put the ID in `ALLOWED_USER_IDS`, restart.
3. Google Cloud: enable Calendar API, create OAuth client (Desktop app), save as `data/client_secret.json`, add yourself as Test user.
4. `python -m scripts.authorize` (opens a browser, saves an encrypted token).
5. Set `ANTHROPIC_API_KEY`, then `python -m bot.main`.
