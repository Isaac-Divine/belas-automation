from fastapi import APIRouter, status

from app.api.deps import DbSession, Limit, ResourceId, Skip
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadRead, LeadStatusUpdate
from app.services import lead_service

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("", response_model=LeadRead, status_code=status.HTTP_201_CREATED)
def create_lead(payload: LeadCreate, db: DbSession) -> Lead:
    return lead_service.create_lead(db, payload)


@router.get("", response_model=list[LeadRead])
def list_leads(db: DbSession, skip: Skip = 0, limit: Limit = 50):
    return lead_service.list_leads(db, skip, limit)


@router.get("/{lead_id}", response_model=LeadRead)
def get_lead(lead_id: ResourceId, db: DbSession) -> Lead:
    return lead_service.get_lead(db, lead_id)


@router.patch("/{lead_id}/status", response_model=LeadRead)
def update_lead_status(
    lead_id: ResourceId, payload: LeadStatusUpdate, db: DbSession
) -> Lead:
    return lead_service.update_lead_status(db, lead_id, payload.status)
