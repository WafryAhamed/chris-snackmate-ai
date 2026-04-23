#!/bin/bash

# SnackMate Backend Development Setup

echo "📦 Installing dependencies..."
npm install

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env and configure it:"
echo "   cp ../.env.example ../.env"
echo ""
echo "2. Start Docker Compose to initialize the PostgreSQL database:"
echo "   cd .."
echo "   docker-compose up -d"
echo ""
echo "3. Start the development server:"
echo "   npm run dev"
echo ""
echo "4. The API will be available at http://localhost:3001"
echo "   Health check: http://localhost:3001/health"
