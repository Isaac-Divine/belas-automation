from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.database import MAX_DB_ID
from app.models.lead import LeadPriority, LeadStatus


class LeadCreate(BaseModel):
    """New leads always start as `new`, so status is not accepted here."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: int = Field(gt=0, le=MAX_DB_ID)
    source: str = Field(min_length=1, max_length=100)
    service_requested: str = Field(min_length=1, max_length=255)
    message: str | None = Field(default=None, max_length=5000)
    priority: LeadPriority = LeadPriority.MEDIUM


class LeadStatusUpdate(BaseModel):
    status: LeadStatus


class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    source: str
    service_requested: str
    message: str | None
    status: LeadStatus
    priority: LeadPriority
    created_at: datetime
    updated_at: datetime
