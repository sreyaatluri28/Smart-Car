# Quick Start Guide

## Prerequisites

Before you begin, ensure you have the following installed:
- **Docker** (v20.10 or higher)
- **Docker Compose** (v2.0 or higher)
- **Git**
- **Node.js** (v16 or higher) - for local frontend development
- **Python** (v3.9 or higher) - for local backend development

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd smart-car-audio-surveillance
```

### 2. Quick Start with Docker (Recommended)

```bash
# Make start script executable
chmod +x start.sh

# Run the start script
./start.sh
```

This will:
- Create environment files
- Set up necessary directories
- Start all services using Docker Compose
- Check service health

### 3. Access the Application

Once all services are running:

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ML Service**: http://localhost:8001
- **IOT Manager**: http://localhost:8002

### 4. Default Login Credentials

```
Username: admin
Password: admin123
```

⚠️ **Important**: Change these credentials immediately in production!

## Manual Setup (Alternative)

If you prefer manual setup:

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your settings
nano .env

# Run the backend
uvicorn main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Start development server
npm start
```

### ML Service Setup

```bash
cd ml_services

# Install dependencies
pip install -r requirements.txt

# Run the service
python audio_classifier/service.py
```

### IOT Manager Setup

```bash
cd iot_manager

# Install dependencies
pip install -r requirements.txt

# Run the service
uvicorn service:app --reload --port 8002
```

## Database Setup

### Using Docker

The Docker Compose setup automatically creates and configures the databases.

### Manual Database Setup

```bash
# Install PostgreSQL
sudo apt-get install postgresql

# Create database
sudo -u postgres createdb smart_car_db

# Install MongoDB
# Follow instructions at https://docs.mongodb.com/manual/installation/

# Install Redis
sudo apt-get install redis-server
```

## Configuration

### Environment Variables

Key environment variables to configure:

#### Backend (`backend/.env`)
```env
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/smart_car_db
MONGODB_URL=mongodb://localhost:27017
REDIS_URL=redis://localhost:6379/0
```

#### Frontend (`frontend/.env`)
```env
REACT_APP_API_URL=http://localhost:8000/api/v1
REACT_APP_ML_SERVICE_URL=http://localhost:8001
```

## Testing the Installation

### 1. Check Service Health

```bash
# Backend
curl http://localhost:8000/health

# ML Service
curl http://localhost:8001/health

# IOT Manager
curl http://localhost:8002/health
```

### 2. Test API Authentication

```bash
# Register a new user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "testpass123",
    "full_name": "Test User",
    "role": "car_owner"
  }'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=testpass123"
```

### 3. Create a Test Car

```bash
# Use the access token from login
curl -X POST "http://localhost:8000/api/v1/cars" \
  -H "Authorization: Bearer <your_access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "vin": "1HGBH41JXMN109186",
    "make": "Tesla",
    "model": "Model 3",
    "year": 2023,
    "license_plate": "TEST123",
    "color": "White"
  }'
```

## Common Issues and Solutions

### Port Already in Use

```bash
# Check what's using the port
lsof -i :8000

# Kill the process or change the port in docker-compose.yml
```

### Docker Permission Denied

```bash
# Add your user to docker group
sudo usermod -aG docker $USER

# Log out and back in for changes to take effect
```

### Database Connection Error

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

### Frontend Not Loading

```bash
# Check if node_modules is installed
cd frontend && npm install

# Clear cache and rebuild
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

## Development Tips

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f ml_service
```

### Rebuilding After Changes

```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build backend

# Restart services
docker-compose up -d
```

### Running Tests

```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm test
```

### Database Migrations

```bash
# Create a new migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Apply migrations
docker-compose exec backend alembic upgrade head

# Rollback migration
docker-compose exec backend alembic downgrade -1
```

## Next Steps

1. **Configure AWS Services**: Set up S3 for audio storage
2. **Set Up Email**: Configure SMTP for email notifications
3. **Add Sample Data**: Create test cars and devices
4. **Explore API**: Visit http://localhost:8000/docs
5. **Customize Dashboard**: Modify frontend components
6. **Train Custom Models**: Add custom audio classification models

## Getting Help

- **Documentation**: Check `/docs` folder for detailed guides
- **API Reference**: http://localhost:8000/docs
- **Logs**: Use `docker-compose logs -f` to view service logs
- **Issues**: Check GitHub issues or contact support

## Stopping the Application

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose down -v

# Stop specific service
docker-compose stop backend
```

## Updating the Application

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose build
docker-compose up -d
```

## Production Deployment

For production deployment on AWS EC2, refer to:
- `deployment/AWS_DEPLOYMENT.md` - Detailed AWS deployment guide
- `deployment/deploy.sh` - Automated deployment script

```bash
# On EC2 instance
chmod +x deployment/deploy.sh
./deployment/deploy.sh
```

## Security Checklist

Before deploying to production:

- [ ] Change all default passwords
- [ ] Generate strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Configure SSL/TLS certificates
- [ ] Set up firewall rules
- [ ] Enable CORS only for trusted domains
- [ ] Configure rate limiting
- [ ] Set up backup procedures
- [ ] Enable logging and monitoring
- [ ] Review and update security groups
- [ ] Use environment-specific configurations

## Support

For additional help:
- Email: support@smartcar-audio.com
- Documentation: `/docs`
- API Reference: http://localhost:8000/docs
