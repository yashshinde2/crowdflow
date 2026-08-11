"""Venue management API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_session
from app.services.database import VenueService

router = APIRouter(prefix="/venues", tags=["venues"])


@router.get("/{venue_id}")
async def get_venue(venue_id: str, db: Session = Depends(get_session)):
    """Get venue structure."""
    service = VenueService(db)
    structure = service.get_venue_structure(venue_id)
    if not structure:
        raise HTTPException(status_code=404, detail="Venue not found")
    return structure


@router.get("/{venue_id}/nodes")
async def get_venue_nodes(venue_id: str, db: Session = Depends(get_session)):
    """Get all nodes in venue."""
    service = VenueService(db)
    structure = service.get_venue_structure(venue_id)
    if not structure:
        raise HTTPException(status_code=404, detail="Venue not found")
    return {"nodes": structure.get("nodes", [])}


@router.get("/{venue_id}/edges")
async def get_venue_edges(venue_id: str, db: Session = Depends(get_session)):
    """Get all edges in venue."""
    service = VenueService(db)
    structure = service.get_venue_structure(venue_id)
    if not structure:
        raise HTTPException(status_code=404, detail="Venue not found")
    return {"edges": structure.get("edges", [])}


@router.get("/{venue_id}/zones")
async def get_venue_zones(venue_id: str, db: Session = Depends(get_session)):
    """Get all zones in venue."""
    service = VenueService(db)
    structure = service.get_venue_structure(venue_id)
    if not structure:
        raise HTTPException(status_code=404, detail="Venue not found")
    return {"zones": structure.get("zones", [])}
