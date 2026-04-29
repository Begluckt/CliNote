from pydantic import BaseModel, EmailStr
from typing import Optional, Literal


class DefaultRouting(BaseModel):
    soap_notes: Literal["referring_gp", "none"] = "referring_gp"
    patient_summary_letter: Literal["patient", "none"] = "patient"
    referral_letter: Literal["specialist", "none"] = "specialist"
    thankyou_letter: Literal["referring_gp", "none"] = "referring_gp"
    appointment_note_2: Literal["none"] = "none"


class SettingsUpdate(BaseModel):
    practice_name: Optional[str] = None
    default_language: Optional[str] = None
    gemini_model: Optional[str] = None
    gemini_temperature: Optional[float] = None
    smtp_from_email: Optional[EmailStr] = None
    default_routing: Optional[DefaultRouting] = None


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    system_prompt: Optional[str] = None
    reset: bool = False


class RecipientCreate(BaseModel):
    name: str
    email: EmailStr
    role: Literal["gp", "specialist", "admin", "other"]
    practice: Optional[str] = None
    note_types: list[str] = []
    is_default: bool = False


class RecipientUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[Literal["gp", "specialist", "admin", "other"]] = None
    practice: Optional[str] = None
    note_types: Optional[list[str]] = None
    is_default: Optional[bool] = None
