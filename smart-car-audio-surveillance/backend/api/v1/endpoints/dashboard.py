"""Dashboard endpoints for statistics and monitoring"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from config.database import get_db
from models.user import User
from models.car import Car
from models.iot_device import IOTDevice, DeviceStatus
from models.alert import Alert, AlertSeverity, AlertStatus
from auth.dependencies import allow_service_staff

router = APIRouter()

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get overall dashboard statistics"""
    total_cars = db.query(Car).count()
    active_cars = db.query(Car).filter(Car.is_active == True).count()
    connected_cars = db.query(Car).filter(Car.is_connected == True).count()
    
    total_devices = db.query(IOTDevice).count()
    online_devices = db.query(IOTDevice).filter(IOTDevice.status == DeviceStatus.ONLINE).count()
    
    total_alerts = db.query(Alert).count()
    today_alerts = db.query(Alert).filter(func.date(Alert.created_at) == datetime.utcnow().date()).count()
    critical_alerts = db.query(Alert).filter(Alert.severity == AlertSeverity.CRITICAL, Alert.status != AlertStatus.RESOLVED).count()
    
    return {
        "cars": {"total": total_cars, "active": active_cars, "connected": connected_cars},
        "devices": {"total": total_devices, "online": online_devices},
        "alerts": {"total": total_alerts, "today": today_alerts, "critical": critical_alerts}
    }

@router.get("/alerts/recent")
def get_recent_alerts(limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get recent alerts"""
    alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(limit).all()
    return alerts

@router.get("/cars/status")
def get_cars_status(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get all cars with their connection status"""
    cars = db.query(Car).all()
    return [{"id": c.id, "vin": c.vin, "make": c.make, "model": c.model, "is_connected": c.is_connected} for c in cars]

@router.get("/alerts/timeline")
def get_alerts_timeline(days: int = 7, db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get alerts timeline for the past N days"""
    start_date = datetime.utcnow() - timedelta(days=days)
    alerts = db.query(func.date(Alert.created_at).label('date'), func.count(Alert.id).label('count')).filter(Alert.created_at >= start_date).group_by(func.date(Alert.created_at)).all()
    return [{"date": str(a.date), "count": a.count} for a in alerts]

@router.get("/alerts/severity-distribution")
def get_alerts_severity_distribution(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get distribution of alerts by severity"""
    severity_counts = db.query(Alert.severity, func.count(Alert.id).label('count')).group_by(Alert.severity).all()
    return [{"severity": s.severity.value, "count": s.count} for s in severity_counts]

@router.get("/alerts/type-distribution")
def get_alerts_type_distribution(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get distribution of alerts by type"""
    type_counts = db.query(Alert.alert_type, func.count(Alert.id).label('count')).group_by(Alert.alert_type).all()
    return [{"type": t.alert_type.value, "count": t.count} for t in type_counts]

@router.get("/devices/status-distribution")
def get_devices_status_distribution(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get distribution of devices by status"""
    status_counts = db.query(IOTDevice.status, func.count(IOTDevice.id).label('count')).group_by(IOTDevice.status).all()
    return [{"status": s.status.value, "count": s.count} for s in status_counts]

@router.get("/system/health")
def get_system_health(db: Session = Depends(get_db), current_user: User = Depends(allow_service_staff)):
    """Get system health metrics"""
    total_cars = db.query(Car).count()
    connected_cars = db.query(Car).filter(Car.is_connected == True).count()
    total_devices = db.query(IOTDevice).count()
    online_devices = db.query(IOTDevice).filter(IOTDevice.status == DeviceStatus.ONLINE).count()

    unresolved_alerts = db.query(Alert).filter(Alert.status != AlertStatus.RESOLVED).count()
    critical_unresolved = db.query(Alert).filter(Alert.severity == AlertSeverity.CRITICAL, Alert.status != AlertStatus.RESOLVED).count()

    car_connectivity = (connected_cars / total_cars * 100) if total_cars > 0 else 0
    device_connectivity = (online_devices / total_devices * 100) if total_devices > 0 else 0

    # System health status
    health_status = "healthy"
    if critical_unresolved > 0 or car_connectivity < 50 or device_connectivity < 50:
        health_status = "warning"
    if critical_unresolved > 5 or car_connectivity < 25 or device_connectivity < 25:
        health_status = "critical"

    return {
        "status": health_status,
        "car_connectivity_percent": round(car_connectivity, 2),
        "device_connectivity_percent": round(device_connectivity, 2),
        "unresolved_alerts": unresolved_alerts,
        "critical_unresolved": critical_unresolved
    }
