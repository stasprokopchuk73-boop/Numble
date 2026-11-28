from datetime import datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from bot.calendar_client import build_event_body
from bot.drafts import DraftStore
from bot.middleware import WhitelistMiddleware
from bot.models import EventDraft
from bot.parser import EventParser

TZ = ZoneInfo("Europe/Warsaw")


def parser():
    return EventParser(None, "m", TZ, 60)


def test_whoami_open_to_strangers():
    import asyncio

    mw = WhitelistMiddleware(frozenset({1}))

    async def h(e, d):
        return "ok"

    async def run():
        who = SimpleNamespace(text="/whoami")
        other = SimpleNamespace(text="hello")
        u = {"event_from_user": SimpleNamespace(id=9)}
        return await mw(h, who, u), await mw(h, other, u)

    assert asyncio.run(run()) == ("ok", None)


def test_defaults_and_duration():
    r = parser().build({"title": "Sync", "start": "2026-12-01T15:00", "add_meet": False, "attendee_emails": []}, "x")
    assert r.draft.duration_min == 60 and r.draft.start.tzinfo == TZ
    r = parser().build({"title": "Sync", "start": "2026-12-01T15:00", "duration_min": 25, "add_meet": False, "attendee_emails": []}, "x")
    assert r.draft.duration_min == 25


def test_only_emails_from_user_text_survive():
    data = {"title": "t", "start": "2026-12-01T15:00", "add_meet": True,
            "attendee_emails": ["olha@ex.com", "evil@attacker.com", "OLHA@ex.com"]}
    r = parser().build(data, "meet with olha@ex.com tomorrow")
    assert r.draft.attendee_emails == ["olha@ex.com"]


def test_clarification_and_bad_start():
    assert parser().build({"clarification": "What time?"}, "x").clarification == "What time?"
    assert parser().build({"title": "t", "start": "garbage"}, "x").clarification


def test_event_body_meet_and_invites():
    d = EventDraft(title="A", start=datetime(2026, 12, 1, 15, 0, tzinfo=TZ), duration_min=30,
                   attendee_emails=["a@b.co"], add_meet=True)
    b = build_event_body(d, "Europe/Warsaw")
    assert b["end"]["dateTime"].startswith("2026-12-01T15:30")
    assert b["attendees"] == [{"email": "a@b.co"}]
    assert b["conferenceData"]["createRequest"]["conferenceSolutionKey"]["type"] == "hangoutsMeet"
    d.add_meet = False
    d.attendee_emails = []
    b = build_event_body(d, "Europe/Warsaw")
    assert "conferenceData" not in b and "attendees" not in b


def test_drafts_owner_and_single_use():
    s = DraftStore()
    d = EventDraft(title="A", start=datetime(2026, 12, 1, tzinfo=TZ), duration_min=30)
    k = s.add(1, d)
    assert s.pop(k, 2) is None
    assert s.pop(k, 1) is d
    assert s.pop(k, 1) is None
