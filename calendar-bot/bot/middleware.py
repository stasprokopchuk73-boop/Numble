from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User


class WhitelistMiddleware(BaseMiddleware):
    """Пропускає тільки користувачів зі списку. Решті мовчки ігнорує."""

    def __init__(self, allowed_ids: frozenset[int]):
        self.allowed_ids = allowed_ids

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        if user is None or user.id not in self.allowed_ids:
            return None
        return await handler(event, data)
