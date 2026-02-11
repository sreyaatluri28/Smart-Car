#!/bin/bash

# AWS EC2 Deployment Script for Smart Car Audio Surveillance Platform

set -e

echo "======================================"
echo "Smart Car Audio Surveillance Platform"
echo "AWS EC2 Deployment Script"
echo "======================================"

# Update system
echo "Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
echo "Installing Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
fi

# Install Docker Compose
echo "Installing Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Install Git
echo "Installing Git..."
sudo apt-get install -y git

# Clone repository (if not exists)
if [ ! -d "smart-car-audio-surveillance" ]; then
    echo "Cloning repository..."
    git clone <YOUR_REPOSITORY_URL> smart-car-audio-surveillance
    cd smart-car-audio-surveillance
else
    echo "Repository exists, pulling latest changes..."
    cd smart-car-audio-surveillance
    git pull
fi

# Create environment file
echo "Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp backend/.env.example .env
    echo "Please edit .env file with production values"
    nano .env
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p deployment/ssl
mkdir -p backend/logs
mkdir -p ml_services/models

# Build and start services
echo "Building Docker images..."
docker-compose build

echo "Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 30

# Run database migrations
echo "Running database migrations..."
docker-compose exec backend alembic upgrade head

# Check service health
echo "Checking service health..."
curl -f http://localhost:8000/health || echo "Backend not ready"
curl -f http://localhost:8001/health || echo "ML service not ready"
curl -f http://localhost:8002/health || echo "IOT manager not ready"
curl -f http://localhost:3000 || echo "Frontend not ready"

# Display status
echo ""
echo "======================================"
echo "Deployment Status"
echo "======================================"
docker-compose ps

echo ""
echo "======================================"
echo "Deployment Complete!"
echo "======================================"
echo "Access the application at: http://$(curl -s ifconfig.me)"
echo "Backend API: http://$(curl -s ifconfig.me):8000/docs"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop services: docker-compose down"
echo "======================================"
