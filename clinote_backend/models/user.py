from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Literal


class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    display_title: str = "Dr."
    role: Literal["doctor", "admin"] = "doctor"


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    full_name: str | None = None
    display_title: str | None = None
    contact_email: EmailStr | None = None
    letter_signature: str | None = None


class UserResponse(UserBase):
    user_id: str
    practice_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
