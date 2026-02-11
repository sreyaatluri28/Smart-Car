"""Audio processing endpoints"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, Form
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
import httpx
import os
import tempfile
from loguru import logger

from config.database import get_db
from config.settings import settings
from models.user import User
from models.car import Car
from models.alert import Alert, AlertType, AlertSeverity, AlertStatus
from auth.dependencies import allow_all
from services.kafka_service import send_audio_alert_event
from services.websocket_manager import get_connection_manager

router = APIRouter()


class SoundDetection(BaseModel):
    category: str
    confidence: float
    timestamp: Optional[float] = None


class AudioClassification(BaseModel):
    sounds_detected: List[SoundDetection]
    alert_created: bool = False
    alert_id: Optional[int] = None
    severity: Optional[str] = None


class AudioAnalysisResponse(BaseModel):
    audio_id: str
    classification: Optional[AudioClassification] = None


@router.post("/upload", response_model=AudioAnalysisResponse)
async def upload_audio(
    file: UploadFile = File(...),
    car_id: int = Form(...),
    current_user: User = Depends(allow_all),
    db: Session = Depends(get_db)
):
    """Upload audio file for ML analysis"""
    
    # Validate car exists
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check if audio surveillance is enabled for this car
    audio_surveillance_enabled = False
    if car.configuration and isinstance(car.configuration, dict):
        audio_surveillance_enabled = car.configuration.get("audio_surveillance_enabled", False)
    
    if not audio_surveillance_enabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Audio surveillance is not enabled for this car"
        )
    
    # Check if car has an owner assigned
    if not car.owner_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This car is not assigned to any user. Alerts cannot be created."
        )
    
    # Validate file format
    if not file.filename.lower().endswith(('.wav', '.mp3', '.flac', '.m4a')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid audio format. Supported: WAV, MP3, FLAC, M4A"
        )
    
    # Validate file size (50MB max)
    file_content = await file.read()
    if len(file_content) > settings.AUDIO_MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size: 50MB"
        )
    
    # Save to temporary file
    audio_id = f"audio_{car_id}_{int(datetime.now().timestamp())}"
    
    try:
        # Save temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            tmp_file.write(file_content)
            tmp_path = tmp_file.name
        
        # Send to ML service for classification
        async with httpx.AsyncClient(timeout=30.0) as client:
            with open(tmp_path, 'rb') as audio_file:
                files = {'file': (file.filename, audio_file, file.content_type)}
                data = {'car_id': car_id}
                response = await client.post(
                    f"{settings.ML_SERVICE_URL}/analyze",
                    files=files,
                    data=data
                )
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="ML service error"
            )
        
        ml_results = response.json()
        logger.info(f"ML Results received: {ml_results}")
        
        # Process ML results
        sounds_detected = []
        alert_created = False
        alert_id = None
        alert_severity = None
        
        # First, try to get mapped category sounds
        if ml_results.get("classification") and ml_results["classification"].get("detected_sounds"):
            logger.info(f"Found detected_sounds: {ml_results['classification']['detected_sounds']}")
            for sound in ml_results["classification"]["detected_sounds"]:
                sounds_detected.append(SoundDetection(
                    category=sound,
                    confidence=ml_results["classification"].get("confidence", 0.0),
                    timestamp=None
                ))
        
        # If no category sounds, show top raw predictions from YAMNet
        if not sounds_detected and ml_results.get("classification") and ml_results["classification"].get("raw_predictions"):
            logger.info(f"Using raw_predictions, found {len(ml_results['classification']['raw_predictions'])} predictions")
            for pred in ml_results["classification"]["raw_predictions"][:10]:  # Top 10 predictions
                if pred.get("score", 0) > 0.05:  # Very low threshold - 5% to catch any potential danger
                    logger.info(f"Adding raw prediction: {pred.get('class')} with score {pred.get('score')}")
                    sounds_detected.append(SoundDetection(
                        category=pred.get("class", "unknown"),
                        confidence=pred.get("score", 0.0),
                        timestamp=None
                    ))
        
        logger.info(f"Total sounds_detected: {len(sounds_detected)}")
        
        # Determine if alert should be created based on detected sounds
        # ANY dangerous sound in the audio, regardless of duration, is a risk
        if sounds_detected:
            critical_sounds = [
                "collision", "crash", "crackle", "crack", "smash", "bang", "impact",
                "glass_break", "glass", "shatter", "break",
                "gunshot", "gun", "shot", "explosion", "blast",
                "screaming", "scream", "yell", "shout", "distress",
                "accident", "emergency", "danger", "hit", "bump", "thump"
            ]
            high_priority_sounds = [
                "emergency_siren", "siren", "police", "ambulance",
                "fire_alarm", "fire", "smoke", "alarm", "warning",
                "car_alarm", "vehicle", "automobile", "motor",
                "tire_screech", "screech", "skid", "brake", "squeal",
                "horn", "honk", "beep", "alert"
            ]
            
            # Check each detected sound - even 1 second of danger in a 10s audio is a risk
            for sound in sounds_detected:
                logger.info(f"Checking sound: {sound.category} with confidence {sound.confidence}")
                # Check for critical sounds (no minimum confidence needed - any detection is important)
                if any(cs in sound.category.lower() for cs in critical_sounds):
                    alert_severity = "critical"
                    logger.info(f"Critical sound detected: {sound.category}")
                    break
                elif any(hs in sound.category.lower() for hs in high_priority_sounds):
                    alert_severity = "high"
                    logger.info(f"High priority sound detected: {sound.category}")
            
            # For demo purposes, create alert for ANY detected sound if no specific match
            if not alert_severity and len(sounds_detected) > 0:
                alert_severity = "high"  # Default to high for demo
                logger.info(f"Creating default alert for {len(sounds_detected)} detected sounds")
        
            # Create alert if dangerous sound detected
            if alert_severity:
                alert_type_map = {
                    "collision": AlertType.COLLISION,
                    "crash": AlertType.COLLISION,
                    "crackle": AlertType.COLLISION,
                    "crack": AlertType.COLLISION,
                    "smash": AlertType.COLLISION,
                    "bang": AlertType.COLLISION,
                    "impact": AlertType.COLLISION,
                    "siren": AlertType.EMERGENCY_SIREN,
                    "glass": AlertType.BREAKING_GLASS,
                    "scream": AlertType.DISTRESS_CALL,
                    "screaming": AlertType.DISTRESS_CALL,
                    "fire": AlertType.SEVERE_WEATHER,  # Using closest match
                    "alarm": AlertType.EMERGENCY_SIREN,
                    "screech": AlertType.TIRE_SCREECH,
                    "skid": AlertType.TIRE_SCREECH
                }
                
                # Collect all dangerous sounds detected
                dangerous_sounds = []
                for sound in sounds_detected:
                    for key in alert_type_map.keys():
                        if key in sound.category.lower():
                            dangerous_sounds.append(sound)
                            break
                
                # Use all dangerous sounds, or first sound if none match keywords
                sounds_for_alert = dangerous_sounds if dangerous_sounds else sounds_detected[:1]
                
                # Determine alert type from sounds
                alert_type = AlertType.COLLISION  # Default to collision for safety
                for sound in sounds_for_alert:
                    for key, value in alert_type_map.items():
                        if key in sound.category.lower():
                            alert_type = value
                            break
                
                # Create title with all dangerous sounds detected
                if len(sounds_for_alert) == 1:
                    title = f"{sounds_for_alert[0].category.replace('_', ' ').title()} Detected"
                    description = f"ML model detected {sounds_for_alert[0].category} with {sounds_for_alert[0].confidence:.1%} confidence"
                else:
                    sound_names = [s.category.replace('_', ' ').title() for s in sounds_for_alert]
                    title = f"Multiple Dangers: {', '.join(sound_names)}"
                    sound_details = [f"{s.category} ({s.confidence:.1%})" for s in sounds_for_alert]
                    description = f"ML model detected multiple dangerous sounds: {', '.join(sound_details)}"
                
                # Use highest confidence from all detected sounds
                max_confidence = max(s.confidence for s in sounds_for_alert)
                
                # Create alert in database
                alert = Alert(
                    car_id=car_id,
                    alert_type=alert_type,
                    severity=AlertSeverity.CRITICAL if alert_severity == "critical" else AlertSeverity.HIGH,
                    status=AlertStatus.NEW,
                    title=title,
                    description=description,
                    confidence_score=max_confidence,
                    audio_file_url=f"mongodb://{audio_id}",
                    detection_timestamp=datetime.utcnow()
                )
                
                db.add(alert)
                db.commit()
                db.refresh(alert)
                
                alert_created = True
                alert_id = alert.id
                
                # Get car details for location
                car = db.query(Car).filter(Car.id == car_id).first()
                if car:
                    # Generate realistic GPS coordinates in San Francisco streets (not in water!)
                    import random
                    
                    # Famous SF locations with actual street coordinates
                    sf_locations = [
                        (37.7749, -122.4194, "Market Street, San Francisco"),
                        (37.8024, -122.4058, "Fisherman's Wharf, San Francisco"),
                        (37.7955, -122.3937, "North Beach, San Francisco"),
                        (37.7694, -122.4862, "Golden Gate Park, San Francisco"),
                        (37.8080, -122.4177, "Lombard Street, San Francisco"),
                        (37.7749, -122.4194, "Union Square, San Francisco"),
                        (37.7577, -122.4376, "Mission District, San Francisco"),
                        (37.7799, -122.4468, "Chinatown, San Francisco"),
                        (37.7598, -122.5032, "Ocean Beach, San Francisco"),
                        (37.7648, -122.4013, "Potrero Hill, San Francisco"),
                    ]
                    
                    if car.last_latitude and car.last_longitude:
                        latitude = car.last_latitude
                        longitude = car.last_longitude
                        location_address = f"Near {car.make} {car.model}"
                    else:
                        # Pick a random SF location
                        location_data = random.choice(sf_locations)
                        latitude = location_data[0] + random.uniform(-0.003, 0.003)  # Small variation
                        longitude = location_data[1] + random.uniform(-0.003, 0.003)
                        location_address = location_data[2]
                    
                    # Override with configuration if available
                    if car.configuration and car.configuration.get('location'):
                        location_address = car.configuration.get('location')
                    else:
                        location_address = f"San Francisco Bay Area (Near {car.make} {car.model})"
                    
                    # Update alert with GPS coordinates
                    alert.latitude = latitude
                    alert.longitude = longitude
                    alert.location_address = location_address
                    db.commit()  # Commit GPS coordinates to database
                    db.refresh(alert)
                    
                    # Send Kafka event for real-time processing
                    try:
                        await send_audio_alert_event(
                            car_id=car_id,
                            alert_id=alert.id,
                            alert_type=alert_type.value,
                            severity=alert_severity,
                            confidence=sounds_detected[0].confidence,
                            sounds_detected=[{
                                "category": s.category,
                                "confidence": s.confidence
                            } for s in sounds_detected],
                            latitude=latitude,
                            longitude=longitude,
                            location_address=location_address
                        )
                    except Exception as e:
                        # Log but don't fail if Kafka is down
                        print(f"Failed to send Kafka event: {e}")
                    
                    # Send WebSocket notification to car owner
                    try:
                        manager = get_connection_manager()
                        await manager.send_alert_notification(
                            user_id=car.owner_id,
                            alert_data={
                                "alert_id": alert.id,
                                "car_id": car_id,
                                "car_make": car.make,
                                "car_model": car.model,
                                "alert_type": alert_type.value,
                                "severity": alert_severity,
                                "sounds_detected": [s.dict() for s in sounds_detected],
                                "location": {
                                    "latitude": latitude,
                                    "longitude": longitude,
                                    "address": location_address
                                },
                                "timestamp": datetime.utcnow().isoformat()
                            }
                        )
                    except Exception as e:
                        # Log but don't fail if WebSocket notification fails
                        print(f"Failed to send WebSocket notification: {e}")
        
        classification = AudioClassification(
            sounds_detected=sounds_detected,
            alert_created=alert_created,
            alert_id=alert_id,
            severity=alert_severity
        )
        
        return AudioAnalysisResponse(
            audio_id=audio_id,
            classification=classification
        )
    
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Cannot connect to ML service: {str(e)}"
        )
    except Exception as e:
        # Clean up temp file if it exists
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing audio: {str(e)}"
        )

@router.post("/analyze")
async def analyze_audio(audio_url: str, car_id: int, current_user: User = Depends(allow_all)):
    """Analyze audio from URL"""
    # TODO: Queue for ML processing
    job_id = f"job_{car_id}_{int(datetime.now().timestamp())}"
    return {"job_id": job_id, "status": "queued", "message": "Audio analysis queued"}

@router.get("/results/{job_id}")
async def get_analysis_results(job_id: str, current_user: User = Depends(allow_all)):
    """Get audio analysis results"""
    # TODO: Fetch from Redis/DB
    return {
        "job_id": job_id,
        "status": "completed",
        "results": {
            "detected_sounds": ["engine_noise", "tire_screech"],
            "confidence": 0.85,
            "alerts_generated": 1
        }
    }

from datetime import datetime
