import asyncio
import logging

from aiogram import Bot, Dispatcher
from anthropic import AsyncAnthropic

from .calendar_client import CalendarClient
from .config import Settings, get_settings
from .drafts import DraftStore
from .google_auth import load_credentials
from .middleware import WhitelistMiddleware
from .handlers import router
from .parser import EventParser


def build_dispatcher(allowed_ids: frozenset[int], **deps) -> Dispatcher:
    dp = Dispatcher(**deps)
    wl = WhitelistMiddleware(allowed_ids)
    dp.message.outer_middleware(wl)
    dp.callback_query.outer_middleware(wl)
    dp.include_router(router)
    return dp


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)  # httpx logs URLs incl. the bot token
    s: Settings = get_settings()
    ready = bool(s.allowed_ids and s.anthropic_api_key and s.token_encryption_key)
    if not ready:
        logging.warning("SETUP MODE: only /whoami works. Fill ALLOWED_USER_IDS, ANTHROPIC_API_KEY and run scripts.authorize.")
        dp = build_dispatcher(frozenset(), drafts=DraftStore(), parser=None, calendar=None)
    else:
        creds = load_credentials(s.google_token_file, s.token_encryption_key)
        parser = EventParser(AsyncAnthropic(api_key=s.anthropic_api_key), s.anthropic_model, s.tz, s.default_duration_min)
        dp = build_dispatcher(
            s.allowed_ids, parser=parser, drafts=DraftStore(), calendar=CalendarClient(creds, s.timezone)
        )
    await dp.start_polling(Bot(s.telegram_bot_token))


if __name__ == "__main__":
    asyncio.run(main())
