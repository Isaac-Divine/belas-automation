from fastapi import APIRouter, status

from app.api.deps import DbSession, Limit, ResourceId, Skip
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerRead, CustomerUpdate
from app.services import customer_service

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, db: DbSession) -> Customer:
    return customer_service.create_customer(db, payload)


@router.get("", response_model=list[CustomerRead])
def list_customers(db: DbSession, skip: Skip = 0, limit: Limit = 50):
    return customer_service.list_customers(db, skip, limit)


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: ResourceId, db: DbSession) -> Customer:
    return customer_service.get_customer(db, customer_id)


@router.put("/{customer_id}", response_model=CustomerRead)
def update_customer(
    customer_id: ResourceId, payload: CustomerUpdate, db: DbSession
) -> Customer:
    return customer_service.update_customer(db, customer_id, payload)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: ResourceId, db: DbSession) -> None:
    customer_service.delete_customer(db, customer_id)
