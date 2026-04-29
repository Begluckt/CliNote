from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum


class NoteType(str, Enum):
    soap_notes = "soap_notes"
    patient_summary_letter = "patient_summary_letter"
    referral_letter = "referral_letter"
    thankyou_letter = "thankyou_letter"
    appointment_note_2 = "appointment_note_2"


class NoteState(str, Enum):
    generating = "generating"
    ready = "ready"
    approved = "approved"
    failed = "failed"
    sent = "sent"


class NoteUpdate(BaseModel):
    content: str


class NoteApprove(BaseModel):
    comment: Optional[str] = None


class NoteHistoryEntry(BaseModel):
    version: int
    content: str
    edited_by: str
    edited_at: datetime


class NoteResponse(BaseModel):
    note_id: str
    session_id: str
    type: NoteType
    state: NoteState
    content: str
    version: int
    history: list[NoteHistoryEntry] = []
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    comment: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
