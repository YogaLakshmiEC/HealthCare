#!/bin/bash
# Quick Start Guide for Healthcare Dashboard

echo "================================"
echo "Healthcare Dashboard - Quick Start"
echo "================================"
echo ""

# Check if running from correct directory
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Please run this from the project root directory"
    exit 1
fi

echo "🚀 Starting Healthcare Dashboard..."
echo ""

# Option 1: Docker (Recommended)
echo "Would you like to use Docker? (y/n)"
read -r use_docker

if [ "$use_docker" = "y" ]; then
    echo ""
    echo "📦 Building and starting Docker containers..."
    docker-compose up --build
    echo ""
    echo "✅ Application started!"
    echo ""
    echo "📱 Frontend: http://localhost:5173"
    echo "📊 Backend API: http://localhost:8000/docs"
    echo "🤖 ML Service: http://localhost:8001/docs"
else
    echo ""
    echo "⚙️ Manual startup (requires 3 terminals)"
    echo ""
    echo "Terminal 1 - ML Service:"
    echo "  cd ml_service"
    echo "  python -m uvicorn main:app --host 0.0.0.0 --port 8001"
    echo ""
    echo "Terminal 2 - Backend API:"
    echo "  python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
    echo ""
    echo "Terminal 3 - Frontend:"
    echo "  cd frontend"
    echo "  npm install"
    echo "  npm run dev"
    echo ""
    echo "Then visit: http://localhost:5173"
fi
