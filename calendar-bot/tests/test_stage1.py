from types import SimpleNamespace

from bot.config import Settings
from bot.middleware import WhitelistMiddleware


def test_settings_parse_ids_and_tz():
    s = Settings(telegram_bot_token="x", allowed_user_ids="1, 22,", timezone="Europe/Kyiv")
    assert s.allowed_ids == frozenset({1, 22})
    assert str(s.tz) == "Europe/Kyiv"


async def test_whitelist_blocks_and_allows():
    mw = WhitelistMiddleware(frozenset({1}))
    calls = []

    async def handler(event, data):
        calls.append(1)
        return "ok"

    assert await mw(handler, object(), {"event_from_user": SimpleNamespace(id=1)}) == "ok"
    assert await mw(handler, object(), {"event_from_user": SimpleNamespace(id=2)}) is None
    assert await mw(handler, object(), {}) is None
    assert len(calls) == 1
