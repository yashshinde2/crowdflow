"""Event management API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_session
from app.schemas.common import EventCreate, EventResponse
from app.services.database import EventService

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/", response_model=list[EventResponse])
async def list_events(db: Session = Depends(get_session)):
    """List all events."""
    service = EventService(db)
    events = service.list_events()
    return events


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: str, db: Session = Depends(get_session)):
    """Get event details."""
    service = EventService(db)
    event = service.get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(req: EventCreate, db: Session = Depends(get_session)):
    """Create new event."""
    service = EventService(db)
    event = service.create_event(
        name=req.name,
        description=req.description,
        venue_id=req.venue_id,
        start_time=req.start_time,
        end_time=req.end_time,
        expected_capacity=req.expected_capacity,
        expected_arrival_rate=req.expected_arrival_rate,
    )
    return event


@router.put("/{event_id}/status")
async def update_event_status(event_id: str, status: str, db: Session = Depends(get_session)):
    """Update event status (planning, active, paused, completed)."""
    service = EventService(db)
    event = service.update_event_status(event_id, status)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"status": "updated", "event_id": event_id}
