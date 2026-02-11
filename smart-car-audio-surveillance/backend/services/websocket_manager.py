"""
WebSocket manager for real-time alert notifications
"""
from fastapi import WebSocket
from typing import Dict, List, Set
from loguru import logger
import json
import asyncio


class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        # user_id -> list of websocket connections
        self.active_connections: Dict[int, List[WebSocket]] = {}
        # Set of all connected websockets for broadcasting
        self.all_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept and register a new WebSocket connection"""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        
        self.active_connections[user_id].append(websocket)
        self.all_connections.add(websocket)
        
        logger.info(f"WebSocket connected: user_id={user_id}, total_connections={len(self.all_connections)}")
    
    def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove a WebSocket connection"""
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            
            # Clean up empty user connection lists
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        self.all_connections.discard(websocket)
        logger.info(f"WebSocket disconnected: user_id={user_id}, total_connections={len(self.all_connections)}")
    
    async def send_personal_message(self, message: dict, user_id: int):
        """Send a message to all connections for a specific user"""
        if user_id in self.active_connections:
            dead_connections = []
            
            for websocket in self.active_connections[user_id]:
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending message to user {user_id}: {e}")
                    dead_connections.append(websocket)
            
            # Clean up dead connections
            for websocket in dead_connections:
                self.disconnect(websocket, user_id)
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients"""
        dead_connections = []
        
        for websocket in self.all_connections.copy():
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting message: {e}")
                dead_connections.append(websocket)
        
        # Clean up dead connections
        for websocket in dead_connections:
            # Find and remove from user connections
            for user_id, connections in list(self.active_connections.items()):
                if websocket in connections:
                    self.disconnect(websocket, user_id)
                    break
    
    async def send_alert_notification(
        self,
        user_id: int,
        alert_data: dict,
        broadcast_to_all: bool = False
    ):
        """
        Send alert notification via WebSocket
        
        Args:
            user_id: User to notify
            alert_data: Alert data to send
            broadcast_to_all: If True, broadcast to all connected users
        """
        notification = {
            "type": "alert_notification",
            "data": alert_data
        }
        
        if broadcast_to_all:
            await self.broadcast(notification)
        else:
            await self.send_personal_message(notification, user_id)


# Global connection manager instance
manager = ConnectionManager()


def get_connection_manager() -> ConnectionManager:
    """Get the global connection manager instance"""
    return manager
