from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Literal
from enum import Enum


class SessionFlags(BaseModel):
    red_flag: bool = False
    referral_needed: bool = False
    medication_change: bool = False


class SessionCreate(BaseModel):
    patient_id: str
    session_type: Literal["initial", "follow-up", "discharge"]
    referred_by: Optional[str] = None
    flags: SessionFlags = SessionFlags()
    scheduled_at: Optional[datetime] = None


class SessionUpdate(BaseModel):
    session_type: Optional[Literal["initial", "follow-up", "discharge"]] = None
    flags: Optional[SessionFlags] = None


class SessionState(str, Enum):
    created = "created"
    recording = "recording"
    uploaded = "uploaded"
    transcribing = "transcribing"
    generating = "generating"
    review = "review"
    sending = "sending"
    completed = "completed"
    cancelled = "cancelled"
    failed = "failed"


class SessionResponse(BaseModel):
    session_id: str
    patient_id: str
    state: SessionState
    session_type: str
    flags: SessionFlags
    created_by: str
    audio_duration_s: Optional[int] = None
    transcript_id: Optional[str] = None
    notes_count: int = 0
    approved_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
