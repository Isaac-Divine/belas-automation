import os

# Must run BEFORE the app is imported. Environment variables take priority over
# any .env file, so the tests can never pick up a real database URL.
os.environ["DATABASE_URL"] = "sqlite://"

from collections.abc import Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.core.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def db_session() -> Iterator[Session]:
    """A brand-new in-memory SQLite database for every single test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # one shared connection, so the in-memory DB persists
    )
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """API client whose database dependency points at the test database."""

    def override_get_db() -> Iterator[Session]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def customer_payload() -> dict:
    return {
        "full_name": "Ada Okafor",
        "email": "ada@example.com",
        "phone": "+234 803 123 4567",
        "company": "Okafor Logistics",
        "notes": "Referred by a partner",
    }


@pytest.fixture
def customer(client: TestClient, customer_payload: dict) -> dict:
    """A customer that already exists in the test database."""
    response = client.post("/api/v1/customers", json=customer_payload)
    assert response.status_code == 201
    return response.json()
