# Intelligent Cloud Platform for Smart Car Audio Surveillance

## Overview

A comprehensive cloud-based platform for autonomous smart cars that provides reliable safety surveillance using audio big data and machine learning models. The system detects and classifies audio-based sound noises for monitoring and alerting diverse car-related concerns including driving emergencies, safety, and security issues.

## Features

### Core Intelligence Services
- **Audio Noise Detection & Classification**: Real-time detection of inside/outside car noises for on-road and roadside driving scenarios
- **Passenger/Animal Sound Recognition**: Identifies and recognizes human and animal sounds within vehicles
- **Automated Alert System**: Generates pre-defined alerts and sends notifications to car owners, providers, and customers
- **Real-time Monitoring Dashboard**: Comprehensive system overview with statistics and analytics

### User Roles & Access Control
1. **Smart Car Owners**: Configure and subscribe to surveillance intelligence services
2. **Edge-based IOT and Devices Team**: Manage IOT devices (camera/audio), configurations, and Wi-Fi connectivity
3. **Cloud Service Staff**: Access system dashboard for managing autonomous cars, connectivity, AI models, and alert configurations

## System Architecture

```
├── backend/                 # FastAPI backend server
│   ├── api/                # REST API endpoints
│   ├── models/             # Database models
│   ├── services/           # Business logic
│   ├── auth/               # Authentication & authorization
│   └── config/             # Configuration files
├── frontend/               # React dashboard
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   └── utils/         # Utilities
├── ml_services/            # Machine Learning services
│   ├── audio_classifier/  # Audio classification models
│   ├── preprocessing/     # Data preprocessing
│   └── training/          # Model training scripts
├── database/               # Database schemas and migrations
├── iot_manager/            # IOT device management service
├── deployment/             # AWS EC2 deployment configs
└── docs/                   # Documentation

```

## Technology Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **PostgreSQL**: Relational database for structured data
- **MongoDB**: NoSQL database for audio metadata and logs
- **Redis**: Caching and real-time data
- **Celery**: Async task processing

### Frontend
- **React.js**: Modern UI framework
- **Material-UI**: Component library
- **Chart.js**: Data visualization
- **Socket.io**: Real-time updates

### Machine Learning
- **TensorFlow/PyTorch**: Deep learning frameworks
- **Librosa**: Audio processing
- **Scikit-learn**: ML utilities
- **YAMNet**: Pre-trained audio classification

### Infrastructure
- **Docker**: Containerization
- **Nginx**: Reverse proxy
- **AWS EC2**: Cloud deployment
- **AWS S3**: Audio file storage
- **AWS RDS**: Managed database

## Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- Docker & Docker Compose
- PostgreSQL 14+
- MongoDB 6+
- Redis 7+

### Local Development Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd smart-car-audio-surveillance
```

2. **Set up backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
```

3. **Set up database**
```bash
# PostgreSQL
createdb smart_car_db

# Run migrations
cd backend
alembic upgrade head
```

4. **Set up frontend**
```bash
cd frontend
npm install
cp .env.example .env
# Edit .env with your configuration
```

5. **Set up ML services**
```bash
cd ml_services
pip install -r requirements.txt
# Download pre-trained models
python scripts/download_models.py
```

### Running the Application

**Using Docker Compose (Recommended)**
```bash
docker-compose up -d
```

**Manual Start**
```bash
# Terminal 1: Backend API
cd backend
uvicorn main:app --reload --port 8000

# Terminal 2: ML Service
cd ml_services
python audio_classifier/service.py

# Terminal 3: IOT Manager
cd iot_manager
python service.py

# Terminal 4: Celery Worker
cd backend
celery -A tasks.celery worker --loglevel=info

# Terminal 5: Frontend
cd frontend
npm start
```

Access the application:
- Frontend Dashboard: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## API Documentation

### Authentication
```
POST /api/auth/login
POST /api/auth/register
POST /api/auth/refresh
```

### Smart Cars
```
GET    /api/cars
POST   /api/cars
GET    /api/cars/{car_id}
PUT    /api/cars/{car_id}
DELETE /api/cars/{car_id}
GET    /api/cars/{car_id}/status
```

### IOT Devices
```
GET    /api/devices
POST   /api/devices
GET    /api/devices/{device_id}
PUT    /api/devices/{device_id}
DELETE /api/devices/{device_id}
POST   /api/devices/{device_id}/connect
POST   /api/devices/{device_id}/disconnect
GET    /api/devices/{device_id}/status
```

### Alerts
```
GET    /api/alerts
POST   /api/alerts
GET    /api/alerts/{alert_id}
PUT    /api/alerts/{alert_id}
DELETE /api/alerts/{alert_id}
GET    /api/alerts/car/{car_id}
GET    /api/alerts/stats
```

### Audio Processing
```
POST   /api/audio/upload
POST   /api/audio/analyze
GET    /api/audio/results/{job_id}
```

## AWS EC2 Deployment

### 1. Prepare EC2 Instance
```bash
# Launch Ubuntu 22.04 LTS instance
# Security Group: Allow ports 80, 443, 22, 8000

# Connect to instance
ssh -i your-key.pem ubuntu@your-ec2-ip
```

### 2. Install Dependencies
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 3. Deploy Application
```bash
# Clone repository
git clone <repository-url>
cd smart-car-audio-surveillance

# Configure environment
cp deployment/.env.production .env
nano .env  # Edit with production values

# Build and start
docker-compose -f docker-compose.prod.yml up -d

# Set up Nginx
sudo cp deployment/nginx.conf /etc/nginx/sites-available/smart-car
sudo ln -s /etc/nginx/sites-available/smart-car /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 4. Configure SSL (Optional)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## System Components

### 1. System Dashboard
- Real-time monitoring of connected cars
- Alert statistics and analytics
- User activity logs
- System health metrics
- Interactive charts and visualizations

### 2. IOT Device Manager
- Add/update/delete IOT devices
- Device configuration management
- Network connectivity control
- Device status monitoring
- Firmware updates

### 3. Alert Tracking & Monitoring
- Real-time alert display
- Alert classification and prioritization
- Historical alert analysis
- Custom alert rule configuration
- Multi-channel notifications (email, SMS, push)

### 4. Database Management
- Car information records
- IOT device metadata
- Alert logs and history
- User accounts and permissions
- Audio processing results

## Audio Classification Types

The system supports detection and classification of:

### Safety & Emergency Sounds
- Collision/crash sounds
- Tire screeching
- Horn honking
- Emergency vehicle sirens
- Breaking glass

### Vehicle Health Sounds
- Engine abnormalities
- Brake issues
- Suspension problems
- Transmission noises

### Passenger Sounds
- Distress calls
- Crying (infant/child)
- Aggressive behavior
- Medical emergencies

### Animal Detection
- Pet distress sounds
- Wildlife encounters
- Animal in vehicle detection

### Environmental Sounds
- Weather conditions (heavy rain, hail)
- Road conditions
- Construction zones

## Development

### Running Tests
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# ML model tests
cd ml_services
pytest tests/
```

### Code Quality
```bash
# Python linting
flake8 backend/
black backend/

# JavaScript linting
cd frontend
npm run lint
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions and support:
- Email: support@smartcar-audio.com
- Documentation: https://docs.smartcar-audio.com
- Issues: GitHub Issues

## Authors

Cloud Platforms Team - December 2025

## Acknowledgments

- YAMNet pre-trained audio classification model
- Urban Sound Dataset for training data
- AWS for cloud infrastructure
