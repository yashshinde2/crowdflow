#!/bin/bash
# Quick Start Guide for CrowdFlow AI Backend

set -e

echo "🚀 CrowdFlow AI - Quick Start Setup"
echo "===================================="
echo ""

# Check Python
echo "1️⃣  Checking Python version..."
python --version | grep -q "3.11\|3.12\|3.13" && echo "✓ Python 3.11+ found" || { echo "❌ Python 3.11+ required"; exit 1; }

# Check dependencies
cd backend
echo ""
echo "2️⃣  Checking dependencies..."
pip show fastapi > /dev/null && echo "✓ Core dependencies found" || { echo "❌ Run: pip install -r requirements.txt"; exit 1; }

# PostgreSQL check
echo ""
echo "3️⃣  PostgreSQL Setup"
echo "   ⚠️  Requires PostgreSQL 14+ running locally"
echo "   Create database:"
echo "   $ psql -U postgres"
echo "   # CREATE DATABASE crowdflow_db OWNER crowdflow;"
echo ""
read -p "   Continue? (y/n) " -n 1 -r
echo ""
[[ $REPLY =~ ^[Yy]$ ]] || exit 0

# Update .env
echo ""
echo "4️⃣  Configuring environment..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "   📝 Created .env - update DATABASE_URL if needed"
else
    echo "   ✓ .env exists"
fi

# Seed database
echo ""
echo "5️⃣  Initializing database..."
python scripts/seed_database.py

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next: Start backend with:"
echo "   python -m uvicorn app.main:app --reload"
echo ""
echo "Access API at: http://localhost:8000"
echo "View docs at:  http://localhost:8000/docs"
