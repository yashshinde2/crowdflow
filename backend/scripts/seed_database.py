"""Database seeding script for Grand Prix event."""

import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

# Add parent to path
sys.path.insert(0, '/d:/crowd flow/backend')

from app.db.database import SessionLocal, Base, engine
from app.db.models.event import Event
from app.db.models.venue import Venue, VenueNode, VenueEdge, Zone
from app.db.models.camera import Camera
from data.seed_data import (
    create_grand_prix_venue,
    create_grand_prix_event,
    create_grand_prix_cameras,
)


def seed_database():
    """Populate database with seed data."""
    
    print("🌱 Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created")
    
    db = SessionLocal()
    
    try:
        # Check if already seeded
        existing_venue = db.query(Venue).filter(Venue.id == "venue-grand-prix-001").first()
        if existing_venue:
            print("⚠ Database already seeded. Skipping.")
            return
        
        print("\n📍 Creating Grand Prix venue...")
        venue, zones, nodes, edges = create_grand_prix_venue()
        
        db.add(venue)
        db.flush()
        
        # Add zones
        for zone in zones:
            db.add(zone)
        db.flush()
        
        # Add nodes
        for node in nodes:
            db.add(node)
        db.flush()
        
        # Add edges
        for edge in edges:
            db.add(edge)
        db.flush()
        
        print(f"✓ Venue created with {len(nodes)} nodes, {len(edges)} edges, {len(zones)} zones")
        
        # Create event
        print("\n🎪 Creating Grand Prix event...")
        event = create_grand_prix_event()
        db.add(event)
        db.flush()
        print(f"✓ Event created: {event.name}")
        
        # Create cameras
        print("\n📷 Creating cameras...")
        cameras = create_grand_prix_cameras(venue.id)
        for camera in cameras:
            db.add(camera)
        db.flush()
        print(f"✓ Created {len(cameras)} cameras")
        
        # Commit all changes
        db.commit()
        
        print("\n✅ Database seeding complete!")
        print(f"   Venue ID: {venue.id}")
        print(f"   Event ID: {event.id}")
        print(f"   Nodes: {len(nodes)}")
        print(f"   Edges: {len(edges)}")
        print(f"   Zones: {len(zones)}")
        print(f"   Cameras: {len(cameras)}")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
