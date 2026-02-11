"""
Audio Classification Service using YAMNet and custom models
"""
import tensorflow as tf
import tensorflow_hub as hub
import numpy as np
import librosa
from typing import List, Dict, Tuple
from loguru import logger


class AudioClassifier:
    """Audio classification service for smart car surveillance"""
    
    # Sound categories mapping
    SOUND_CATEGORIES = {
        # Safety & Emergency
        "collision": ["crash", "impact", "bang", "collision"],
        "tire_screech": ["screech", "skid", "tire", "brake"],
        "emergency_siren": ["siren", "emergency", "ambulance", "police"],
        "breaking_glass": ["glass", "shatter", "break", "crash"],
        "horn": ["horn", "honk", "beep"],
        
        # Vehicle Health
        "engine_abnormality": ["engine", "motor", "mechanical", "rattle"],
        "brake_issue": ["brake", "squeak", "grinding"],
        
        # Passenger Sounds
        "distress_call": ["scream", "shout", "yell", "help"],
        "child_crying": ["cry", "baby", "infant", "child"],
        "aggressive_behavior": ["fight", "argument", "aggressive"],
        
        # Animal Detection
        "animal_distress": ["dog", "cat", "animal", "whine", "bark", "meow"],
        
        # Environmental
        "severe_weather": ["thunder", "hail", "wind", "storm"],
        "traffic": ["traffic", "road", "vehicle"],
    }
    
    def __init__(self, model_path: str = None):
        """Initialize audio classifier"""
        logger.info("Initializing Audio Classifier...")
        
        # Load YAMNet model from TensorFlow Hub
        try:
            self.yamnet_model = hub.load('https://tfhub.dev/google/yamnet/1')
            logger.info("YAMNet model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load YAMNet model: {e}")
            self.yamnet_model = None
        
        # Load class names
        self.class_names = self._load_class_names()
        
        # Audio parameters
        self.sample_rate = 16000
        self.duration = 10  # seconds
        
    def _load_class_names(self) -> List[str]:
        """Load YAMNet class names"""
        try:
            # YAMNet uses AudioSet ontology
            class_map_path = tf.keras.utils.get_file(
                'yamnet_class_map.csv',
                'https://raw.githubusercontent.com/tensorflow/models/master/research/audioset/yamnet/yamnet_class_map.csv'
            )
            
            class_names = []
            with open(class_map_path) as f:
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) >= 2:
                        class_names.append(parts[2].strip('"'))
            
            return class_names
        except Exception as e:
            logger.error(f"Failed to load class names: {e}")
            return []
    
    def load_audio(self, file_path: str) -> np.ndarray:
        """Load and preprocess audio file"""
        try:
            # Load audio file
            waveform, sr = librosa.load(file_path, sr=self.sample_rate, mono=True)
            
            # Normalize
            waveform = waveform / np.max(np.abs(waveform))
            
            return waveform
        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            raise
    
    def classify_audio(self, audio_path: str) -> Dict:
        """Classify audio file and detect sounds"""
        if self.yamnet_model is None:
            raise Exception("YAMNet model not loaded")
        
        # Load audio
        waveform = self.load_audio(audio_path)
        
        # Run inference
        scores, embeddings, spectrogram = self.yamnet_model(waveform)
        
        # Get top predictions
        scores_np = scores.numpy()
        mean_scores = np.mean(scores_np, axis=0)
        
        # Get top 10 predictions
        top_indices = np.argsort(mean_scores)[::-1][:10]
        top_classes = [self.class_names[i] for i in top_indices]
        top_scores = [float(mean_scores[i]) for i in top_indices]
        
        # Map to our categories
        detected_categories = self._map_to_categories(top_classes, top_scores)
        
        # Calculate confidence
        confidence = self._calculate_confidence(detected_categories)
        
        # Determine alert level
        alert_level = self._determine_alert_level(detected_categories)
        
        return {
            "detected_sounds": list(detected_categories.keys()),
            "confidence": confidence,
            "alert_level": alert_level,
            "raw_predictions": [
                {"class": c, "score": s} 
                for c, s in zip(top_classes, top_scores)
            ],
            "category_details": detected_categories
        }
    
    def _map_to_categories(self, classes: List[str], scores: List[float]) -> Dict:
        """Map YAMNet classes to our sound categories"""
        detected = {}
        
        for category, keywords in self.SOUND_CATEGORIES.items():
            max_score = 0.0
            matched_class = None
            
            for cls, score in zip(classes, scores):
                cls_lower = cls.lower()
                for keyword in keywords:
                    if keyword in cls_lower:
                        if score > max_score:
                            max_score = score
                            matched_class = cls
            
            if max_score > 0.3:  # Threshold
                detected[category] = {
                    "confidence": float(max_score),
                    "matched_class": matched_class
                }
        
        return detected
    
    def _calculate_confidence(self, categories: Dict) -> float:
        """Calculate overall confidence score"""
        if not categories:
            return 0.0
        
        confidences = [cat["confidence"] for cat in categories.values()]
        return float(np.mean(confidences))
    
    def _determine_alert_level(self, categories: Dict) -> str:
        """Determine alert severity level"""
        critical_sounds = ["collision", "emergency_siren", "breaking_glass", "distress_call"]
        high_sounds = ["tire_screech", "aggressive_behavior", "engine_abnormality"]
        
        for cat in categories.keys():
            if cat in critical_sounds:
                return "critical"
            elif cat in high_sounds:
                return "high"
        
        return "medium" if categories else "low"
    
    def extract_features(self, audio_path: str) -> Dict:
        """Extract audio features for analysis"""
        waveform = self.load_audio(audio_path)
        
        # Extract features
        features = {
            "duration": float(len(waveform) / self.sample_rate),
            "rms_energy": float(np.sqrt(np.mean(waveform**2))),
            "zero_crossing_rate": float(np.mean(librosa.zero_crossings(waveform))),
        }
        
        # Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=waveform, sr=self.sample_rate)[0]
        features["spectral_centroid_mean"] = float(np.mean(spectral_centroids))
        
        # MFCCs
        mfccs = librosa.feature.mfcc(y=waveform, sr=self.sample_rate, n_mfcc=13)
        features["mfcc_mean"] = [float(np.mean(mfcc)) for mfcc in mfccs]
        
        return features


# Singleton instance
_classifier_instance = None

def get_classifier() -> AudioClassifier:
    """Get audio classifier instance"""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = AudioClassifier()
    return _classifier_instance
