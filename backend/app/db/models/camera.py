"""Camera model."""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Camera(Base):
    """Represents a camera/observation point."""

    __tablename__ = "cameras"

    id = Column(String, primary_key=True)
    venue_id = Column(String, ForeignKey("venues.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    # Zone association
    zone_id = Column(String, ForeignKey("zones.id"), nullable=True)
    
    # Location
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    x = Column(Float, nullable=True)
    y = Column(Float, nullable=True)
    
    # Status
    status = Column(String, default="online")  # online, offline, degraded
    
    # Last observation
    last_observation_time = Column(DateTime, nullable=True)
    last_people_count = Column(Integer, default=0)
    last_density = Column(Float, default=0.0)
    last_confidence = Column(Float, default=0.0)
    
    # Metadata
    camera_type = Column(String, default="rgb")  # rgb, thermal, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Camera {self.id}: {self.name}>"
