from datetime import datetime

from pydantic import BaseModel, Field


class EventDraft(BaseModel):
    title: str
    start: datetime  # timezone-aware
    duration_min: int = Field(gt=0, le=24 * 60)
    attendee_emails: list[str] = []
    add_meet: bool = False
    description: str = ""
    location: str = ""
