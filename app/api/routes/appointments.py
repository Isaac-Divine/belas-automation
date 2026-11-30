from fastapi import APIRouter, status

from app.api.deps import DbSession, Limit, ResourceId, Skip
from app.models.appointment import Appointment
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentStatusUpdate,
)
from app.services import appointment_service

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
def create_appointment(payload: AppointmentCreate, db: DbSession) -> Appointment:
    return appointment_service.create_appointment(db, payload)


@router.get("", response_model=list[AppointmentRead])
def list_appointments(db: DbSession, skip: Skip = 0, limit: Limit = 50):
    return appointment_service.list_appointments(db, skip, limit)


@router.get("/{appointment_id}", response_model=AppointmentRead)
def get_appointment(appointment_id: ResourceId, db: DbSession) -> Appointment:
    return appointment_service.get_appointment(db, appointment_id)


@router.patch("/{appointment_id}/status", response_model=AppointmentRead)
def update_appointment_status(
    appointment_id: ResourceId, payload: AppointmentStatusUpdate, db: DbSession
) -> Appointment:
    return appointment_service.update_appointment_status(
        db, appointment_id, payload.status
    )
