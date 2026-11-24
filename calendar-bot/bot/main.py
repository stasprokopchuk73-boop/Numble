import asyncio
import logging

from aiogram import Bot, Dispatcher

from .config import get_settings
from .handlers import router
from .middleware import WhitelistMiddleware


def build_dispatcher(allowed_ids: frozenset[int]) -> Dispatcher:
    dp = Dispatcher()
    wl = WhitelistMiddleware(allowed_ids)
    dp.message.outer_middleware(wl)
    dp.callback_query.outer_middleware(wl)
    dp.include_router(router)
    return dp


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    s = get_settings()
    if not s.allowed_ids:
        raise SystemExit("ALLOWED_USER_IDS порожній — бот нікого не пустить. Заповни .env")
    bot = Bot(s.telegram_bot_token)
    dp = build_dispatcher(s.allowed_ids)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
