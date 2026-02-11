"""
Smart Car model
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base


class Car(Base):
    """Smart car model"""
    __tablename__ = "cars"
    
    id = Column(Integer, primary_key=True, index=True)
    vin = Column(String(17), unique=True, index=True, nullable=False)  # Vehicle Identification Number
    make = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    license_plate = Column(String(20))
    color = Column(String(50))
    
    # Owner relationship
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Nullable - car can be unassigned
    
    # Car status
    is_active = Column(Boolean, default=True)
    is_connected = Column(Boolean, default=False)
    last_connection = Column(DateTime, nullable=True)
    
    # Location data
    last_latitude = Column(Float, nullable=True)
    last_longitude = Column(Float, nullable=True)
    last_location_update = Column(DateTime, nullable=True)
    
    # Subscription & Service
    subscription_plan = Column(String(50), default="basic")
    subscription_start = Column(DateTime, default=datetime.utcnow)
    subscription_end = Column(DateTime, nullable=True)
    
    # Configuration (flexible JSON storage for subscriptions, settings, location, etc.)
    configuration = Column(JSON, nullable=True)
    
    # Metadata
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="cars")
    devices = relationship("IOTDevice", back_populates="car", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="car", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Car {self.make} {self.model} ({self.vin})>"
