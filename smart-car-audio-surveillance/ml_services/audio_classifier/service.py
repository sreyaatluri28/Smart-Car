"""
ML Service API for audio classification
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import tempfile
import os
from loguru import logger
from pydantic import BaseModel
from typing import Optional

from classifier import get_classifier

app = FastAPI(title="Smart Car Audio ML Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize classifier on startup
classifier = None

@app.on_event("startup")
async def startup_event():
    """Initialize ML model on startup"""
    global classifier
    logger.info("Starting ML Service...")
    classifier = get_classifier()
    logger.info("ML Service ready")

class AudioAnalysisRequest(BaseModel):
    audio_url: str
    car_id: int

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ML Audio Classification"}

@app.post("/analyze")
async def analyze_audio(file: UploadFile = File(...), car_id: int = None):
    """Analyze uploaded audio file"""
    if classifier is None:
        raise HTTPException(status_code=503, detail="ML service not ready")
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name
    
    try:
        # Classify audio
        results = classifier.classify_audio(tmp_path)
        
        # Extract features
        features = classifier.extract_features(tmp_path)
        
        return {
            "car_id": car_id,
            "filename": file.filename,
            "classification": results,
            "features": features
        }
    
    except Exception as e:
        logger.error(f"Audio analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    
    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

@app.post("/analyze-url")
async def analyze_audio_url(request: AudioAnalysisRequest):
    """Analyze audio from URL"""
    # TODO: Download from S3 and analyze
    return {"message": "URL analysis not implemented yet", "car_id": request.car_id}

if __name__ == "__main__":
    uvicorn.run("service:app", host="0.0.0.0", port=8001, reload=True)
