# Smart Car Audio Surveillance - Demonstration Guide

## Project Overview
**Intelligent cloud platform for smart cars providing reliable surveillance monitoring and reporting services based on audio big data and machine learning models.**

---

## What to Demonstrate

### 1. System Architecture (5 minutes)
Show the complete microservices architecture:

```
┌─────────────────────────────────────────────────────────┐
│                    User Groups                          │
│  • Car Owners  • IOT Team  • Service Staff  • Admin    │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│              Frontend Dashboard (React)                  │
│  Port 3000 - Material-UI Interface                      │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│               Backend API (FastAPI)                      │
│  Port 8000 - 30+ REST Endpoints                         │
└─────────────────────────────────────────────────────────┘
                    ↓           ↓
        ┌──────────────┐   ┌──────────────┐
        │  ML Service  │   │ IOT Manager  │
        │  Port 8001   │   │  Port 8002   │
        │  YAMNet AI   │   │  WebSocket   │
        └──────────────┘   └──────────────┘
                    ↓
        ┌─────────────────────────┐
        │ Databases (3)           │
        │ • PostgreSQL (Cars)     │
        │ • MongoDB (Audio Data)  │
        │ • Redis (Cache/Queue)   │
        └─────────────────────────┘
```

**Key Points:**
- Microservices architecture deployed on AWS EC2
- 4 main services running in Docker containers
- 3 databases for different data types
- Role-based access control (4 user roles)

---

### 2. Dashboard Overview (3 minutes)

**Navigate to:** http://localhost:3000

Show the main dashboard with real-time statistics:
- ✅ Total Cars: 3
- ✅ Connected Cars: Shows real-time connectivity
- ✅ Online Devices: 2 IOT devices
- ✅ Critical Alerts: Active dangerous events

**Explain:**
- Car owners see only their cars
- IOT team manages devices
- Service staff handles alerts
- Admin has full access

---

### 3. Car Management (3 minutes)

**Navigate to:** Dashboard → Smart Cars

**Demonstrate:**
1. **View car list** showing:
   - VIN, Make/Model, Year
   - License Plate, Connection Status
   
2. **Add a new car:**
   ```
   VIN: WBA3B1C50DF123456
   Make: BMW
   Model: X5
   Year: 2024
   License Plate: GHI789
   Color: Silver
   ```

3. **Show car details:**
   - Owner information
   - Associated IOT devices
   - Subscription plan
   - Connection history

**Key Point:** Cars are linked to user accounts and IOT devices

---

### 4. IOT Device Manager (5 minutes)

**Navigate to:** Dashboard → IOT Devices

**Demonstrate:**
1. **View device list:**
   - Device ID, Name, Type (microphone/camera/sensor)
   - Status (online/offline), IP Address
   - Firmware version

2. **Add new device:**
   ```
   Device ID: IOT-SENSOR-003
   Name: External Sound Sensor
   Type: sensor
   Car: Tesla Model 3
   IP Address: 192.168.1.103
   ```

3. **Explain IOT Manager Service:**
   - WebSocket connection for real-time updates
   - Heartbeat monitoring (5-minute timeout)
   - Device control commands
   - Port: 8002

**Test WebSocket (Terminal):**
```bash
# Show IOT service logs
docker-compose logs iot_manager -f
```

**Key Point:** IOT devices collect audio data from smart cars in real-time

---

### 5. 🎯 CORE FEATURE: ML Audio Classification (10 minutes)

**This is the main project feature!**

**Navigate to:** API Documentation at http://localhost:8000/docs

#### 5.1 Show ML Service Architecture
```
Audio File (WAV/MP3) 
    ↓
Upload to Backend API
    ↓
Send to ML Service (Port 8001)
    ↓
YAMNet Model Analysis
    ↓
Detect Sound Events
    ↓
Create Alerts
    ↓
Store in MongoDB
```

#### 5.2 Supported Sound Categories (13+)
- 🚗 **Vehicle Sounds:** Collision, Tire screech, Engine trouble, Horn
- 🚨 **Emergency:** Police/Ambulance siren, Fire alarm
- 👥 **Human:** Screaming, Crying, Shouting, Distress calls
- 🔊 **Environmental:** Glass breaking, Gunshots, Alarms, Animal sounds

#### 5.3 Live Demonstration

**Option A - Using API Docs:**
1. Go to http://localhost:8000/docs
2. Find `POST /api/v1/audio/upload`
3. Click "Try it out"
4. Upload a test audio file (.wav/.mp3)
5. Set car_id = 1
6. Execute

**Option B - Using Terminal:**
```bash
# Download a test siren sound
curl -o /tmp/siren.wav "https://freesound.org/data/previews/..."

# Upload for classification
TOKEN=$(cat /tmp/token.txt)
curl -X POST http://localhost:8000/api/v1/audio/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/tmp/siren.wav" \
  -F "car_id=1"
```

**Expected Output:**
```json
{
  "audio_id": "abc123...",
  "classification": {
    "sounds_detected": [
      {
        "category": "emergency_siren",
        "confidence": 0.95,
        "timestamp": 1.2
      }
    ],
    "alert_created": true,
    "alert_id": 3,
    "severity": "high"
  }
}
```

#### 5.4 Explain the ML Model

**Show in terminal:**
```bash
# View ML service logs
docker-compose logs ml_service --tail=50
```

**Key Points:**
- **YAMNet** - Google's audio event detection model
- Pre-trained on AudioSet (2M+ audio clips)
- Real-time classification (< 2 seconds)
- 521 audio event classes mapped to 13+ car safety categories
- Confidence scores for each detection

---

### 6. Alert Management (5 minutes)

**Navigate to:** Dashboard → Alerts

**Demonstrate:**
1. **View alert list:**
   - Type (collision, siren, etc.)
   - Severity (critical/high/medium/low)
   - Status (active/acknowledged/resolved)
   - Timestamp

2. **Alert details:**
   - Associated car information
   - Audio file link
   - ML confidence score
   - Detection metadata

3. **Alert workflow:**
   - System auto-creates alerts for dangerous sounds
   - Service staff acknowledges alerts
   - Can assign to team members
   - Track resolution status

**Show automatic alert creation:**
```bash
# When audio uploaded → ML detects danger → Alert created automatically
# Check recent alerts
TOKEN=$(cat /tmp/token.txt)
curl -s http://localhost:8000/api/v1/alerts/?severity=critical \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
```

---

### 7. API Documentation (3 minutes)

**Navigate to:** http://localhost:8000/docs

**Highlight key endpoints:**

1. **Authentication** (`/api/v1/auth/`)
   - Register, Login, Refresh token

2. **Cars** (`/api/v1/cars/`)
   - CRUD operations for smart cars
   - Owner assignment

3. **Devices** (`/api/v1/devices/`)
   - IOT device management
   - Status monitoring

4. **Audio** (`/api/v1/audio/`)
   - Upload audio files (max 50MB)
   - Classify audio events
   - Retrieve analysis results

5. **Alerts** (`/api/v1/alerts/`)
   - List, filter, manage alerts
   - Update status
   - Alert subscriptions

6. **Dashboard** (`/api/v1/dashboard/`)
   - System statistics
   - Real-time metrics

**Total:** 30+ endpoints with full OpenAPI documentation

---

### 8. Database Architecture (2 minutes)

**Show database usage:**

```bash
# PostgreSQL - Structured data
docker exec -it smart_car_postgres psql -U postgres -d smart_car_db -c "\dt"
# Tables: users, cars, iot_devices, alerts, alert_subscriptions

# MongoDB - Audio metadata
docker exec -it smart_car_mongodb mongosh --eval "show dbs"
# Collections: audio_files, classifications, analysis_results

# Redis - Caching & Sessions
docker exec -it smart_car_redis redis-cli INFO
```

**Explain:**
- **PostgreSQL:** User accounts, cars, devices, alerts (relational)
- **MongoDB:** Audio files metadata, ML results (document-based)
- **Redis:** Session management, API rate limiting, task queue

---

### 9. Role-Based Access Control (2 minutes)

**Demonstrate different user roles:**

| Role | Access Level | Permissions |
|------|-------------|-------------|
| **Admin** | Full system access | Manage users, all cars, all devices, system settings |
| **Service Staff** | Alert management | View all alerts, assign tasks, resolve issues |
| **IOT Team** | Device management | Manage devices, firmware updates, monitoring |
| **Car Owner** | Personal cars only | View own cars, devices, alerts |

**Show in action:**
- Login as admin → See all data
- Explain car owner would only see their vehicles

---

### 10. Docker Deployment (3 minutes)

**Show running containers:**
```bash
docker-compose ps
```

**Output shows:**
- ✅ smart_car_backend (FastAPI)
- ✅ smart_car_ml (ML Service)
- ✅ smart_car_iot (IOT Manager)
- ✅ smart_car_frontend (React)
- ✅ smart_car_postgres (Database)
- ✅ smart_car_mongodb (Database)
- ✅ smart_car_redis (Cache)
- ✅ smart_car_nginx (Reverse Proxy)

**Explain deployment:**
- All services containerized with Docker
- Docker Compose orchestration
- Ready for AWS EC2 deployment
- Nginx reverse proxy for routing
- Volume mounts for data persistence

---

### 11. AWS EC2 Deployment (3 minutes)

**Show deployment readiness:**

```bash
# View deployment script
cat deployment/deploy.sh

# View AWS deployment guide
cat deployment/AWS_DEPLOYMENT.md
```

**Explain:**
- One-click deployment script
- Automated EC2 instance setup
- Security groups configured
- Domain setup with SSL
- Auto-scaling ready

**Production deployment command:**
```bash
./deployment/deploy.sh
```

---

## Key Technical Achievements

### ✅ Requirements Met:

1. **User Groups (3):** ✓ Car Owners, IOT Team, Service Staff, Admin
2. **System Dashboard:** ✓ Real-time statistics and monitoring
3. **IOT Device Manager:** ✓ WebSocket-based device management
4. **Alert System:** ✓ ML-powered automatic alert generation
5. **Database Management:** ✓ PostgreSQL + MongoDB + Redis
6. **ML Audio Analysis:** ✓ YAMNet model with 13+ categories
7. **AWS Deployment:** ✓ Docker + deployment scripts ready

### 🎯 Core Technologies:

- **Backend:** FastAPI, SQLAlchemy, Pydantic
- **Frontend:** React, Material-UI, Axios
- **ML:** TensorFlow 2.15, YAMNet, Librosa
- **Databases:** PostgreSQL 14, MongoDB 6, Redis 7
- **Deployment:** Docker, Docker Compose, Nginx, AWS EC2
- **Authentication:** JWT tokens, bcrypt encryption

### 📊 Scale:

- 4 microservices
- 30+ API endpoints
- 13+ audio event categories
- 4 user roles with RBAC
- 5 database models with relationships
- 50MB max audio file size
- Real-time WebSocket connectivity

---

## Quick Demo Script (15 minutes)

1. **Introduction (1 min):** Explain project purpose
2. **Architecture (2 min):** Show system diagram
3. **Dashboard (2 min):** Navigate through UI
4. **Add Car/Device (2 min):** Create test data
5. **🎯 ML Audio Demo (5 min):** Upload audio, show classification
6. **Alert Management (2 min):** Show auto-generated alerts
7. **Conclusion (1 min):** Highlight AWS deployment readiness

---

## Backup Demo (If Audio File Not Available)

Show the ML Service directly:

```bash
# Test ML classification endpoint
curl -X POST http://localhost:8001/classify \
  -H "Content-Type: application/json" \
  -d '{"audio_url": "sample.wav"}'

# View ML service logs showing model loading
docker-compose logs ml_service

# Explain YAMNet model capabilities
# Show code: ml_services/audio_classifier/classifier.py
```

---

## Questions to Prepare For

1. **Why use YAMNet model?**
   - Pre-trained on 2M+ audio clips
   - Real-time classification
   - High accuracy for environmental sounds

2. **Why microservices architecture?**
   - Independent scaling (ML service can scale separately)
   - Technology flexibility
   - Fault isolation

3. **Why 3 databases?**
   - PostgreSQL: Relational data (cars, users)
   - MongoDB: Unstructured audio metadata
   - Redis: Fast caching and sessions

4. **Security measures?**
   - JWT authentication
   - Bcrypt password hashing
   - Role-based access control
   - Rate limiting

5. **How does real-time IOT work?**
   - WebSocket connections
   - Heartbeat monitoring
   - Auto-reconnection

---

## Final Checklist

Before demo:
- [ ] All Docker containers running
- [ ] Login credentials ready (admin/admin123)
- [ ] Test audio file prepared (optional)
- [ ] Browser opened to http://localhost:3000
- [ ] API docs opened at http://localhost:8000/docs
- [ ] Terminal ready for commands
- [ ] Understand ML classification flow

---

## Summary

**This project demonstrates:**
- ✅ Cloud-based microservices platform
- ✅ Machine learning for audio event detection
- ✅ IOT device management
- ✅ Real-time monitoring and alerts
- ✅ Role-based multi-user system
- ✅ Production-ready AWS deployment

**The core innovation:** Using ML (YAMNet) to automatically detect dangerous events from smart car audio and create real-time alerts for car owners and emergency responders.
