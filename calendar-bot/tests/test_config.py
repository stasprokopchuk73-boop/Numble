from bot.config import Settings


def test_settings():
    s = Settings(telegram_bot_token="x", allowed_user_ids="1, 22,", _env_file=None)
    assert s.allowed_ids == frozenset({1, 22})
    assert str(s.tz) == "Europe/Warsaw"
