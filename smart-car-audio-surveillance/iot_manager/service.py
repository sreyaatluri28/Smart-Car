"""
IOT Device Manager Service
Handles IOT device connectivity, heartbeats, and status monitoring
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import asyncio
from datetime import datetime
from typing import Dict, List
from loguru import logger
from pydantic import BaseModel

app = FastAPI(title="IOT Device Manager", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connected devices tracking
connected_devices: Dict[str, WebSocket] = {}
device_status: Dict[str, dict] = {}

class DeviceHeartbeat(BaseModel):
    device_id: str
    car_id: int
    status: str
    data: dict = {}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "IOT Device Manager",
        "connected_devices": len(connected_devices)
    }

@app.get("/devices/status")
async def get_devices_status():
    """Get status of all connected devices"""
    return {
        "connected_count": len(connected_devices),
        "devices": device_status
    }

@app.websocket("/ws/device/{device_id}")
async def device_websocket(websocket: WebSocket, device_id: str):
    """WebSocket endpoint for device connections"""
    await websocket.accept()
    connected_devices[device_id] = websocket
    
    device_status[device_id] = {
        "connected_at": datetime.utcnow().isoformat(),
        "last_heartbeat": datetime.utcnow().isoformat(),
        "status": "online"
    }
    
    logger.info(f"Device {device_id} connected")
    
    try:
        while True:
            # Receive heartbeat or data from device
            data = await websocket.receive_json()
            
            # Update device status
            device_status[device_id]["last_heartbeat"] = datetime.utcnow().isoformat()
            device_status[device_id]["last_data"] = data
            
            # Echo acknowledgment
            await websocket.send_json({
                "type": "ack",
                "timestamp": datetime.utcnow().isoformat()
            })
            
    except WebSocketDisconnect:
        logger.info(f"Device {device_id} disconnected")
        connected_devices.pop(device_id, None)
        if device_id in device_status:
            device_status[device_id]["status"] = "offline"
            device_status[device_id]["disconnected_at"] = datetime.utcnow().isoformat()

@app.post("/devices/{device_id}/command")
async def send_command(device_id: str, command: dict):
    """Send command to a connected device"""
    if device_id not in connected_devices:
        return {"error": "Device not connected", "device_id": device_id}
    
    try:
        await connected_devices[device_id].send_json({
            "type": "command",
            "command": command,
            "timestamp": datetime.utcnow().isoformat()
        })
        return {"status": "sent", "device_id": device_id}
    except Exception as e:
        logger.error(f"Failed to send command to {device_id}: {e}")
        return {"error": str(e), "device_id": device_id}

# Background task to check device heartbeats
async def check_heartbeats():
    """Periodically check device heartbeats"""
    while True:
        await asyncio.sleep(60)  # Check every minute
        
        current_time = datetime.utcnow()
        for device_id, status in device_status.items():
            if status["status"] == "online":
                last_heartbeat = datetime.fromisoformat(status["last_heartbeat"])
                time_diff = (current_time - last_heartbeat).total_seconds()
                
                if time_diff > 300:  # 5 minutes timeout
                    logger.warning(f"Device {device_id} heartbeat timeout")
                    status["status"] = "timeout"

@app.on_event("startup")
async def startup_event():
    """Start background tasks"""
    logger.info("Starting IOT Device Manager...")
    asyncio.create_task(check_heartbeats())

if __name__ == "__main__":
    uvicorn.run("service:app", host="0.0.0.0", port=8002, reload=True)
