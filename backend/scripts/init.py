"""Initialize backend from scratch."""

import sys
sys.path.insert(0, '/d:/crowd flow/backend')

from scripts.seed_database import seed_database


if __name__ == "__main__":
    print("🚀 CrowdFlow AI Backend Initialization")
    print("=" * 50)
    
    # Seed database
    seed_database()
    
    print("\n" + "=" * 50)
    print("✅ Backend initialization complete!")
    print("\nNext steps:")
    print("1. Start backend: python -m uvicorn app.main:app --reload")
    print("2. Access API: http://localhost:8000")
    print("3. View docs: http://localhost:8000/docs")
