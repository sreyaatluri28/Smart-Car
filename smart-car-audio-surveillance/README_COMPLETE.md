# 🚗 Smart Car Audio Surveillance Platform

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18.2+-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **An intelligent cloud platform for autonomous smart cars providing reliable safety surveillance through audio-based big data and machine learning**

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [User Roles](#user-roles)
- [API Endpoints](#api-endpoints)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

This platform is designed for autonomous smart cars to provide intelligent surveillance services based on audio big data and machine learning models. It detects and classifies various sound events including:

- 🚨 **Safety & Emergency**: Collisions, tire screeching, sirens, breaking glass
- 🔧 **Vehicle Health**: Engine issues, brake problems, mechanical failures
- 👥 **Passenger Safety**: Distress calls, crying, aggressive behavior
- 🐾 **Animal Detection**: Pet distress, animal presence
- 🌦️ **Environmental**: Severe weather, road hazards

## ✨ Features

### 🔐 **Multi-Role Access Control**
- **Car Owners**: Manage vehicles and view alerts
- **IOT Team**: Control and monitor devices
- **Service Staff**: System-wide monitoring and management

### 🤖 **AI-Powered Audio Classification**
- YAMNet-based sound detection
- 13+ audio event categories
- Real-time classification with confidence scoring
- Custom model training support

### 📊 **Comprehensive Dashboard**
- Real-time statistics and analytics
- Car fleet management
- Device connectivity monitoring
- Alert tracking and resolution

### 🔌 **IOT Device Management**
- WebSocket-based real-time communication
- Heartbeat monitoring
- Remote device control
- Status tracking

### 🚨 **Intelligent Alert System**
- Automated alert generation
- Multi-channel notifications (Email, SMS, Push)
- Alert prioritization and routing
- Historical analysis

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Git
- 4GB+ RAM
- 30GB+ Storage

### Installation

```bash
# 1. Clone the repository
git clone <your-repository-url>
cd smart-car-audio-surveillance

# 2. Run the quick start script
chmod +x start.sh
./start.sh

# 3. Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Default Credentials

```
Username: admin
Password: admin123
```

⚠️ **Change these immediately in production!**

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Quick Start Guide](docs/QUICKSTART.md) | Get up and running quickly |
| [API Documentation](docs/API.md) | Complete API reference |
| [Architecture](docs/ARCHITECTURE.md) | System design and structure |
| [AWS Deployment](deployment/AWS_DEPLOYMENT.md) | Production deployment guide |
| [System Diagram](docs/SYSTEM_DIAGRAM.md) | Visual architecture |
| [Project Summary](PROJECT_SUMMARY.md) | Comprehensive overview |

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 14, MongoDB 6, Redis 7
- **Authentication**: JWT, OAuth2, bcrypt
- **ORM**: SQLAlchemy
- **Async Tasks**: Celery

### Frontend
- **Framework**: React 18.2
- **UI Library**: Material-UI 5.14
- **State Management**: React Hooks
- **Charts**: Chart.js, Recharts
- **HTTP Client**: Axios

### Machine Learning
- **Framework**: TensorFlow 2.15
- **Model**: YAMNet (AudioSet)
- **Audio Processing**: Librosa
- **Deployment**: FastAPI microservice

### Infrastructure
- **Containerization**: Docker, Docker Compose
- **Reverse Proxy**: Nginx
- **Cloud**: AWS EC2, S3, RDS
- **CI/CD**: GitHub Actions ready

## 📁 Project Structure

```
smart-car-audio-surveillance/
├── backend/                # FastAPI backend API
│   ├── api/               # REST endpoints
│   ├── auth/              # Authentication
│   ├── models/            # Database models
│   └── middleware/        # Custom middleware
├── frontend/              # React dashboard
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   └── services/     # API services
├── ml_services/           # ML audio classification
│   └── audio_classifier/  # YAMNet implementation
├── iot_manager/           # IOT device management
├── deployment/            # Deployment configs
│   ├── nginx.conf        # Nginx configuration
│   ├── deploy.sh         # Deployment script
│   └── AWS_DEPLOYMENT.md # AWS guide
├── docs/                  # Documentation
├── database/              # DB migrations
├── docker-compose.yml     # Service orchestration
└── start.sh              # Quick start script
```

## 👥 User Roles

### 🚗 Car Owner
- View and manage owned vehicles
- Configure surveillance services
- Access personal alerts
- Upload audio files
- View subscription details

### 🔧 IOT Team
- Add/update/delete IOT devices
- Configure device settings
- Monitor connectivity
- Control device states
- View device logs

### 👔 Service Staff
- Access system dashboard
- Monitor all vehicles
- Manage alerts system-wide
- View analytics and reports
- Acknowledge/resolve issues

### 🛡️ Admin (All Permissions)
- Full system access
- User management
- System configuration
- Database management

## 🔌 API Endpoints

### Authentication
```
POST   /api/v1/auth/register    - Register new user
POST   /api/v1/auth/login       - Login and get token
GET    /api/v1/auth/me          - Get current user
POST   /api/v1/auth/refresh     - Refresh token
```

### Cars
```
GET    /api/v1/cars             - List cars
POST   /api/v1/cars             - Create car
GET    /api/v1/cars/{id}        - Get car details
PUT    /api/v1/cars/{id}        - Update car
DELETE /api/v1/cars/{id}        - Delete car
GET    /api/v1/cars/{id}/status - Get car status
```

### Devices
```
GET    /api/v1/devices              - List devices
POST   /api/v1/devices              - Create device
GET    /api/v1/devices/{id}         - Get device
PUT    /api/v1/devices/{id}         - Update device
DELETE /api/v1/devices/{id}         - Delete device
POST   /api/v1/devices/{id}/connect - Connect device
```

### Alerts
```
GET    /api/v1/alerts           - List alerts
POST   /api/v1/alerts           - Create alert
GET    /api/v1/alerts/{id}      - Get alert
PUT    /api/v1/alerts/{id}/ack  - Acknowledge alert
PUT    /api/v1/alerts/{id}/resolve - Resolve alert
GET    /api/v1/alerts/stats     - Get statistics
```

For complete API documentation, visit: http://localhost:8000/docs

## 🚀 Deployment

### Local Development

```bash
./start.sh
```

### Production (AWS EC2)

```bash
# On EC2 instance
chmod +x deployment/deploy.sh
./deployment/deploy.sh
```

### Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📊 System Architecture

```
┌─────────────┐
│   Frontend  │ (React Dashboard)
│   :3000     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│    Nginx    │ (Reverse Proxy)
│    :80      │
└──────┬──────┘
       │
       ├────────────────────┬─────────────────┐
       ▼                    ▼                 ▼
┌─────────────┐      ┌─────────────┐  ┌─────────────┐
│  Backend    │      │  ML Service │  │IOT Manager  │
│  :8000      │◄────►│  :8001      │  │  :8002      │
└──────┬──────┘      └─────────────┘  └─────────────┘
       │
       ├────────────────────┬─────────────────┐
       ▼                    ▼                 ▼
┌─────────────┐      ┌─────────────┐  ┌─────────────┐
│ PostgreSQL  │      │   MongoDB   │  │    Redis    │
│   :5432     │      │   :27017    │  │   :6379     │
└─────────────┘      └─────────────┘  └─────────────┘
```

## 🎓 Academic Project Requirements ✅

This project fulfills all requirements for Option #1 - Intelligent Cloud Platform:

- ✅ **Audio-based surveillance** for smart cars
- ✅ **Machine learning models** for sound classification
- ✅ **Multi-role user system** (3 user groups)
- ✅ **System dashboard** with statistics
- ✅ **IOT device manager** component
- ✅ **Alert tracking** and monitoring
- ✅ **Database management** for all entities
- ✅ **AWS EC2 deployment** ready

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **YAMNet** - Pre-trained audio classification model
- **AudioSet** - Audio event dataset
- **FastAPI** - Modern Python web framework
- **React** - Frontend library
- **Material-UI** - Component library

## 📞 Support

- 📧 Email: support@smartcar-audio.com
- 📖 Documentation: `/docs`
- 🐛 Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions

## 🎯 Project Status

✅ **Version 1.0.0** - Production Ready

- Complete backend API implementation
- Functional React dashboard
- ML audio classification service
- IOT device management
- Docker containerization
- AWS EC2 deployment scripts
- Comprehensive documentation

---

**Built with ❤️ for Cloud Platforms Course - December 2025**

**Reference Project**: Inspired by [ML-Based Vehicle Predictive Maintenance System](https://github.com/iDharshan/ML-Based-Vehicle-Predictive-Maintenance-System-with-Real-Time-Visualization)

---

## 🔗 Quick Links

- [🚀 Quick Start](docs/QUICKSTART.md)
- [📖 API Docs](docs/API.md)
- [🏗️ Architecture](docs/ARCHITECTURE.md)
- [☁️ AWS Deployment](deployment/AWS_DEPLOYMENT.md)
- [📊 System Diagram](docs/SYSTEM_DIAGRAM.md)
- [📝 Project Summary](PROJECT_SUMMARY.md)
