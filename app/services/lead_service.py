from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.lead import Lead, LeadStatus
from app.schemas.lead import LeadCreate
from app.services import customer_service


def create_lead(db: Session, data: LeadCreate) -> Lead:
    customer_service.get_customer(db, data.customer_id)  # 404 if customer is missing
    lead = Lead(**data.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def list_leads(db: Session, skip: int, limit: int) -> Sequence[Lead]:
    statement = select(Lead).order_by(Lead.id).offset(skip).limit(limit)
    return db.scalars(statement).all()


def get_lead(db: Session, lead_id: int) -> Lead:
    lead = db.get(Lead, lead_id)
    if lead is None:
        raise NotFoundError("Lead", lead_id)
    return lead


def update_lead_status(db: Session, lead_id: int, status: LeadStatus) -> Lead:
    lead = get_lead(db, lead_id)
    lead.status = status
    db.commit()
    db.refresh(lead)
    return lead
