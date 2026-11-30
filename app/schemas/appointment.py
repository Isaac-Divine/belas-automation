from datetime import datetime

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.core.database import MAX_DB_ID
from app.models.appointment import AppointmentStatus


class AppointmentCreate(BaseModel):
    """New appointments always start as `scheduled`.

    `scheduled_at` must include a timezone (e.g. 2030-01-15T10:00:00Z or +01:00),
    so a time is never ambiguous.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: int = Field(gt=0, le=MAX_DB_ID)
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    scheduled_at: AwareDatetime


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    title: str
    description: str | None
    scheduled_at: datetime
    status: AppointmentStatus
    created_at: datetime
