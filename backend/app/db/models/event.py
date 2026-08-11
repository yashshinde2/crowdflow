"""Event model."""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean
from sqlalchemy.orm import relationship

from app.db.database import Base


class Event(Base):
    """Represents a venue event."""

    __tablename__ = "events"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    venue_id = Column(String, nullable=False)
    
    # Event timing
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    # Crowd parameters
    expected_capacity = Column(Integer, default=50000)
    expected_arrival_rate = Column(Float, default=184.0)  # people per minute
    
    # Status
    status = Column(String, default="planning")  # planning, active, paused, completed
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Event {self.id}: {self.name}>"
