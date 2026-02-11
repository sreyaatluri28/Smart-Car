"""
Seed alerts only for existing cars and devices
"""
import sys
import os
from datetime import datetime, timedelta
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from config.database import SessionLocal
from models.car import Car
from models.iot_device import IOTDevice
from models.alert import Alert, AlertType, AlertSeverity, AlertStatus
from models.user import User


def seed_alerts_only():
    """Seed alerts for existing cars"""
    db = SessionLocal()
    
    try:
        print("🌱 Seeding alerts...")
        
        # Get all cars
        cars = db.query(Car).all()
        print(f"Found {len(cars)} cars")
        
        # Get service staff user
        staff_user = db.query(User).filter(User.email == "service@smartcar.com").first()
        
        # Get devices for metadata
        devices = db.query(IOTDevice).all()
        device_by_car = {}
        for dev in devices:
            if dev.car_id not in device_by_car:
                device_by_car[dev.car_id] = []
            device_by_car[dev.car_id].append(dev)
        
        alert_count = 0
        
        for car in cars:
            if not car.is_active:
                continue
                
            # Get car devices
            car_devices = device_by_car.get(car.id, [])
            
            # Create 1-3 alerts per active car
            num_alerts = random.randint(1, 3)
            
            alert_scenarios = [
                {
                    "type": AlertType.BREAKING_GLASS,
                    "severity": AlertSeverity.HIGH,
                    "status": random.choice([AlertStatus.NEW, AlertStatus.ACKNOWLEDGED, AlertStatus.IN_PROGRESS]),
                    "desc": f"Breaking glass detected",
                    "confidence": round(random.uniform(0.85, 0.98), 2)
                },
                {
                    "type": AlertType.COLLISION,
                    "severity": AlertSeverity.CRITICAL,
                    "status": random.choice([AlertStatus.NEW, AlertStatus.IN_PROGRESS, AlertStatus.RESOLVED]),
                    "desc": f"Collision detected",
                    "confidence": round(random.uniform(0.90, 0.99), 2)
                },
                {
                    "type": AlertType.TIRE_SCREECH,
                    "severity": AlertSeverity.MEDIUM,
                    "status": random.choice([AlertStatus.NEW, AlertStatus.ACKNOWLEDGED]),
                    "desc": f"Tire screech detected",
                    "confidence": round(random.uniform(0.70, 0.88), 2)
                },
                {
                    "type": AlertType.ENGINE_ABNORMALITY,
                    "severity": AlertSeverity.LOW,
                    "status": random.choice([AlertStatus.NEW, AlertStatus.RESOLVED]),
                    "desc": f"Unusual engine sound",
                    "confidence": round(random.uniform(0.65, 0.82), 2)
                },
                {
                    "type": AlertType.EMERGENCY_SIREN,
                    "severity": AlertSeverity.MEDIUM,
                    "status": AlertStatus.RESOLVED,
                    "desc": f"Emergency siren nearby",
                    "confidence": round(random.uniform(0.80, 0.95), 2)
                }
            ]
            
            selected_scenarios = random.sample(alert_scenarios, min(num_alerts, len(alert_scenarios)))
            
            for scenario in selected_scenarios:
                location = car.configuration.get('location', 'Unknown') if car.configuration else 'Unknown'
                device_id = car_devices[0].device_id if car_devices else None
                
                alert = Alert(
                    car_id=car.id,
                    alert_type=scenario["type"],
                    severity=scenario["severity"],
                    status=scenario["status"],
                    title=f"{scenario['type'].replace('_', ' ').title()} Alert",
                    description=f"{scenario['desc']} near {location}",
                    confidence_score=scenario["confidence"],
                    raw_detection_data={
                        "source": "ML Audio Classification",
                        "model": "YAMNet",
                        "location": location,
                        "device_id": device_id
                    },
                    ml_model_version="YAMNet-v1.0",
                    location_address=location,
                    acknowledged_by=staff_user.email if staff_user and scenario["status"] in [AlertStatus.IN_PROGRESS, AlertStatus.ACKNOWLEDGED] else None,
                    acknowledged_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)) if scenario["status"] in [AlertStatus.IN_PROGRESS, AlertStatus.ACKNOWLEDGED] else None,
                    resolved_by=staff_user.email if staff_user and scenario["status"] == AlertStatus.RESOLVED else None,
                    resolved_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)) if scenario["status"] == AlertStatus.RESOLVED else None,
                    created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
                    detection_timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
                    notification_sent=True,
                    notification_sent_at=datetime.utcnow() - timedelta(hours=random.randint(1, 72))
                )
                db.add(alert)
                alert_count += 1
        
        db.commit()
        print(f"✅ Created {alert_count} diverse alerts")
        print("🎉 Alert seeding complete!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    seed_alerts_only()
