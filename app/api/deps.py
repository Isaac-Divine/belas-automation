from typing import Annotated

from fastapi import Depends, Path, Query
from sqlalchemy.orm import Session

from app.core.database import MAX_DB_ID, get_db

DbSession = Annotated[Session, Depends(get_db)]

ResourceId = Annotated[int, Path(gt=0, le=MAX_DB_ID)]

Skip = Annotated[int, Query(ge=0, description="Number of records to skip")]
Limit = Annotated[int, Query(ge=1, le=100, description="Maximum records to return")]
