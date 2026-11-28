import time
import uuid

from .models import EventDraft


class DraftStore:
    """In-memory drafts waiting for the user's confirmation; expire after ttl seconds."""

    def __init__(self, ttl: int = 1800):
        self.ttl = ttl
        self._items: dict[str, tuple[float, int, EventDraft]] = {}

    def add(self, user_id: int, draft: EventDraft) -> str:
        self._gc()
        key = uuid.uuid4().hex[:12]
        self._items[key] = (time.monotonic(), user_id, draft)
        return key

    def pop(self, key: str, user_id: int) -> EventDraft | None:
        self._gc()
        item = self._items.get(key)
        if item is None or item[1] != user_id:
            return None
        del self._items[key]
        return item[2]

    def _gc(self) -> None:
        now = time.monotonic()
        for k in [k for k, v in self._items.items() if now - v[0] > self.ttl]:
            del self._items[k]
