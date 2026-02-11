"""IOT Devices endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from config.database import get_db
from models.user import User
from models.iot_device import IOTDevice, DeviceType, DeviceStatus
from models.car import Car
from auth.dependencies import allow_iot_team, allow_all

router = APIRouter()

class DeviceCreate(BaseModel):
    device_id: str
    device_name: str
    device_type: DeviceType
    car_id: int
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    firmware_version: Optional[str] = None
    location_description: Optional[str] = None
    configuration: Optional[dict] = None

class DeviceUpdate(BaseModel):
    device_name: Optional[str] = None
    status: Optional[DeviceStatus] = None
    is_enabled: Optional[bool] = None
    ip_address: Optional[str] = None
    configuration: Optional[dict] = None

class DeviceResponse(BaseModel):
    id: int
    device_id: str
    device_name: str
    device_type: DeviceType
    car_id: int
    status: DeviceStatus
    is_enabled: bool
    ip_address: Optional[str]
    last_heartbeat: Optional[datetime]
    created_at: datetime
    class Config:
        from_attributes = True

@router.get("/", response_model=List[DeviceResponse])
def get_devices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    devices = db.query(IOTDevice).offset(skip).limit(limit).all()
    return devices

@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(device_data: DeviceCreate, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    if db.query(IOTDevice).filter(IOTDevice.device_id == device_data.device_id).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Device ID already exists")
    device = IOTDevice(**device_data.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device

@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device

@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(device_id: int, device_data: DeviceUpdate, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    for field, value in device_data.model_dump(exclude_unset=True).items():
        setattr(device, field, value)
    db.commit()
    db.refresh(device)
    return device

@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    db.delete(device)
    db.commit()
    return None

@router.post("/{device_id}/connect")
def connect_device(device_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    device.status = DeviceStatus.ONLINE
    device.last_heartbeat = datetime.utcnow()
    db.commit()
    return {"message": "Device connected successfully", "device_id": device.id, "status": device.status}

@router.post("/{device_id}/disconnect")
def disconnect_device(device_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    device.status = DeviceStatus.OFFLINE
    db.commit()
    return {"message": "Device disconnected successfully", "device_id": device.id, "status": device.status}

class WiFiConfigUpdate(BaseModel):
    ssid: str
    password: str
    security_type: Optional[str] = "WPA2"
    auto_connect: Optional[bool] = True

@router.post("/{device_id}/wifi/configure")
def configure_device_wifi(device_id: int, wifi_config: WiFiConfigUpdate, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    """Configure Wi-Fi network connectivity for IOT device"""
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    
    # Update device configuration with Wi-Fi settings
    if device.configuration is None:
        device.configuration = {}
    
    device.configuration["wifi"] = {
        "ssid": wifi_config.ssid,
        "password": "***HIDDEN***",  # Don't store plain password
        "security_type": wifi_config.security_type,
        "auto_connect": wifi_config.auto_connect,
        "configured_at": datetime.utcnow().isoformat()
    }
    
    db.commit()
    db.refresh(device)
    return {"message": "Wi-Fi configured successfully", "device_id": device.id, "wifi": device.configuration["wifi"]}

@router.get("/{device_id}/wifi/status")
def get_wifi_status(device_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    """Get Wi-Fi network connectivity status for device"""
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    
    wifi_config = device.configuration.get("wifi") if device.configuration else None
    return {
        "device_id": device.id,
        "device_name": device.device_name,
        "status": device.status,
        "wifi_configured": wifi_config is not None,
        "wifi_ssid": wifi_config.get("ssid") if wifi_config else None,
        "auto_connect": wifi_config.get("auto_connect") if wifi_config else None
    }

class DeviceControlCommand(BaseModel):
    command: str  # start_recording, stop_recording, reboot, update_firmware, etc.
    parameters: Optional[dict] = None

@router.post("/{device_id}/control")
def control_device(device_id: int, command: DeviceControlCommand, db: Session = Depends(get_db), current_user: User = Depends(allow_iot_team)):
    """Send control command to IOT device"""
    device = db.query(IOTDevice).filter(IOTDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    
    if device.status != DeviceStatus.ONLINE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Device is not online")
    
    # Store command in configuration for IOT service to process
    if device.configuration is None:
        device.configuration = {}
    
    if "pending_commands" not in device.configuration:
        device.configuration["pending_commands"] = []
    
    device.configuration["pending_commands"].append({
        "command": command.command,
        "parameters": command.parameters,
        "issued_at": datetime.utcnow().isoformat(),
        "issued_by": current_user.username
    })
    
    db.commit()
    return {"message": f"Command '{command.command}' sent to device", "device_id": device.id}

@router.get("/car/{car_id}/devices")
def get_car_devices(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(allow_all)):
    """Get all IOT devices for a specific car"""
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    
    devices = db.query(IOTDevice).filter(IOTDevice.car_id == car_id).all()
    return devices
