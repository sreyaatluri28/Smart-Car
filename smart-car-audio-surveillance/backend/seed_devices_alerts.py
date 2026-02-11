"""
Seed IOT devices and alerts for existing cars
"""
import sys
import os
from datetime import datetime, timedelta
import random

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from config.database import SessionLocal, engine
from models.car import Car
from models.iot_device import IOTDevice, DeviceType, DeviceStatus
from models.alert import Alert, AlertType, AlertSeverity, AlertStatus
from models.user import User


def seed_devices_and_alerts():
    """Seed IOT devices and alerts for existing cars"""
    db = SessionLocal()
    
    try:
        print("🌱 Seeding IOT devices and alerts...")
        
        # Get all cars
        cars = db.query(Car).all()
        print(f"Found {len(cars)} cars")
        
        # Get service staff user for alert assignment
        staff_user = db.query(User).filter(User.email == "service@smartcar.com").first()
        
        device_count = 0
        alert_count = 0
        
        # Device manufacturers and firmware versions
        manufacturers = ["Bosch", "Sony", "Garmin", "Pioneer", "Kenwood"]
        
        for car in cars:
            # Create 2-3 devices per car
            num_devices = random.randint(2, 3)
            car_devices = []
            
            for i in range(num_devices):
                device = IOTDevice(
                    device_id=f"IOT-{car.vin[-6:]}-{i+1:02d}",
                    device_name=f"{['Audio Sensor', 'Microphone', 'Camera'][i % 3]} - {car.make} {car.model}",
                    device_type=[DeviceType.AUDIO_SENSOR, DeviceType.MICROPHONE, DeviceType.CAMERA][i % 3],
                    car_id=car.id,
                    status=DeviceStatus.ONLINE if car.is_connected and random.random() > 0.2 else DeviceStatus.OFFLINE,
                    is_enabled=True,
                    ip_address=f"192.168.{random.randint(1, 254)}.{random.randint(10, 250)}",
                    mac_address=f"{random.randint(0, 255):02X}:{random.randint(0, 255):02X}:{random.randint(0, 255):02X}:{random.randint(0, 255):02X}:{random.randint(0, 255):02X}:{random.randint(0, 255):02X}",
                    firmware_version=f"{random.randint(1, 3)}.{random.randint(0, 9)}.{random.randint(0, 20)}",
                    last_heartbeat=datetime.utcnow() - timedelta(minutes=random.randint(1, 60)) if car.is_connected else None,
                    configuration={
                        "manufacturer": random.choice(manufacturers),
                        "model": f"SC-{random.randint(100, 999)}",
                        "wifi_enabled": random.random() > 0.3,
                        "wifi_network": f"SmartCar_{car.vin[-4:]}" if random.random() > 0.3 else None,
                        "encryption": "WPA3" if random.random() > 0.5 else "WPA2",
                        "recording_quality": random.choice(["720p", "1080p", "4K"]),
                        "sample_rate": random.choice([16000, 44100, 48000]),
                        "channels": random.choice([1, 2])
                    }
                )
                db.add(device)
                car_devices.append(device)
                device_count += 1
            
            db.flush()  # Flush to get device IDs
            
            # Create 1-3 alerts per car with different scenarios
            if car.is_active:
                num_alerts = random.randint(1, 3)
                
                alert_scenarios = [
                    {
                        "type": AlertType.BREAKING_GLASS,
                        "severity": AlertSeverity.HIGH,
                        "status": random.choice([AlertStatus.NEW, AlertStatus.ACKNOWLEDGED, AlertStatus.IN_PROGRESS]),
                        "desc": f"Breaking glass detected near {car.configuration.get('location', 'Unknown')}",
                        "confidence": round(random.uniform(0.85, 0.98), 2)
                    },
                    {
                        "type": AlertType.COLLISION,
                        "severity": AlertSeverity.CRITICAL,
                        "status": random.choice([AlertStatus.NEW, AlertStatus.IN_PROGRESS, AlertStatus.RESOLVED]),
                        "desc": f"Collision detected at {car.configuration.get('location', 'Unknown')}",
                        "confidence": round(random.uniform(0.90, 0.99), 2)
                    },
                    {
                        "type": AlertType.TIRE_SCREECH,
                        "severity": AlertSeverity.MEDIUM,
                        "status": random.choice([AlertStatus.NEW, AlertStatus.ACKNOWLEDGED]),
                        "desc": f"Tire screech detected around vehicle at {car.configuration.get('location', 'Unknown')}",
                        "confidence": round(random.uniform(0.70, 0.88), 2)
                    },
                    {
                        "type": AlertType.ENGINE_ABNORMALITY,
                        "severity": AlertSeverity.LOW,
                        "status": random.choice([AlertStatus.NEW, AlertStatus.RESOLVED]),
                        "desc": f"Unusual engine sound detected at {car.configuration.get('location', 'Unknown')}",
                        "confidence": round(random.uniform(0.65, 0.82), 2)
                    },
                    {
                        "type": AlertType.EMERGENCY_SIREN,
                        "severity": AlertSeverity.LOW,
                        "status": AlertStatus.RESOLVED,
                        "desc": f"Emergency siren detected nearby at {car.configuration.get('location', 'Unknown')}",
                        "confidence": round(random.uniform(0.80, 0.95), 2)
                    }
                ]
                
                selected_scenarios = random.sample(alert_scenarios, min(num_alerts, len(alert_scenarios)))
                
                for scenario in selected_scenarios:
                    alert = Alert(
                        car_id=car.id,
                        alert_type=scenario["type"],
                        severity=scenario["severity"],
                        status=scenario["status"],
                        title=f"{scenario['type'].replace('_', ' ').title()} Alert",
                        description=f"{scenario['desc']} - Location: {car.configuration.get('location', 'Unknown')}",
                        confidence_score=scenario["confidence"],
                        raw_detection_data={
                            "source": "ML Audio Classification",
                            "model": "YAMNet",
                            "location": car.configuration.get("location", "Unknown"),
                            "device_id": car_devices[0].device_id if car_devices else None
                        },
                        acknowledged_by=staff_user.email if staff_user and scenario["status"] in [AlertStatus.IN_PROGRESS, AlertStatus.ACKNOWLEDGED] else None,
                        acknowledged_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)) if scenario["status"] in [AlertStatus.IN_PROGRESS, AlertStatus.ACKNOWLEDGED] else None,
                        resolved_by=staff_user.email if staff_user and scenario["status"] == AlertStatus.RESOLVED else None,
                        resolved_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)) if scenario["status"] == AlertStatus.RESOLVED else None,
                        created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
                        detection_timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, 72))
                    )
                    db.add(alert)
                    alert_count += 1
        
        db.commit()
        
        print(f"✅ Created {device_count} IOT devices")
        print(f"✅ Created {alert_count} alerts")
        print("\n🎉 Data seeding complete!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding data: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    seed_devices_and_alerts()
