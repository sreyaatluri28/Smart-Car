"""
Main API v1 router
"""
from fastapi import APIRouter
from api.v1.endpoints import auth, cars, devices, alerts, audio, dashboard, websocket

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(cars.router, prefix="/cars", tags=["Cars"])
api_router.include_router(devices.router, prefix="/devices", tags=["IOT Devices"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
api_router.include_router(audio.router, prefix="/audio", tags=["Audio Processing"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])
