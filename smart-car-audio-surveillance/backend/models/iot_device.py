"""
IOT Device model for managing car-based IOT devices
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from config.database import Base


class DeviceType(str, enum.Enum):
    """Device type enumeration"""
    AUDIO_SENSOR = "audio_sensor"
    CAMERA = "camera"
    MICROPHONE = "microphone"
    GPS = "gps"
    NETWORK = "network"


class DeviceStatus(str, enum.Enum):
    """Device status enumeration"""
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class IOTDevice(Base):
    """IOT Device model"""
    __tablename__ = "iot_devices"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(100), unique=True, index=True, nullable=False)
    device_name = Column(String(255), nullable=False)
    device_type = Column(Enum(DeviceType), nullable=False)
    
    # Car relationship
    car_id = Column(Integer, ForeignKey("cars.id"), nullable=False)
    
    # Device status
    status = Column(Enum(DeviceStatus), default=DeviceStatus.OFFLINE)
    is_enabled = Column(Boolean, default=True)
    
    # Connection info
    ip_address = Column(String(45), nullable=True)  # Supports IPv6
    mac_address = Column(String(17), nullable=True)
    firmware_version = Column(String(50), nullable=True)
    last_heartbeat = Column(DateTime, nullable=True)
    
    # Configuration
    configuration = Column(JSON, nullable=True)  # Flexible configuration storage
    
    # Location in car
    location_description = Column(String(255), nullable=True)  # e.g., "Front dashboard", "Rear window"
    
    # Metadata
    manufacturer = Column(String(100), nullable=True)
    model_number = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    installed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    car = relationship("Car", back_populates="devices")
    
    def __repr__(self):
        return f"<IOTDevice {self.device_name} ({self.device_type}) - {self.status}>"
