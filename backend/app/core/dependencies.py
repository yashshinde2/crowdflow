"""FastAPI dependency injection."""

from sqlalchemy.orm import Session
from fastapi import Depends

from app.db.database import get_db


def get_session(db: Session = Depends(get_db)) -> Session:
    """Get database session dependency."""
    return db
