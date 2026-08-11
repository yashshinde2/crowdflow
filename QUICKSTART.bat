@echo off
REM Quick Start Guide for CrowdFlow AI Backend (Windows)

echo.
echo 🚀 CrowdFlow AI - Quick Start Setup
echo ====================================
echo.

REM Check Python
echo 1️⃣  Checking Python version...
python --version | find "3.11" >nul || find "3.12" >nul || find "3.13" >nul
if errorlevel 1 (
    echo ❌ Python 3.11+ required
    exit /b 1
)
echo ✓ Python 3.11+ found

REM Check dependencies
cd backend
echo.
echo 2️⃣  Checking dependencies...
pip show fastapi >nul
if errorlevel 1 (
    echo ❌ Run: pip install -r requirements.txt
    exit /b 1
)
echo ✓ Core dependencies found

REM PostgreSQL check
echo.
echo 3️⃣  PostgreSQL Setup
echo    ⚠️  Requires PostgreSQL 14+ running locally
echo    Create database:
echo    $ psql -U postgres
echo    # CREATE DATABASE crowdflow_db OWNER crowdflow;
echo.
set /p continue="   Continue? (y/n): "
if /i not "%continue%"=="y" exit /b 0

REM Update .env
echo.
echo 4️⃣  Configuring environment...
if not exist ".env" (
    copy .env.example .env
    echo    📝 Created .env - update DATABASE_URL if needed
) else (
    echo    ✓ .env exists
)

REM Seed database
echo.
echo 5️⃣  Initializing database...
python scripts/seed_database.py

echo.
echo ✅ Setup complete!
echo.
echo Next: Start backend with:
echo    python -m uvicorn app.main:app --reload
echo.
echo Access API at: http://localhost:8000
echo View docs at:  http://localhost:8000/docs
