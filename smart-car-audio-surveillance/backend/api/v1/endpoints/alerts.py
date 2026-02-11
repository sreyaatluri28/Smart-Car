"""Alerts endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from config.database import get_db
from models.user import User
from models.alert import Alert, AlertType, AlertSeverity, AlertStatus
from auth.dependencies import allow_all, allow_service_staff

router = APIRouter()

class AlertCreate(BaseModel):
    car_id: int
    alert_type: AlertType
    severity: AlertSeverity
    title: str
    description: Optional[str] = None
    confidence_score: Optional[float] = None
    audio_file_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class AlertResponse(BaseModel):
    id: int
    car_id: int
    alert_type: AlertType
    severity: AlertSeverity
    status: AlertStatus
    title: str
    description: Optional[str]
    confidence_score: Optional[float]
    detection_timestamp: datetime
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_address: Optional[str] = None
    notification_sent: bool
    created_at: datetime
    class Config:
        from_attributes = True

@router.get("/", response_model=List[AlertResponse])
def get_alerts(skip: int = 0, limit: int = 100, severity: Optional[AlertSeverity] = None, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    query = db.query(Alert)
    if severity:
        query = query.filter(Alert.severity == severity)
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts

@router.post("/", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
def create_alert(alert_data: AlertCreate, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    alert = Alert(**alert_data.model_dump(), detection_timestamp=datetime.utcnow())
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert

@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(alert_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert

@router.put("/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.status = AlertStatus.ACKNOWLEDGED
    alert.acknowledged_by = current_user.username
    alert.acknowledged_at = datetime.utcnow()
    db.commit()
    return {"message": "Alert acknowledged", "alert_id": alert.id}

@router.put("/{alert_id}/resolve")
def resolve_alert(alert_id: int, resolution_notes: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.status = AlertStatus.RESOLVED
    alert.resolved_by = current_user.username
    alert.resolved_at = datetime.utcnow()
    alert.resolution_notes = resolution_notes
    db.commit()
    return {"message": "Alert resolved", "alert_id": alert.id}

@router.get("/car/{car_id}", response_model=List[AlertResponse])
def get_car_alerts(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    alerts = db.query(Alert).filter(Alert.car_id == car_id).order_by(Alert.created_at.desc()).all()
    return alerts

@router.get("/stats/summary")
def get_alert_stats(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    total_alerts = db.query(Alert).count()
    critical_alerts = db.query(Alert).filter(Alert.severity == AlertSeverity.CRITICAL).count()
    unresolved_alerts = db.query(Alert).filter(Alert.status == AlertStatus.NEW).count()
    return {"total_alerts": total_alerts, "critical_alerts": critical_alerts, "unresolved_alerts": unresolved_alerts}
