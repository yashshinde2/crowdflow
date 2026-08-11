"""Venue models (nodes, edges, zones)."""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.db.database import Base


class Venue(Base):
    """Represents a venue/location."""

    __tablename__ = "venues"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    # Location
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Metadata
    total_area = Column(Float, nullable=True)  # m²
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    nodes = relationship("VenueNode", back_populates="venue", cascade="all, delete-orphan")
    edges = relationship("VenueEdge", back_populates="venue", cascade="all, delete-orphan")
    zones = relationship("Zone", back_populates="venue", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Venue {self.id}: {self.name}>"


class Zone(Base):
    """Represents a zone/area within a venue."""

    __tablename__ = "zones"

    id = Column(String, primary_key=True)
    venue_id = Column(String, ForeignKey("venues.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    # Physical properties
    area = Column(Float, nullable=False)  # m²
    capacity = Column(Integer, nullable=False)
    
    # Metadata
    zone_type = Column(String, nullable=False)  # grandstand, paddock, fan_zone, food_area, parking, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    venue = relationship("Venue", back_populates="zones")
    
    def __repr__(self):
        return f"<Zone {self.id}: {self.name}>"


class VenueNode(Base):
    """Represents a node in the venue graph."""

    __tablename__ = "venue_nodes"

    id = Column(String, primary_key=True)
    venue_id = Column(String, ForeignKey("venues.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    # Type
    node_type = Column(String, nullable=False)  # gate, junction, zone, exit, emergency_exit, etc.
    
    # Position (for visualization)
    x = Column(Float, nullable=True)
    y = Column(Float, nullable=True)
    z = Column(Float, nullable=True)
    
    # Physical properties
    capacity = Column(Integer, nullable=False)
    area = Column(Float, nullable=True)  # m²
    
    # Zone association
    zone_id = Column(String, ForeignKey("zones.id"), nullable=True)
    
    # Status
    active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    venue = relationship("Venue", back_populates="nodes")
    
    def __repr__(self):
        return f"<VenueNode {self.id}: {self.name} ({self.node_type})>"


class VenueEdge(Base):
    """Represents an edge (pathway) in the venue graph."""

    __tablename__ = "venue_edges"

    id = Column(String, primary_key=True)
    venue_id = Column(String, ForeignKey("venues.id"), nullable=False)
    source_node_id = Column(String, ForeignKey("venue_nodes.id"), nullable=False)
    target_node_id = Column(String, ForeignKey("venue_nodes.id"), nullable=False)
    
    # Physical properties
    length = Column(Float, nullable=False)  # meters
    width = Column(Float, nullable=False)  # meters
    capacity = Column(Integer, nullable=False)  # people
    
    # Travel time
    base_travel_time = Column(Float, nullable=False)  # seconds
    
    # Status
    active = Column(Boolean, default=True)
    blocked = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    venue = relationship("Venue", back_populates="edges")
    
    def __repr__(self):
        return f"<VenueEdge {self.id}: {self.source_node_id} → {self.target_node_id}>"
