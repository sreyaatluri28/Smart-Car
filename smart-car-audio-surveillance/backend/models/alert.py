"""
Alert model for managing car-based alerts and notifications
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Text, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from config.database import Base


class AlertType(str, enum.Enum):
    """Alert type enumeration"""
    # Safety & Emergency
    COLLISION = "collision"
    TIRE_SCREECH = "tire_screech"
    EMERGENCY_SIREN = "emergency_siren"
    BREAKING_GLASS = "breaking_glass"
    
    # Vehicle Health
    ENGINE_ABNORMALITY = "engine_abnormality"
    BRAKE_ISSUE = "brake_issue"
    SUSPENSION_PROBLEM = "suspension_problem"
    
    # Passenger Alerts
    DISTRESS_CALL = "distress_call"
    CHILD_CRYING = "child_crying"
    AGGRESSIVE_BEHAVIOR = "aggressive_behavior"
    MEDICAL_EMERGENCY = "medical_emergency"
    
    # Animal Detection
    ANIMAL_DISTRESS = "animal_distress"
    ANIMAL_IN_VEHICLE = "animal_in_vehicle"
    
    # Environmental
    SEVERE_WEATHER = "severe_weather"
    ROAD_HAZARD = "road_hazard"
    
    # System
    DEVICE_MALFUNCTION = "device_malfunction"
    CONNECTIVITY_ISSUE = "connectivity_issue"


class AlertSeverity(str, enum.Enum):
    """Alert severity enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, enum.Enum):
    """Alert status enumeration"""
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class Alert(Base):
    """Alert model"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Car relationship
    car_id = Column(Integer, ForeignKey("cars.id"), nullable=False)
    
    # Alert details
    alert_type = Column(Enum(AlertType), nullable=False)
    severity = Column(Enum(AlertSeverity), nullable=False)
    status = Column(Enum(AlertStatus), default=AlertStatus.NEW)
    
    # Detection information
    confidence_score = Column(Float, nullable=True)  # ML model confidence (0-1)
    audio_file_url = Column(String(500), nullable=True)
    detection_timestamp = Column(DateTime, nullable=False)
    
    # Location data
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location_address = Column(String(500), nullable=True)
    
    # Alert content
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # ML Detection details
    ml_model_version = Column(String(50), nullable=True)
    raw_detection_data = Column(JSON, nullable=True)
    
    # Notification tracking
    notification_sent = Column(Boolean, default=False)
    notification_sent_at = Column(DateTime, nullable=True)
    notification_methods = Column(JSON, nullable=True)  # ["email", "sms", "push"]
    
    # Resolution tracking
    acknowledged_by = Column(String(255), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(255), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    car = relationship("Car", back_populates="alerts")
    
    def __repr__(self):
        return f"<Alert {self.alert_type} - {self.severity} ({self.status})>"


class AlertSubscription(Base):
    """Alert subscription model for user preferences"""
    __tablename__ = "alert_subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # User relationship
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Subscription preferences
    alert_type = Column(Enum(AlertType), nullable=False)
    min_severity = Column(Enum(AlertSeverity), default=AlertSeverity.MEDIUM)
    
    # Notification channels
    email_enabled = Column(Boolean, default=True)
    sms_enabled = Column(Boolean, default=False)
    push_enabled = Column(Boolean, default=True)
    
    # Schedule (optional - for non-critical alerts)
    quiet_hours_start = Column(Integer, nullable=True)  # Hour (0-23)
    quiet_hours_end = Column(Integer, nullable=True)    # Hour (0-23)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="alert_subscriptions")
    
    def __repr__(self):
        return f"<AlertSubscription {self.alert_type} - User {self.user_id}>"
