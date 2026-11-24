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
