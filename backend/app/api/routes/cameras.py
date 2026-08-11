"""Camera and perception API endpoints."""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_session
from app.services.database import CameraService
from app.schemas.common import CameraStatusResponse

router = APIRouter(prefix="/cameras", tags=["cameras"])


@router.get("/", response_model=list[CameraStatusResponse])
async def list_cameras(venue_id: str = None, db: Session = Depends(get_session)):
    """List cameras."""
    service = CameraService(db)
    if venue_id:
        cameras = service.list_cameras_by_venue(venue_id)
    else:
        # Return all cameras
        cameras = []
    return cameras


@router.get("/{camera_id}", response_model=CameraStatusResponse)
async def get_camera(camera_id: str, db: Session = Depends(get_session)):
    """Get camera details."""
    service = CameraService(db)
    camera = service.get_camera(camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    return camera


@router.get("/{camera_id}/observation")
async def get_camera_observation(camera_id: str, db: Session = Depends(get_session)):
    """Get latest camera observation."""
    service = CameraService(db)
    camera = service.get_camera(camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    return {
        "camera_id": camera_id,
        "people_count": camera.last_people_count,
        "density": camera.last_density,
        "confidence": camera.last_confidence,
        "status": camera.status,
        "timestamp": camera.last_observation_time,
    }
