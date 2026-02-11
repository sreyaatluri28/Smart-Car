"""
Smart Cars endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

from config.database import get_db
from models.user import User
from models.car import Car
from auth.dependencies import allow_car_owner, allow_service_staff, allow_all

router = APIRouter()


# Pydantic schemas
class CarCreate(BaseModel):
    vin: str
    make: str
    model: str
    year: int
    license_plate: Optional[str] = None
    color: Optional[str] = None
    subscription_plan: str = "basic"
    notes: Optional[str] = None


class CarUpdate(BaseModel):
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    license_plate: Optional[str] = None
    color: Optional[str] = None
    owner_id: Optional[int] = None
    subscription_plan: Optional[str] = None
    is_active: Optional[bool] = None
    is_connected: Optional[bool] = None
    configuration: Optional[dict] = None
    notes: Optional[str] = None


class CarResponse(BaseModel):
    id: int
    vin: str
    make: str
    model: str
    year: int
    license_plate: Optional[str]
    color: Optional[str]
    owner_id: Optional[int]  # Can be null for unassigned cars
    is_active: bool
    is_connected: bool
    last_connection: Optional[datetime]
    subscription_plan: str
    configuration: Optional[dict] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[CarResponse])
def get_cars(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_all)
):
    """Get all cars (filtered by user role)"""
    query = db.query(Car)
    
    # Filter by owner for car owners
    if current_user.role.value == "car_owner":
        query = query.filter(Car.owner_id == current_user.id)
    
    cars = query.offset(skip).limit(limit).all()
    return cars


@router.post("/", response_model=CarResponse, status_code=status.HTTP_201_CREATED)
def create_car(
    car_data: CarCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_car_owner)
):
    """Create a new car"""
    # Check if VIN already exists
    if db.query(Car).filter(Car.vin == car_data.vin).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Car with this VIN already exists"
        )
    
    # Create car
    car = Car(
        **car_data.model_dump(),
        owner_id=current_user.id
    )
    
    db.add(car)
    db.commit()
    db.refresh(car)
    
    return car


@router.get("/{car_id}", response_model=CarResponse)
def get_car(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_all)
):
    """Get car by ID"""
    car = db.query(Car).filter(Car.id == car_id).first()
    
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership for car owners
    if current_user.role.value == "car_owner" and car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this car"
        )
    
    return car


@router.put("/{car_id}", response_model=CarResponse)
def update_car(
    car_id: int,
    car_data: CarUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_car_owner)
):
    """Update car information"""
    car = db.query(Car).filter(Car.id == car_id).first()
    
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership
    if current_user.role.value == "car_owner" and car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this car"
        )
    
    # Update fields
    for field, value in car_data.model_dump(exclude_unset=True).items():
        setattr(car, field, value)
    
    db.commit()
    db.refresh(car)
    
    return car


@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_car(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_car_owner)
):
    """Delete a car"""
    car = db.query(Car).filter(Car.id == car_id).first()
    
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership
    if current_user.role.value == "car_owner" and car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this car"
        )
    
    db.delete(car)
    db.commit()
    
    return None


@router.get("/{car_id}/status")
def get_car_status(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_all)
):
    """Get car connection and device status"""
    car = db.query(Car).filter(Car.id == car_id).first()
    
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership for car owners
    if current_user.role.value == "car_owner" and car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this car"
        )
    
    # Get device count and status
    device_count = len(car.devices)
    online_devices = sum(1 for d in car.devices if d.status.value == "online")
    
    return {
        "car_id": car.id,
        "is_connected": car.is_connected,
        "last_connection": car.last_connection,
        "device_count": device_count,
        "online_devices": online_devices,
        "alerts_today": len([a for a in car.alerts if a.created_at.date() == datetime.utcnow().date()]),
    }


# Car Owner Subscription Services
class ServiceSubscriptionRequest(BaseModel):
    car_id: int
    service_type: str  # surveillance, audio_monitoring, alert_notifications, etc.
    plan: str  # basic, standard, premium
    auto_renew: Optional[bool] = True

@router.post("/services/subscribe")
def subscribe_to_service(
    subscription: ServiceSubscriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_car_owner)
):
    """Car owners can subscribe to surveillance intelligence services"""
    car = db.query(Car).filter(Car.id == subscription.car_id).first()
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership
    if car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to configure this car"
        )
    
    # Update car configuration with service subscription
    if car.configuration is None:
        car.configuration = {}
    
    if "subscriptions" not in car.configuration:
        car.configuration["subscriptions"] = []
    
    car.configuration["subscriptions"].append({
        "service_type": subscription.service_type,
        "plan": subscription.plan,
        "auto_renew": subscription.auto_renew,
        "subscribed_at": datetime.utcnow().isoformat(),
        "status": "active"
    })
    
    db.commit()
    db.refresh(car)
    
    return {
        "message": f"Successfully subscribed to {subscription.service_type} service",
        "car_id": car.id,
        "subscription": car.configuration["subscriptions"][-1]
    }

@router.get("/{car_id}/services")
def get_car_services(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_car_owner)
):
    """Get all subscribed services for a car"""
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership
    if car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this car"
        )
    
    subscriptions = car.configuration.get("subscriptions", []) if car.configuration else []
    
    return {
        "car_id": car.id,
        "vin": car.vin,
        "subscriptions": subscriptions,
        "total_services": len(subscriptions)
    }

class CarConfigurationUpdate(BaseModel):
    surveillance_enabled: Optional[bool] = None
    audio_monitoring_enabled: Optional[bool] = None
    alert_notifications_enabled: Optional[bool] = None
    recording_quality: Optional[str] = None  # low, medium, high, ultra
    storage_retention_days: Optional[int] = None

@router.put("/{car_id}/configure")
def configure_car_services(
    car_id: int,
    config: CarConfigurationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(allow_car_owner)
):
    """Car owners can configure surveillance service settings"""
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found"
        )
    
    # Check ownership
    if car.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to configure this car"
        )
    
    # Update car configuration
    if car.configuration is None:
        car.configuration = {}
    
    if "service_settings" not in car.configuration:
        car.configuration["service_settings"] = {}
    
    # Update only provided settings
    for field, value in config.model_dump(exclude_unset=True).items():
        car.configuration["service_settings"][field] = value
    
    car.configuration["service_settings"]["last_updated"] = datetime.utcnow().isoformat()
    
    db.commit()
    db.refresh(car)
    
    return {
        "message": "Car service configuration updated successfully",
        "car_id": car.id,
        "settings": car.configuration["service_settings"]
    }
