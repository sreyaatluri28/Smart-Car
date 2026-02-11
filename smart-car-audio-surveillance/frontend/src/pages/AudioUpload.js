import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Button,
  Box,
  TextField,
  MenuItem,
  Alert,
  CircularProgress,
  Card,
  CardContent,
  Chip,
  Divider,
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import AudioFileIcon from '@mui/icons-material/AudioFile';
import api from '../services/api';

const AudioUpload = () => {
  const [cars, setCars] = useState([]);
  const [selectedCarId, setSelectedCarId] = useState('');
  const [vinInput, setVinInput] = useState('');
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchCars();
  }, []);

  const fetchCars = async () => {
    try {
      const response = await api.get('/cars/');
      setCars(response.data);
      if (response.data.length > 0) {
        setSelectedCarId(response.data[0].id);
      }
    } catch (err) {
      console.error('Error fetching cars:', err);
    }
  };

  const handleVinChange = (e) => {
    const vin = e.target.value.trim().toUpperCase();
    setVinInput(vin);
    
    // Auto-select car if VIN matches
    if (vin.length > 0) {
      const matchingCar = cars.find(car => car.vin.toUpperCase() === vin);
      if (matchingCar) {
        setSelectedCarId(matchingCar.id);
        setError('');
      } else {
        setSelectedCarId('');
        if (vin.length >= 17) { // VINs are typically 17 characters
          setError('VIN not found in system');
        } else {
          setError('');
        }
      }
    } else {
      setSelectedCarId('');
      setError('');
    }
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      // Validate file type
      const validTypes = ['audio/wav', 'audio/mpeg', 'audio/mp3', 'audio/flac', 'audio/x-m4a'];
      if (!validTypes.includes(selectedFile.type) && !selectedFile.name.match(/\.(wav|mp3|flac|m4a)$/i)) {
        setError('Please select a valid audio file (WAV, MP3, FLAC, or M4A)');
        return;
      }
      
      // Validate file size (50MB max)
      if (selectedFile.size > 50 * 1024 * 1024) {
        setError('File size must be less than 50MB');
        return;
      }
      
      setFile(selectedFile);
      setError('');
      setResult(null);
    }
  };

  const handleUpload = async () => {
    if (!vinInput || !selectedCarId) {
      setError('Please enter a valid VIN');
      return;
    }
    
    if (!file) {
      setError('Please select an audio file');
      return;
    }

    setUploading(true);
    setError('');
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('car_id', selectedCarId);

      const response = await api.post('/audio/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResult(response.data);
      setFile(null);
      // Reset file input
      document.getElementById('audio-file-input').value = '';
    } catch (err) {
      setError(err.response?.data?.detail || 'Error uploading audio file');
    } finally {
      setUploading(false);
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'error',
      high: 'warning',
      medium: 'info',
      low: 'success',
    };
    return colors[severity] || 'default';
  };

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Paper elevation={3} sx={{ p: 4 }}>
        <Typography variant="h4" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <AudioFileIcon /> Audio Upload & Analysis
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Upload audio files from smart car microphones for ML-powered event detection
        </Typography>

        <Divider sx={{ mb: 3 }} />

        {/* VIN Input */}
        <TextField
          fullWidth
          label="Enter VIN (Vehicle Identification Number)"
          value={vinInput}
          onChange={handleVinChange}
          margin="normal"
          disabled={uploading}
          placeholder="e.g., 5YJ3E1EA1KF000001"
          helperText="Enter VIN to auto-select your car"
        />

        {/* Show selected car info */}
        {selectedCarId && vinInput && (
          <Alert severity="success" sx={{ mt: 2 }}>
            Car found: {cars.find(c => c.id === selectedCarId)?.make} {cars.find(c => c.id === selectedCarId)?.model} ({cars.find(c => c.id === selectedCarId)?.license_plate})
          </Alert>
        )}

        {/* File Upload */}
        <Box sx={{ mt: 3, mb: 2 }}>
          <input
            accept="audio/*,.wav,.mp3,.flac,.m4a"
            style={{ display: 'none' }}
            id="audio-file-input"
            type="file"
            onChange={handleFileChange}
            disabled={uploading}
          />
          <label htmlFor="audio-file-input">
            <Button
              variant="outlined"
              component="span"
              startIcon={<CloudUploadIcon />}
              disabled={uploading}
              fullWidth
              sx={{ py: 2 }}
            >
              Choose Audio File
            </Button>
          </label>
        </Box>

        {file && (
          <Alert severity="info" sx={{ mb: 2 }}>
            Selected: {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
          </Alert>
        )}

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {/* Upload Button */}
        <Button
          variant="contained"
          onClick={handleUpload}
          disabled={!file || !selectedCarId || uploading}
          fullWidth
          sx={{ mt: 2, py: 1.5 }}
        >
          {uploading ? (
            <>
              <CircularProgress size={24} sx={{ mr: 1 }} />
              Analyzing Audio...
            </>
          ) : (
            'Upload & Analyze'
          )}
        </Button>

        {/* Results */}
        {result && (
          <Card sx={{ mt: 4, bgcolor: 'background.default' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Analysis Results
              </Typography>

              {result.classification && result.classification.sounds_detected && result.classification.sounds_detected.length > 0 ? (
                <>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    Detected {result.classification.sounds_detected.length} sound event(s)
                  </Typography>

                  {result.classification.sounds_detected.map((sound, index) => (
                    <Box key={index} sx={{ mb: 2, p: 2, bgcolor: 'background.paper', borderRadius: 1 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                        <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }}>
                          {sound.category.replace(/_/g, ' ').toUpperCase()}
                        </Typography>
                        <Chip
                          label={`${(sound.confidence * 100).toFixed(1)}% confidence`}
                          color="primary"
                          size="small"
                        />
                      </Box>
                      {sound.timestamp && (
                        <Typography variant="body2" color="text.secondary">
                          Timestamp: {sound.timestamp.toFixed(2)}s
                        </Typography>
                      )}
                    </Box>
                  ))}

                  {result.classification.alert_created && (
                    <Alert severity={getSeverityColor(result.classification.severity)} sx={{ mt: 2 }}>
                      <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                        Alert Created!
                      </Typography>
                      <Typography variant="body2">
                        Alert ID: {result.classification.alert_id} | Severity: {result.classification.severity.toUpperCase()}
                      </Typography>
                    </Alert>
                  )}
                </>
              ) : (
                <Alert severity="success">
                  No dangerous events detected in this audio file.
                </Alert>
              )}

              <Divider sx={{ my: 2 }} />

              <Typography variant="body2" color="text.secondary">
                Audio ID: {result.audio_id}
              </Typography>
            </CardContent>
          </Card>
        )}

        {/* Info Box */}
        <Box sx={{ mt: 4, p: 2, bgcolor: 'info.lighter', borderRadius: 1 }}>
          <Typography variant="subtitle2" gutterBottom>
            ℹ️ Supported Audio Events:
          </Typography>
          <Typography variant="body2" color="text.secondary">
            • Vehicle: Collision, Tire screech, Engine trouble, Horn
            <br />
            • Emergency: Police/Ambulance siren, Fire alarm
            <br />
            • Human: Screaming, Crying, Shouting, Distress
            <br />
            • Environmental: Glass breaking, Gunshots, Alarms, Animals
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Max file size: 50MB | Formats: WAV, MP3, FLAC, M4A
          </Typography>
        </Box>
      </Paper>
    </Container>
  );
};

export default AudioUpload;
