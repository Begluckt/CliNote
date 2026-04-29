from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional


class PatientCreate(BaseModel):
    full_name: str
    dob: date
    nhs_number: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class PatientUpdate(BaseModel):
    full_name: Optional[str] = None
    dob: Optional[date] = None
    nhs_number: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class PatientResponse(PatientCreate):
    patient_id: str
    practice_id: str
    is_active: bool
    session_count: int = 0
    redacted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
