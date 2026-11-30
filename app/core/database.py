import enum
from collections.abc import Iterator

from sqlalchemy import Enum, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

# Largest value of a PostgreSQL INTEGER column. IDs above this can never exist,
# and sending them to PostgreSQL would raise a database error instead of a clean 404.
MAX_DB_ID = 2_147_483_647

settings = get_settings()

engine = create_engine(
    settings.database_url,
    echo=settings.debug,  # log generated SQL when DEBUG=true
    pool_pre_ping=True,  # transparently replace dead pooled connections
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Parent class of every SQLAlchemy model."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one database session per request, always closed afterwards."""
    with SessionLocal() as session:
        yield session


def string_enum(enum_class: type[enum.Enum]) -> Enum:
    """Store a Python enum as a plain VARCHAR holding the enum *value* (e.g. "new").

    Plain strings keep migrations simple (adding a status later needs no
    ALTER TYPE) and behave the same on PostgreSQL and on SQLite in tests.
    """
    return Enum(
        enum_class,
        native_enum=False,
        length=20,
        values_callable=lambda members: [member.value for member in members],
    )
