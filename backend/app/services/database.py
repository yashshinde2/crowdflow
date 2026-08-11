"""Service layer for business logic."""

from typing import List, Optional, Dict
from sqlalchemy.orm import Session

from app.db.models.event import Event
from app.db.models.venue import Venue, VenueNode, VenueEdge, Zone
from app.db.models.camera import Camera
from app.schemas.common import EventResponse, CameraStatusResponse


class EventService:
    """Service for event operations."""

    def __init__(self, db: Session):
        """Initialize service."""
        self.db = db

    def create_event(self, name: str, description: Optional[str], venue_id: str, **kwargs) -> Event:
        """Create new event."""
        event = Event(
            id=f"event-{name.lower().replace(' ', '-')}",
            name=name,
            description=description,
            venue_id=venue_id,
            **kwargs,
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def get_event(self, event_id: str) -> Optional[Event]:
        """Get event by ID."""
        return self.db.query(Event).filter(Event.id == event_id).first()

    def list_events(self) -> List[Event]:
        """List all events."""
        return self.db.query(Event).all()

    def update_event_status(self, event_id: str, status: str) -> Event:
        """Update event status."""
        event = self.get_event(event_id)
        if event:
            event.status = status
            self.db.commit()
            self.db.refresh(event)
        return event


class VenueService:
    """Service for venue operations."""

    def __init__(self, db: Session):
        """Initialize service."""
        self.db = db

    def create_venue(self, venue_id: str, name: str, **kwargs) -> Venue:
        """Create new venue."""
        venue = Venue(
            id=venue_id,
            name=name,
            **kwargs,
        )
        self.db.add(venue)
        self.db.commit()
        self.db.refresh(venue)
        return venue

    def get_venue(self, venue_id: str) -> Optional[Venue]:
        """Get venue by ID."""
        return self.db.query(Venue).filter(Venue.id == venue_id).first()

    def add_nodes(self, venue_id: str, nodes: List[VenueNode]) -> None:
        """Add nodes to venue."""
        for node in nodes:
            node.venue_id = venue_id
            self.db.add(node)
        self.db.commit()

    def add_edges(self, venue_id: str, edges: List[VenueEdge]) -> None:
        """Add edges to venue."""
        for edge in edges:
            edge.venue_id = venue_id
            self.db.add(edge)
        self.db.commit()

    def add_zones(self, venue_id: str, zones: List[Zone]) -> None:
        """Add zones to venue."""
        for zone in zones:
            zone.venue_id = venue_id
            self.db.add(zone)
        self.db.commit()

    def get_venue_structure(self, venue_id: str) -> Dict:
        """Get complete venue structure (for graph building)."""
        venue = self.get_venue(venue_id)
        if not venue:
            return {}

        nodes = self.db.query(VenueNode).filter(VenueNode.venue_id == venue_id).all()
        edges = self.db.query(VenueEdge).filter(VenueEdge.venue_id == venue_id).all()
        zones = self.db.query(Zone).filter(Zone.venue_id == venue_id).all()

        return {
            "venue": {
                "id": venue.id,
                "name": venue.name,
                "total_area": venue.total_area,
            },
            "nodes": [
                {
                    "id": n.id,
                    "name": n.name,
                    "type": n.node_type,
                    "x": n.x,
                    "y": n.y,
                    "capacity": n.capacity,
                    "area": n.area,
                }
                for n in nodes
            ],
            "edges": [
                {
                    "id": e.id,
                    "source": e.source_node_id,
                    "target": e.target_node_id,
                    "length": e.length,
                    "width": e.width,
                    "capacity": e.capacity,
                    "base_travel_time": e.base_travel_time,
                }
                for e in edges
            ],
            "zones": [
                {
                    "id": z.id,
                    "name": z.name,
                    "type": z.zone_type,
                    "area": z.area,
                    "capacity": z.capacity,
                }
                for z in zones
            ],
        }


class CameraService:
    """Service for camera operations."""

    def __init__(self, db: Session):
        """Initialize service."""
        self.db = db

    def create_camera(self, camera_id: str, venue_id: str, **kwargs) -> Camera:
        """Create new camera."""
        camera = Camera(
            id=camera_id,
            venue_id=venue_id,
            **kwargs,
        )
        self.db.add(camera)
        self.db.commit()
        self.db.refresh(camera)
        return camera

    def get_camera(self, camera_id: str) -> Optional[Camera]:
        """Get camera by ID."""
        return self.db.query(Camera).filter(Camera.id == camera_id).first()

    def list_cameras_by_venue(self, venue_id: str) -> List[Camera]:
        """List cameras for venue."""
        return self.db.query(Camera).filter(Camera.venue_id == venue_id).all()

    def update_camera_observation(
        self,
        camera_id: str,
        people_count: int,
        density: float,
        confidence: float,
    ) -> Optional[Camera]:
        """Update camera with latest observation."""
        camera = self.get_camera(camera_id)
        if camera:
            camera.last_people_count = people_count
            camera.last_density = density
            camera.last_confidence = confidence
            from datetime import datetime
            camera.last_observation_time = datetime.utcnow()
            self.db.commit()
            self.db.refresh(camera)
        return camera

    def set_camera_status(self, camera_id: str, status: str) -> Optional[Camera]:
        """Set camera status."""
        camera = self.get_camera(camera_id)
        if camera:
            camera.status = status
            self.db.commit()
            self.db.refresh(camera)
        return camera
