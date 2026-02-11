"""
Logging middleware for request/response logging
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger
import time
import json


class LoggingMiddleware(BaseHTTPMiddleware):
    """Logging middleware for tracking requests and responses"""
    
    async def dispatch(self, request: Request, call_next):
        # Start timer
        start_time = time.time()
        
        # Get request details
        client_ip = request.client.host if request.client else "unknown"
        method = request.method
        path = request.url.path
        
        # Log request
        logger.info(f"→ {method} {path} from {client_ip}")
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration = time.time() - start_time
            
            # Log response
            logger.info(
                f"← {method} {path} "
                f"status={response.status_code} "
                f"duration={duration:.3f}s"
            )
            
            # Add custom headers
            response.headers["X-Process-Time"] = str(duration)
            
            return response
            
        except Exception as e:
            # Calculate duration
            duration = time.time() - start_time
            
            # Log error
            logger.error(
                f"✗ {method} {path} "
                f"error={str(e)} "
                f"duration={duration:.3f}s",
                exc_info=True
            )
            
            raise
