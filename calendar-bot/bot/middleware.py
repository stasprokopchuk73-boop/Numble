from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User


class WhitelistMiddleware(BaseMiddleware):
    """Lets only whitelisted users through. /whoami is open: it only reveals the caller's own ID."""

    def __init__(self, allowed_ids: frozenset[int]):
        self.allowed_ids = allowed_ids

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        if user is None:
            return None
        text = getattr(event, "text", None) or ""
        is_whoami = text.split("@")[0].strip() == "/whoami"
        if user.id in self.allowed_ids or is_whoami:
            return await handler(event, data)
        return None
