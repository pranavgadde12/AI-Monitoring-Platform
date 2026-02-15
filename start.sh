#!/bin/bash

# AI Ops Copilot - Quick Start Script

set -e

echo "🚀 AI Ops Copilot - Quick Start"
echo "================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

echo "✅ Docker found"

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating backend/.env..."
    cp backend/.env.example backend/.env
    echo "⚠️  Please update backend/.env with your CLAUDE_API_KEY"
fi

# Start services
echo ""
echo "🐳 Starting Docker Compose..."
docker-compose up --build -d

echo ""
echo "✅ Services are starting..."
echo ""
echo "🌐 Frontend:  http://localhost:3000"
echo "📡 Backend:   http://localhost:8000"
echo "📚 API Docs:  http://localhost:8000/docs"
echo ""
echo "💡 Default credentials:"
echo "   - Sign up with any email/password"
echo "   - Or use existing account"
echo ""
echo "📖 Documentation:"
echo "   - README:      README.md"
echo "   - Architecture: ARCHITECTURE.md"
echo "   - API Docs:    http://localhost:8000/docs"
echo ""
echo "🛑 To stop: docker-compose down"
echo "🔄 To restart: docker-compose restart"
echo ""
