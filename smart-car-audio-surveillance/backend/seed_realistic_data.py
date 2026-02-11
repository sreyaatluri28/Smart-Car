"""
Seed realistic car data with 21+ vehicles
Run this script to populate the database with diverse, creative car data
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from config.database import SessionLocal, engine, Base
from models.user import User, UserRole
from models.car import Car
from models.iot_device import IOTDevice, DeviceType, DeviceStatus
from models.alert import Alert, AlertSeverity, AlertStatus
from auth.utils import get_password_hash
from datetime import datetime, timedelta
import random

# Create tables
Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    
    try:
        print("🌱 Seeding realistic data...")
        
        # Create users with different roles
        users = []
        
        # Admin
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                email="admin@smartcar.com",
                username="admin",
                full_name="System Administrator",
                phone="+1-555-0100",
                hashed_password=get_password_hash("admin123"),
                role=UserRole.ADMIN,
                is_active=True,
                is_verified=True
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
        users.append(admin)
        
        # Car Owners (5 different owners)
        car_owners = []
        owner_data = [
            ("john.smith@email.com", "john_smith", "John Smith", "+1-555-0101"),
            ("sarah.johnson@email.com", "sarah_johnson", "Sarah Johnson", "+1-555-0102"),
            ("michael.chen@email.com", "michael_chen", "Michael Chen", "+1-555-0103"),
            ("emily.davis@email.com", "emily_davis", "Emily Davis", "+1-555-0104"),
            ("robert.garcia@email.com", "robert_garcia", "Robert Garcia", "+1-555-0105"),
        ]
        
        for email, username, full_name, phone in owner_data:
            owner = db.query(User).filter(User.username == username).first()
            if not owner:
                owner = User(
                    email=email,
                    username=username,
                    full_name=full_name,
                    phone=phone,
                    hashed_password=get_password_hash("password123"),
                    role=UserRole.CAR_OWNER,
                    is_active=True,
                    is_verified=True
                )
                db.add(owner)
                db.commit()
                db.refresh(owner)
            car_owners.append(owner)
            users.append(owner)
        
        # IOT Team
        iot_user = db.query(User).filter(User.username == "iot_tech").first()
        if not iot_user:
            iot_user = User(
                email="iot@smartcar.com",
                username="iot_tech",
                full_name="IOT Technician",
                phone="+1-555-0200",
                hashed_password=get_password_hash("iot123"),
                role=UserRole.IOT_TEAM,
                is_active=True,
                is_verified=True
            )
            db.add(iot_user)
            db.commit()
            db.refresh(iot_user)
        users.append(iot_user)
        
        # Service Staff
        staff_user = db.query(User).filter(User.username == "service_staff").first()
        if not staff_user:
            staff_user = User(
                email="staff@smartcar.com",
                username="service_staff",
                full_name="Service Staff Member",
                phone="+1-555-0300",
                hashed_password=get_password_hash("staff123"),
                role=UserRole.SERVICE_STAFF,
                is_active=True,
                is_verified=True
            )
            db.add(staff_user)
            db.commit()
            db.refresh(staff_user)
        users.append(staff_user)
        
        print(f"✅ Created {len(users)} users")
        
        # Create 21+ diverse cars with realistic attributes
        car_data = [
            # Tesla Fleet (4 cars)
            {"vin": "5YJ3E1EA1KF000001", "make": "Tesla", "model": "Model 3", "year": 2023, "color": "Pearl White", 
             "license": "TSLA-001", "active": True, "connected": True, "location": "San Francisco, CA", "mileage": 12500,
             "subscription": "premium", "owner_idx": 0},
            {"vin": "5YJ3E1EA2KF000002", "make": "Tesla", "model": "Model S", "year": 2024, "color": "Deep Blue", 
             "license": "TSLA-002", "active": True, "connected": True, "location": "Los Angeles, CA", "mileage": 8200,
             "subscription": "premium", "owner_idx": 0},
            {"vin": "5YJ3E1EA3KF000003", "make": "Tesla", "model": "Model X", "year": 2023, "color": "Solid Black", 
             "license": "TSLA-003", "active": True, "connected": False, "location": "Seattle, WA", "mileage": 15600,
             "subscription": "standard", "owner_idx": 1},
            {"vin": "5YJ3E1EA4KF000004", "make": "Tesla", "model": "Model Y", "year": 2024, "color": "Midnight Silver", 
             "license": "TSLA-004", "active": False, "connected": False, "location": "Portland, OR", "mileage": 45000,
             "subscription": "basic", "owner_idx": 1},
            
            # Toyota Fleet (4 cars)
            {"vin": "4T1B11HK5KU000001", "make": "Toyota", "model": "Camry", "year": 2022, "color": "Silver Sky", 
             "license": "TOY-101", "active": True, "connected": True, "location": "Houston, TX", "mileage": 28000,
             "subscription": "standard", "owner_idx": 2},
            {"vin": "4T1B11HK6KU000002", "make": "Toyota", "model": "RAV4", "year": 2023, "color": "Magnetic Gray", 
             "license": "TOY-102", "active": True, "connected": False, "location": "Austin, TX", "mileage": 18500,
             "subscription": "premium", "owner_idx": 2},
            {"vin": "4T1B11HK7KU000003", "make": "Toyota", "model": "Highlander", "year": 2024, "color": "Blueprint", 
             "license": "TOY-103", "active": True, "connected": True, "location": "Dallas, TX", "mileage": 9200,
             "subscription": "premium", "owner_idx": 3},
            {"vin": "4T1B11HK8KU000004", "make": "Toyota", "model": "Prius", "year": 2021, "color": "Hypersonic Red", 
             "license": "TOY-104", "active": False, "connected": False, "location": "San Antonio, TX", "mileage": 52000,
             "subscription": None, "owner_idx": 3},
            
            # Honda Fleet (3 cars)
            {"vin": "1HGBH41JXMN000001", "make": "Honda", "model": "Civic", "year": 2024, "color": "Sonic Gray Pearl", 
             "license": "HND-201", "active": True, "connected": True, "location": "Miami, FL", "mileage": 6500,
             "subscription": "standard", "owner_idx": 3},
            {"vin": "1HGBH41JXMN000002", "make": "Honda", "model": "Accord", "year": 2023, "color": "Radiant Red", 
             "license": "HND-202", "active": True, "connected": False, "location": "Orlando, FL", "mileage": 19800,
             "subscription": "premium", "owner_idx": 4},
            {"vin": "1HGBH41JXMN000003", "make": "Honda", "model": "CR-V", "year": 2024, "color": "Platinum White", 
             "license": "HND-203", "active": True, "connected": True, "location": "Tampa, FL", "mileage": 11200,
             "subscription": "premium", "owner_idx": 4},
            
            # Ford Fleet (3 cars)
            {"vin": "1FA6P8CF9L5000001", "make": "Ford", "model": "Mustang Mach-E", "year": 2024, "color": "Grabber Blue", 
             "license": "FRD-301", "active": True, "connected": True, "location": "Chicago, IL", "mileage": 7800,
             "subscription": "premium", "owner_idx": 4},
            {"vin": "1FA6P8CF9L5000002", "make": "Ford", "model": "F-150 Lightning", "year": 2023, "color": "Atlas Blue", 
             "license": "FRD-302", "active": True, "connected": False, "location": "Detroit, MI", "mileage": 22000,
             "subscription": "standard", "owner_idx": 0},
            {"vin": "1FA6P8CF9L5000003", "make": "Ford", "model": "Explorer", "year": 2022, "color": "Carbonized Gray", 
             "license": "FRD-303", "active": False, "connected": False, "location": "Columbus, OH", "mileage": 38500,
             "subscription": None, "owner_idx": 1},
            
            # BMW Fleet (3 cars)
            {"vin": "WBA8E9G51LNU00001", "make": "BMW", "model": "iX", "year": 2024, "color": "Sophisto Grey", 
             "license": "BMW-401", "active": True, "connected": True, "location": "New York, NY", "mileage": 5200,
             "subscription": "premium", "owner_idx": 1},
            {"vin": "WBA8E9G52LNU00002", "make": "BMW", "model": "i4", "year": 2023, "color": "Portimao Blue", 
             "license": "BMW-402", "active": True, "connected": True, "location": "Boston, MA", "mileage": 14800,
             "subscription": "premium", "owner_idx": 2},
            {"vin": "WBA8E9G53LNU00003", "make": "BMW", "model": "330i", "year": 2024, "color": "Alpine White", 
             "license": "BMW-403", "active": True, "connected": False, "location": "Philadelphia, PA", "mileage": 9600,
             "subscription": "standard", "owner_idx": 2},
            
            # Audi Fleet (2 cars)
            {"vin": "WAUZZZ4G9DN000001", "make": "Audi", "model": "e-tron GT", "year": 2024, "color": "Daytona Gray", 
             "license": "AUD-501", "active": True, "connected": True, "location": "Denver, CO", "mileage": 6800,
             "subscription": "premium", "owner_idx": 3},
            {"vin": "WAUZZZ4G9DN000002", "make": "Audi", "model": "Q4 e-tron", "year": 2023, "color": "Navarra Blue", 
             "license": "AUD-502", "active": True, "connected": False, "location": "Boulder, CO", "mileage": 16200,
             "subscription": "standard", "owner_idx": 3},
            
            # Mercedes Fleet (2 cars)
            {"vin": "WDDWJ8EB5KF000001", "make": "Mercedes-Benz", "model": "EQS", "year": 2024, "color": "Obsidian Black", 
             "license": "MBZ-601", "active": True, "connected": True, "location": "Las Vegas, NV", "mileage": 4500,
             "subscription": "premium", "owner_idx": 4},
            {"vin": "WDDWJ8EB6KF000002", "make": "Mercedes-Benz", "model": "EQE", "year": 2024, "color": "High Tech Silver", 
             "license": "MBZ-602", "active": True, "connected": True, "location": "Phoenix, AZ", "mileage": 8900,
             "subscription": "premium", "owner_idx": 4},
            
            # Chevrolet (1 car)
            {"vin": "1G1ZD5ST0MF000001", "make": "Chevrolet", "model": "Bolt EUV", "year": 2023, "color": "Bright Blue", 
             "license": "CHV-701", "active": True, "connected": False, "location": "Atlanta, GA", "mileage": 21500,
             "subscription": "basic", "owner_idx": 0},
        ]
        
        cars = []
        for idx, car_info in enumerate(car_data):
            existing_car = db.query(Car).filter(Car.vin == car_info["vin"]).first()
            if existing_car:
                continue
            
            owner = car_owners[car_info["owner_idx"]]
            
            # Create configuration with subscription and settings
            configuration = {
                "location": car_info["location"],
                "mileage": car_info["mileage"],
                "service_settings": {
                    "surveillance_enabled": True,
                    "audio_monitoring_enabled": True if car_info["subscription"] in ["standard", "premium"] else False,
                    "alert_notifications_enabled": True,
                    "recording_quality": "high" if car_info["subscription"] == "premium" else "medium",
                    "storage_retention_days": 30 if car_info["subscription"] == "premium" else 14,
                    "last_updated": datetime.utcnow().isoformat()
                }
            }
            
            # Add subscription info if exists
            if car_info["subscription"]:
                configuration["subscriptions"] = [{
                    "service_type": "audio_monitoring",
                    "plan": car_info["subscription"],
                    "auto_renew": True,
                    "subscribed_at": (datetime.utcnow() - timedelta(days=random.randint(10, 180))).isoformat(),
                    "status": "active"
                }]
            
            car = Car(
                vin=car_info["vin"],
                make=car_info["make"],
                model=car_info["model"],
                year=car_info["year"],
                color=car_info["color"],
                license_plate=car_info["license"],
                owner_id=None,  # No owner assigned - admin will assign later
                is_active=car_info["active"],
                is_connected=car_info["connected"],
                last_connection=datetime.utcnow() - timedelta(hours=random.randint(1, 48)) if car_info["connected"] else None,
                configuration=configuration
            )
            db.add(car)
            cars.append(car)
        
        db.commit()
        print(f"✅ Created {len(cars)} diverse cars with realistic attributes")
        
        # Create IOT devices for connected cars (2-4 devices per car)
        device_configs = [
            {"type": DeviceType.MICROPHONE, "name": "Dashboard Microphone", "location": "Front dashboard"},
            {"type": DeviceType.MICROPHONE, "name": "Rear Cabin Microphone", "location": "Rear ceiling"},
            {"type": DeviceType.CAMERA, "name": "Front Camera", "location": "Windshield mount"},
            {"type": DeviceType.CAMERA, "name": "Rear Camera", "location": "Rear window"},
            {"type": DeviceType.GPS, "name": "GPS Tracker", "location": "OBD-II port"},
            {"type": DeviceType.AUDIO_SENSOR, "name": "Engine Audio Sensor", "location": "Engine bay"},
        ]
        
        devices = []
        device_counter = 1
        
        for car in cars[:15]:  # Add devices to first 15 cars
            num_devices = random.randint(2, 4)
            selected_configs = random.sample(device_configs, num_devices)
            
            for config in selected_configs:
                # Determine device status based on car connection
                if car.is_connected:
                    status = random.choice([DeviceStatus.ONLINE, DeviceStatus.ONLINE, DeviceStatus.ONLINE, DeviceStatus.ERROR])
                else:
                    status = DeviceStatus.OFFLINE
                
                # Create Wi-Fi configuration for some devices
                device_configuration = {
                    "sample_rate": 16000 if config["type"] in [DeviceType.MICROPHONE, DeviceType.AUDIO_SENSOR] else None,
                    "resolution": "1080p" if config["type"] == DeviceType.CAMERA else None,
                    "update_interval": 10 if config["type"] == DeviceType.GPS else None,
                }
                
                # Add Wi-Fi config for 70% of devices
                if random.random() > 0.3:
                    device_configuration["wifi"] = {
                        "ssid": f"{car.make}-{car.model}-WiFi",
                        "password": "***HIDDEN***",
                        "security_type": random.choice(["WPA2", "WPA3"]),
                        "auto_connect": True,
                        "configured_at": (datetime.utcnow() - timedelta(days=random.randint(5, 90))).isoformat(),
                        "signal_strength": random.randint(60, 100) if status == DeviceStatus.ONLINE else 0
                    }
                
                device = IOTDevice(
                    device_id=f"IOT-{car.make[:3].upper()}-{device_counter:04d}",
                    device_name=config["name"],
                    device_type=config["type"],
                    car_id=car.id,
                    status=status,
                    is_enabled=True if random.random() > 0.1 else False,
                    ip_address=f"192.168.{random.randint(1, 254)}.{random.randint(1, 254)}" if status == DeviceStatus.ONLINE else None,
                    mac_address=f"00:1B:44:11:3A:{device_counter:02X}",
                    firmware_version=f"v{random.randint(1, 3)}.{random.randint(0, 9)}.{random.randint(0, 9)}",
                    last_heartbeat=datetime.utcnow() - timedelta(minutes=random.randint(1, 60)) if status == DeviceStatus.ONLINE else None,
                    configuration=device_configuration,
                    location_description=config["location"],
                    manufacturer=random.choice(["Bosch", "Sony", "Garmin", "Pioneer", "Kenwood"]),
                    model_number=f"MDL-{random.randint(1000, 9999)}",
                    serial_number=f"SN{random.randint(100000, 999999)}",
                    installed_at=datetime.utcnow() - timedelta(days=random.randint(30, 365))
                )
                db.add(device)
                devices.append(device)
                device_counter += 1
        
        db.commit()
        print(f"✅ Created {len(devices)} IOT devices with Wi-Fi configurations")
        
        # Create diverse alerts with different severities and statuses
        alert_scenarios = [
            {"type": "COLLISION", "severity": AlertSeverity.CRITICAL, "status": AlertStatus.RESOLVED, "desc": "Minor collision detected in parking lot", "confidence": 0.94},
            {"type": "GLASS_BREAK", "severity": AlertSeverity.CRITICAL, "status": AlertStatus.NEW, "desc": "Window break detected", "confidence": 0.89},
            {"type": "SIREN", "severity": AlertSeverity.HIGH, "status": AlertStatus.ACKNOWLEDGED, "desc": "Emergency vehicle siren nearby", "confidence": 0.96},
            {"type": "HUMAN_DISTRESS", "severity": AlertSeverity.CRITICAL, "status": AlertStatus.IN_PROGRESS, "desc": "Distress call detected in vehicle", "confidence": 0.88},
            {"type": "GUNSHOT", "severity": AlertSeverity.CRITICAL, "status": AlertStatus.NEW, "desc": "Possible gunshot detected nearby", "confidence": 0.82},
            {"type": "ALARM", "severity": AlertSeverity.HIGH, "status": AlertStatus.RESOLVED, "desc": "Car alarm triggered", "confidence": 0.92},
            {"type": "HORN", "severity": AlertSeverity.MEDIUM, "status": AlertStatus.RESOLVED, "desc": "Horn used in traffic", "confidence": 0.97},
            {"type": "DOG_BARK", "severity": AlertSeverity.LOW, "status": AlertStatus.FALSE_POSITIVE, "desc": "Dog barking detected", "confidence": 0.78},
            {"type": "ENGINE_ISSUE", "severity": AlertSeverity.MEDIUM, "status": AlertStatus.IN_PROGRESS, "desc": "Unusual engine noise detected", "confidence": 0.85},
            {"type": "ACCELERATION", "severity": AlertSeverity.MEDIUM, "status": AlertStatus.RESOLVED, "desc": "Sudden acceleration detected", "confidence": 0.91},
            {"type": "BRAKING", "severity": AlertSeverity.MEDIUM, "status": AlertStatus.RESOLVED, "desc": "Hard braking event", "confidence": 0.93},
            {"type": "TIRES_SCREECH", "severity": AlertSeverity.HIGH, "status": AlertStatus.ACKNOWLEDGED, "desc": "Tire screeching detected", "confidence": 0.87},
            {"type": "METAL_IMPACT", "severity": AlertSeverity.HIGH, "status": AlertStatus.NEW, "desc": "Metal impact sound detected", "confidence": 0.90},
        ]
        
        # Don't create any alerts - they should only be created when admin uploads audio
        alerts = []
        print(f"✅ Skipped alert creation - alerts will be created from audio uploads")
        
        print(f"\n🎉 Data seeding complete!")
        print(f"📊 Summary:")
        print(f"   - Users: {len(users)} (1 admin, 5 car owners, 1 IOT team, 1 service staff)")
        print(f"   - Cars: {len(cars)} with diverse makes, models, colors (unassigned)")
        print(f"   - IOT Devices: {len(devices)} with Wi-Fi configurations")
        print(f"   - Alerts: 0 (will be created from audio uploads)")
        print(f"\n🔑 Login credentials:")
        print(f"   Admin: admin / admin123")
        print(f"   Car Owner: sarah_johnson / password123")
        print(f"   IOT Team: iot_tech / iot123")
        print(f"   Service Staff: service_staff / staff123")
        
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
