import logging
from datetime import datetime
from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from .calendar_client import CalendarClient
from .config import Settings
from .drafts import DraftStore
from .models import EventDraft
from .parser import EventParser

log = logging.getLogger(__name__)
router = Router()

HELP = (
    "Hi! Send me an event in plain text, e.g.:\n"
    "<i>meeting with Olha about budget tomorrow 15:00, olha@example.com, 30 min, add Meet</i>\n\n"
    "I'll show a preview; nothing is created until you press ✅.\n\n"
    "/help - this message\n/whoami - your Telegram ID"
)


def preview(d: EventDraft) -> str:
    end = d.start.timestamp() + d.duration_min * 60
    end_s = datetime.fromtimestamp(end, d.start.tzinfo).strftime("%H:%M")
    lines = [
        f"📅 <b>{escape(d.title)}</b>",
        f"🕒 {d.start:%a %d %b %Y, %H:%M}–{end_s} ({d.duration_min} min)",
    ]
    if d.attendee_emails:
        lines.append("👥 " + ", ".join(escape(e) for e in d.attendee_emails) + " (invites will be sent)")
    if d.add_meet:
        lines.append("🎥 Google Meet link will be added")
    if d.location:
        lines.append(f"📍 {escape(d.location)}")
    if d.description:
        lines.append(f"📝 {escape(d.description)}")
    if d.start < datetime.now(d.start.tzinfo):
        lines.append("⚠️ This time is in the past.")
    return "\n".join(lines)


@router.message(Command("start", "help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP, parse_mode="HTML")


@router.message(Command("whoami"))
async def cmd_whoami(message: Message) -> None:
    await message.answer(f"Your Telegram ID: {message.from_user.id}")


@router.message(F.text & ~F.text.startswith("/"))
async def on_text(message: Message, parser: EventParser, drafts: DraftStore) -> None:
    try:
        result = await parser.parse(message.text)
    except Exception:
        log.exception("parse failed")  # no message text in logs
        await message.answer("Sorry, I couldn't process that right now. Please try again.")
        return
    if result.draft is None:
        await message.answer(result.clarification or "Please give me a date and time.")
        return
    key = drafts.add(message.from_user.id, result.draft)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="✅ Create", callback_data=f"ok:{key}"),
            InlineKeyboardButton(text="✏️ Edit", callback_data=f"edit:{key}"),
            InlineKeyboardButton(text="❌ Cancel", callback_data=f"no:{key}"),
        ]]
    )
    await message.answer(preview(result.draft), parse_mode="HTML", reply_markup=kb)


@router.callback_query(F.data.startswith(("ok:", "edit:", "no:")))
async def on_button(cb: CallbackQuery, drafts: DraftStore, calendar: CalendarClient) -> None:
    action, key = cb.data.split(":", 1)
    draft = drafts.pop(key, cb.from_user.id)
    if draft is None:
        await cb.answer("This draft has expired.", show_alert=True)
        return
    await cb.answer()
    if action == "no":
        await cb.message.edit_text("Cancelled.")
    elif action == "edit":
        await cb.message.edit_text("Okay - send the corrected event as a new message.")
    else:
        try:
            ev = await calendar.create(draft)
        except Exception:
            log.exception("calendar insert failed")
            await cb.message.edit_text("❌ Google Calendar returned an error. Nothing was created.")
            return
        text = f"✅ Created: {escape(draft.title)}\n{escape(ev.get('htmlLink', ''))}"
        if draft.add_meet:
            meet = ev.get("hangoutLink")
            text += f"\n🎥 {escape(meet)}" if meet else "\n⚠️ Meet link was not generated."
        await cb.message.edit_text(text, parse_mode="HTML", disable_web_page_preview=True)
