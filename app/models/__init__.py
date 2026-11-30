# Importing every model here registers it on Base.metadata, which Alembic
# (and the test suite's create_all) rely on.
from app.models.appointment import Appointment, AppointmentStatus
from app.models.customer import Customer
from app.models.lead import Lead, LeadPriority, LeadStatus

__all__ = [
    "Appointment",
    "AppointmentStatus",
    "Customer",
    "Lead",
    "LeadPriority",
    "LeadStatus",
]
