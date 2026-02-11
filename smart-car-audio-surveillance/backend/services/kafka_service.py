"""
Kafka producer and consumer utilities for real-time event streaming
"""
import json
import asyncio
from typing import Dict, Any, Callable
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from loguru import logger
import os

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
AUDIO_ALERTS_TOPIC = "audio-alerts"


class KafkaProducerClient:
    """Async Kafka producer for sending events"""
    
    def __init__(self):
        self.producer = None
        self.bootstrap_servers = KAFKA_BOOTSTRAP_SERVERS
    
    async def start(self):
        """Initialize and start the producer"""
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                compression_type="gzip"
            )
            await self.producer.start()
            logger.info(f"Kafka producer started: {self.bootstrap_servers}")
        except Exception as e:
            logger.error(f"Failed to start Kafka producer: {e}")
            raise
    
    async def stop(self):
        """Stop the producer"""
        if self.producer:
            await self.producer.stop()
            logger.info("Kafka producer stopped")
    
    async def send_audio_alert(self, event_data: Dict[str, Any]):
        """Send audio alert event to Kafka"""
        try:
            if not self.producer:
                await self.start()
            
            await self.producer.send_and_wait(
                AUDIO_ALERTS_TOPIC,
                value=event_data
            )
            logger.info(f"Sent audio alert event: car_id={event_data.get('car_id')}, alert_type={event_data.get('alert_type')}")
        except Exception as e:
            logger.error(f"Failed to send Kafka message: {e}")
            raise


class KafkaConsumerClient:
    """Async Kafka consumer for processing events"""
    
    def __init__(self, topic: str, group_id: str, message_handler: Callable):
        self.topic = topic
        self.group_id = group_id
        self.message_handler = message_handler
        self.consumer = None
        self.bootstrap_servers = KAFKA_BOOTSTRAP_SERVERS
        self.running = False
    
    async def start(self):
        """Initialize and start consuming messages"""
        try:
            self.consumer = AIOKafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers,
                group_id=self.group_id,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='latest',
                enable_auto_commit=True
            )
            await self.consumer.start()
            self.running = True
            logger.info(f"Kafka consumer started: topic={self.topic}, group={self.group_id}")
            
            # Start consuming
            await self.consume()
        except Exception as e:
            logger.error(f"Failed to start Kafka consumer: {e}")
            raise
    
    async def stop(self):
        """Stop the consumer"""
        self.running = False
        if self.consumer:
            await self.consumer.stop()
            logger.info("Kafka consumer stopped")
    
    async def consume(self):
        """Consume messages and process them"""
        try:
            async for message in self.consumer:
                if not self.running:
                    break
                
                try:
                    # Process the message using the provided handler
                    await self.message_handler(message.value)
                except Exception as e:
                    logger.error(f"Error processing Kafka message: {e}")
        except Exception as e:
            logger.error(f"Error in Kafka consumer loop: {e}")


# Global producer instance
_producer: KafkaProducerClient = None


async def get_kafka_producer() -> KafkaProducerClient:
    """Get or create Kafka producer instance"""
    global _producer
    if _producer is None:
        _producer = KafkaProducerClient()
        await _producer.start()
    return _producer


async def send_audio_alert_event(
    car_id: int,
    alert_id: int,
    alert_type: str,
    severity: str,
    confidence: float,
    sounds_detected: list,
    latitude: float = None,
    longitude: float = None,
    location_address: str = None
):
    """
    Send audio alert event to Kafka for real-time processing
    
    Args:
        car_id: ID of the car
        alert_id: ID of the created alert
        alert_type: Type of alert (e.g., 'breaking_glass', 'collision')
        severity: Alert severity level
        confidence: ML model confidence score
        sounds_detected: List of detected sounds with confidences
        latitude: Car latitude coordinate
        longitude: Car longitude coordinate
        location_address: Human-readable location address
    """
    producer = await get_kafka_producer()
    
    event_data = {
        "event_type": "audio_alert",
        "car_id": car_id,
        "alert_id": alert_id,
        "alert_type": alert_type,
        "severity": severity,
        "confidence": confidence,
        "sounds_detected": sounds_detected,
        "location": {
            "latitude": latitude,
            "longitude": longitude,
            "address": location_address
        },
        "timestamp": None  # Will be set by datetime in JSON serialization
    }
    
    await producer.send_audio_alert(event_data)
