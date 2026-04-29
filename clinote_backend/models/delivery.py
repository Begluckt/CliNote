from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from enum import Enum


class DeliveryStatus(str, Enum):
    queued = "queued"
    sent = "sent"
    delivered = "delivered"
    bounced = "bounced"
    failed = "failed"


class DeliveryResponse(BaseModel):
    delivery_id: str
    note_id: str
    note_type: str
    recipient: str
    recipient_name: str
    status: DeliveryStatus
    error: Optional[str] = None
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class SendRequest(BaseModel):
    overrides: Optional[list[dict]] = None
    scheduled_at: Optional[datetime] = None
