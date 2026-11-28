import asyncio
import uuid
from datetime import timedelta
from typing import Any

from googleapiclient.discovery import build

from .models import EventDraft


def build_event_body(d: EventDraft, tz_name: str) -> dict[str, Any]:
    end = d.start + timedelta(minutes=d.duration_min)
    body: dict[str, Any] = {
        "summary": d.title,
        "start": {"dateTime": d.start.isoformat(), "timeZone": tz_name},
        "end": {"dateTime": end.isoformat(), "timeZone": tz_name},
    }
    if d.description:
        body["description"] = d.description
    if d.location:
        body["location"] = d.location
    if d.attendee_emails:
        body["attendees"] = [{"email": e} for e in d.attendee_emails]
    if d.add_meet:
        body["conferenceData"] = {
            "createRequest": {
                "requestId": uuid.uuid4().hex,
                "conferenceSolutionKey": {"type": "hangoutsMeet"},
            }
        }
    return body


class CalendarClient:
    def __init__(self, creds, tz_name: str):
        self._service = build("calendar", "v3", credentials=creds, cache_discovery=False)
        self._tz = tz_name

    def _insert(self, d: EventDraft) -> dict[str, Any]:
        return (
            self._service.events()
            .insert(
                calendarId="primary",
                body=build_event_body(d, self._tz),
                conferenceDataVersion=1 if d.add_meet else 0,
                sendUpdates="all" if d.attendee_emails else "none",
            )
            .execute()
        )

    async def create(self, d: EventDraft) -> dict[str, Any]:
        return await asyncio.to_thread(self._insert, d)
