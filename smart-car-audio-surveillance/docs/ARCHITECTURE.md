# Project Structure

## Overview
```
smart-car-audio-surveillance/
├── backend/                    # FastAPI backend server
│   ├── api/                   # API routes
│   │   └── v1/
│   │       ├── endpoints/     # API endpoint handlers
│   │       └── router.py      # Main API router
│   ├── auth/                  # Authentication & authorization
│   ├── config/                # Configuration management
│   ├── middleware/            # Custom middleware
│   ├── models/                # Database models
│   ├── services/              # Business logic services
│   ├── main.py               # Application entry point
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Backend container config
│   └── .env.example          # Environment variables template
│
├── frontend/                  # React frontend dashboard
│   ├── public/               # Static files
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API service layer
│   │   ├── App.js           # Main app component
│   │   └── index.js         # Entry point
│   ├── package.json          # Node dependencies
│   ├── Dockerfile           # Frontend container config
│   └── .env.example         # Frontend environment variables
│
├── ml_services/              # Machine Learning services
│   ├── audio_classifier/     # Audio classification module
│   │   ├── classifier.py    # ML model implementation
│   │   └── service.py       # ML service API
│   ├── preprocessing/        # Data preprocessing
│   ├── training/             # Model training scripts
│   ├── models/               # Trained model files
│   ├── requirements.txt      # ML dependencies
│   └── Dockerfile           # ML service container
│
├── iot_manager/              # IOT device management service
│   ├── service.py           # IOT manager API
│   ├── requirements.txt      # IOT service dependencies
│   └── Dockerfile           # IOT manager container
│
├── database/                 # Database schemas and migrations
│   ├── migrations/           # Alembic migrations
│   └── init_migration.py    # Initial database setup
│
├── deployment/               # Deployment configurations
│   ├── nginx.conf           # Nginx reverse proxy config
│   ├── deploy.sh            # Automated deployment script
│   ├── AWS_DEPLOYMENT.md    # AWS deployment guide
│   └── ssl/                 # SSL certificates
│
├── docs/                     # Documentation
│   ├── API.md               # API documentation
│   ├── ARCHITECTURE.md      # System architecture
│   └── USER_GUIDE.md        # User guide
│
├── docker-compose.yml        # Docker orchestration
├── .gitignore               # Git ignore rules
├── README.md                # Project overview
└── start.sh                 # Quick start script
```

## Component Descriptions

### Backend (`/backend`)
FastAPI-based REST API server providing:
- User authentication and authorization (JWT)
- Smart car management (CRUD operations)
- IOT device management
- Alert management and notifications
- Audio processing coordination
- Dashboard statistics

**Key Files:**
- `main.py`: Application initialization and routing
- `models/*.py`: SQLAlchemy ORM models
- `api/v1/endpoints/*.py`: API endpoint implementations
- `auth/utils.py`: Authentication utilities
- `config/settings.py`: Application configuration

### Frontend (`/frontend`)
React-based web dashboard featuring:
- User authentication interface
- Real-time dashboard with statistics
- Car management interface
- Device monitoring and control
- Alert tracking and visualization
- Responsive Material-UI design

**Key Files:**
- `App.js`: Main application component
- `pages/*.js`: Page-level components
- `components/Navigation.js`: Navigation menu
- `services/api.js`: Axios API client

### ML Services (`/ml_services`)
Machine learning service for audio classification:
- YAMNet-based audio classification
- Custom sound detection models
- Feature extraction
- Alert generation based on detections

**Key Files:**
- `audio_classifier/classifier.py`: ML model implementation
- `audio_classifier/service.py`: REST API for ML inference

### IOT Manager (`/iot_manager`)
WebSocket-based service for IOT device management:
- Device connectivity tracking
- Heartbeat monitoring
- Command dispatch to devices
- Real-time device status updates

**Key Files:**
- `service.py`: WebSocket server and device management

### Database (`/database`)
Database schemas and migration scripts:
- PostgreSQL for relational data (users, cars, devices, alerts)
- MongoDB for audio metadata and logs
- Alembic migration management

### Deployment (`/deployment`)
Production deployment configurations:
- Docker containerization
- Nginx reverse proxy
- SSL/TLS configuration
- AWS EC2 deployment scripts

## Data Flow

### 1. Audio Detection Flow
```
IOT Device → Audio Capture → Upload to S3 → 
ML Service → Classification → Alert Generation → 
Backend API → Notification Service → User
```

### 2. Device Management Flow
```
Frontend → Backend API → IOT Manager → 
WebSocket Connection → Device → Heartbeat/Status → 
IOT Manager → Backend API → Frontend
```

### 3. Authentication Flow
```
Frontend → Login Request → Backend API → 
JWT Token Generation → Token Storage → 
Authenticated Requests with Token → 
Role-Based Access Control → Response
```

## Technology Stack Summary

| Layer | Technologies |
|-------|-------------|
| **Frontend** | React, Material-UI, Axios, Chart.js |
| **Backend API** | FastAPI, SQLAlchemy, Pydantic |
| **ML Service** | TensorFlow, YAMNet, Librosa |
| **IOT Manager** | FastAPI WebSocket, asyncio |
| **Databases** | PostgreSQL, MongoDB, Redis |
| **Infrastructure** | Docker, Nginx, AWS EC2, S3 |
| **Security** | JWT, bcrypt, SSL/TLS |

## Development Workflow

1. **Local Development**: Use `start.sh` to launch all services
2. **Backend Changes**: Edit in `/backend`, auto-reload enabled
3. **Frontend Changes**: Edit in `/frontend/src`, hot-reload enabled
4. **ML Model Updates**: Update `/ml_services/audio_classifier`
5. **Database Changes**: Create Alembic migration in `/database`
6. **Testing**: Run `pytest` for backend, `npm test` for frontend
7. **Deployment**: Use `/deployment/deploy.sh` for production
