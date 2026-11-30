from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.appointment import Appointment, AppointmentStatus
from app.schemas.appointment import AppointmentCreate
from app.services import customer_service


def create_appointment(db: Session, data: AppointmentCreate) -> Appointment:
    customer_service.get_customer(db, data.customer_id)  # 404 if customer is missing
    appointment = Appointment(**data.model_dump())
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


def list_appointments(db: Session, skip: int, limit: int) -> Sequence[Appointment]:
    statement = select(Appointment).order_by(Appointment.id).offset(skip).limit(limit)
    return db.scalars(statement).all()


def get_appointment(db: Session, appointment_id: int) -> Appointment:
    appointment = db.get(Appointment, appointment_id)
    if appointment is None:
        raise NotFoundError("Appointment", appointment_id)
    return appointment


def update_appointment_status(
    db: Session, appointment_id: int, status: AppointmentStatus
) -> Appointment:
    appointment = get_appointment(db, appointment_id)
    appointment.status = status
    db.commit()
    db.refresh(appointment)
    return appointment
