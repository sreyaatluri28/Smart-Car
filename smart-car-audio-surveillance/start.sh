#!/bin/bash

# Quick Start Script for Local Development

echo "======================================"
echo "Smart Car Audio Surveillance Platform"
echo "Local Development Setup"
echo "======================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create environment files
echo "Setting up environment files..."

if [ ! -f "backend/.env" ]; then
    echo "Creating backend/.env..."
    cp backend/.env.example backend/.env
    echo "✓ Created backend/.env"
fi

if [ ! -f "frontend/.env" ]; then
    echo "Creating frontend/.env..."
    cp frontend/.env.example frontend/.env
    echo "✓ Created frontend/.env"
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p backend/logs
mkdir -p ml_services/models
mkdir -p deployment/ssl
mkdir -p data/audio/raw
mkdir -p data/audio/processed

echo "✓ Directories created"

# Start services
echo ""
echo "Starting services with Docker Compose..."
docker-compose up -d

echo ""
echo "Waiting for services to start..."
sleep 15

# Check service health
echo ""
echo "Checking service health..."

check_service() {
    local url=$1
    local name=$2
    if curl -f -s "$url" > /dev/null; then
        echo "✓ $name is running"
    else
        echo "✗ $name is not responding"
    fi
}

check_service "http://localhost:8000/health" "Backend API"
check_service "http://localhost:8001/health" "ML Service"
check_service "http://localhost:8002/health" "IOT Manager"
check_service "http://localhost:3000" "Frontend"

# Display access information
echo ""
echo "======================================"
echo "Services are running!"
echo "======================================"
echo ""
echo "Access URLs:"
echo "  Frontend:        http://localhost:3000"
echo "  Backend API:     http://localhost:8000"
echo "  API Docs:        http://localhost:8000/docs"
echo "  ML Service:      http://localhost:8001"
echo "  IOT Manager:     http://localhost:8002"
echo ""
echo "Default credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "Useful commands:"
echo "  View logs:       docker-compose logs -f"
echo "  Stop services:   docker-compose down"
echo "  Restart:         docker-compose restart"
echo "  Rebuild:         docker-compose build && docker-compose up -d"
echo ""
echo "======================================"
