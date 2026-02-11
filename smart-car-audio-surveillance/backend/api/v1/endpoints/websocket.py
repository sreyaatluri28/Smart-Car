"""
WebSocket endpoints for real-time notifications
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from loguru import logger

from config.database import get_db
from models.user import User
from services.websocket_manager import get_connection_manager

router = APIRouter()


@router.websocket("/alerts/{user_id}")
async def websocket_alerts(
    websocket: WebSocket,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    WebSocket endpoint for real-time alert notifications
    
    Usage:
        ws://localhost:8000/api/v1/ws/alerts/{user_id}
    """
    manager = get_connection_manager()
    
    try:
        # Connect the WebSocket
        await manager.connect(websocket, user_id)
        
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connection_established",
            "message": f"Connected to real-time alerts for user {user_id}",
            "user_id": user_id
        })
        
        # Keep connection alive and listen for client messages
        while True:
            try:
                # Receive messages from client (heartbeat, ping, etc.)
                data = await websocket.receive_text()
                
                # Echo back or handle specific client messages
                if data == "ping":
                    await websocket.send_json({"type": "pong"})
                
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected normally: user_id={user_id}")
                break
            except Exception as e:
                logger.error(f"WebSocket error for user {user_id}: {e}")
                break
    
    finally:
        # Clean up connection
        manager.disconnect(websocket, user_id)


@router.websocket("/alerts/broadcast")
async def websocket_broadcast(websocket: WebSocket):
    """
    WebSocket endpoint for broadcast alerts to all users
    Useful for system-wide notifications
    """
    manager = get_connection_manager()
    
    try:
        await manager.connect(websocket, -1)  # Use -1 for broadcast connections
        
        await websocket.send_json({
            "type": "connection_established",
            "message": "Connected to broadcast alerts channel"
        })
        
        while True:
            try:
                data = await websocket.receive_text()
                if data == "ping":
                    await websocket.send_json({"type": "pong"})
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket broadcast error: {e}")
                break
    
    finally:
        manager.disconnect(websocket, -1)
