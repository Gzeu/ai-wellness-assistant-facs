# API Documentation

## Overview

The AI Wellness Assistant - FACS provides a RESTful API for integrating facial analysis capabilities into your applications. The API supports real-time emotion detection, wellness metrics calculation, and FACS action unit analysis.

## Base URL

```
http://localhost:5000/api/v1
```

## Authentication

Currently, the API does not require authentication. For production deployments, consider implementing API key authentication.

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the API server is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-23T12:00:00Z",
  "version": "1.0.0"
}
```

### 2. Analyze Image

**POST** `/analyze`

Analyze facial expressions in an uploaded image.

**Parameters:**
- `image` (file, required): Image file (JPEG, PNG)
- `include_landmarks` (boolean, optional): Include facial landmarks in response
- `include_action_units` (boolean, optional): Include detailed action units

**Example Request:**
```bash
curl -X POST \
  -F "image=@/path/to/image.jpg" \
  -F "include_landmarks=true" \
  http://localhost:5000/api/v1/analyze
```

**Response:**
```json
{
  "success": true,
  "data": {
    "emotion": {
      "primary": "happiness",
      "confidence": 0.87,
      "probabilities": {
        "happiness": 0.87,
        "neutral": 0.08,
        "surprise": 0.03,
        "sadness": 0.01,
        "anger": 0.01,
        "fear": 0.00,
        "disgust": 0.00
      }
    },
    "action_units": {
      "AU6": 0.9,
      "AU12": 0.8,
      "AU25": 0.3
    },
    "wellness_metrics": {
      "stress_level": 0.2,
      "fatigue": 0.1,
      "mood_score": 0.9,
      "engagement": 0.8
    },
    "landmarks": [
      {"x": 100, "y": 150},
      {"x": 120, "y": 160}
    ],
    "face_detected": true,
    "processing_time": 0.234
  }
}
```

### 3. Analyze Video Stream

**POST** `/analyze/stream`

Analyze video stream or video file.

**Parameters:**
- `video` (file, required): Video file (MP4, AVI)
- `frame_interval` (integer, optional): Analyze every Nth frame (default: 5)
- `max_faces` (integer, optional): Maximum faces to analyze (default: 1)

**Response:**
```json
{
  "success": true,
  "data": {
    "frames_analyzed": 120,
    "total_frames": 600,
    "duration": 20.0,
    "results": [
      {
        "frame": 0,
        "timestamp": 0.0,
        "emotion": "happiness",
        "confidence": 0.87,
        "wellness_metrics": {
          "stress_level": 0.2,
          "fatigue": 0.1
        }
      }
    ],
    "summary": {
      "dominant_emotion": "happiness",
      "average_stress": 0.25,
      "average_fatigue": 0.15,
      "mood_progression": "stable"
    }
  }
}
```

### 4. Real-time Webcam Analysis

**WebSocket** `/ws/realtime`

Real-time analysis of webcam feed via WebSocket connection.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:5000/ws/realtime');

ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('Real-time analysis:', data);
};
```

**Message Format:**
```json
{
  "emotion": "happiness",
  "confidence": 0.87,
  "action_units": {"AU6": 0.9, "AU12": 0.8},
  "wellness_metrics": {
    "stress_level": 0.2,
    "fatigue": 0.1
  },
  "timestamp": "2025-09-23T12:00:00Z"
}
```

### 5. Get Available Models

**GET** `/models`

Retrieve information about available emotion recognition models.

**Response:**
```json
{
  "success": true,
  "models": [
    {
      "id": "default",
      "name": "Default Emotion Model",
      "version": "1.0.0",
      "emotions": ["happiness", "sadness", "anger", "fear", "surprise", "disgust", "neutral"],
      "accuracy": 0.92,
      "active": true
    }
  ]
}
```

### 6. Update Model Configuration

**PUT** `/config`

Update analysis configuration parameters.

**Request Body:**
```json
{
  "detection_confidence": 0.5,
  "emotion_threshold": 0.3,
  "wellness_weights": {
    "stress": 1.0,
    "fatigue": 0.8,
    "mood": 1.2
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Configuration updated successfully",
  "config": {
    "detection_confidence": 0.5,
    "emotion_threshold": 0.3,
    "wellness_weights": {
      "stress": 1.0,
      "fatigue": 0.8,
      "mood": 1.2
    }
  }
}
```

## Error Responses

All endpoints return standardized error responses:

```json
{
  "success": false,
  "error": {
    "code": "INVALID_IMAGE",
    "message": "The uploaded file is not a valid image",
    "details": "Supported formats: JPEG, PNG"
  }
}
```

### Error Codes

| Code | Description |
|------|-------------|
| `INVALID_IMAGE` | Invalid or unsupported image format |
| `NO_FACE_DETECTED` | No faces found in the image |
| `PROCESSING_ERROR` | Error during image processing |
| `MODEL_ERROR` | Error with emotion recognition model |
| `INVALID_PARAMETERS` | Invalid request parameters |
| `SERVER_ERROR` | Internal server error |

## Rate Limiting

The API implements rate limiting to prevent abuse:
- **Image Analysis**: 60 requests per minute
- **Video Analysis**: 10 requests per minute
- **Real-time WebSocket**: 1 connection per IP

## SDK Usage Examples

### Python SDK

```python
import requests

# Analyze image
with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/api/v1/analyze',
        files={'image': f}
    )
result = response.json()
print(f"Emotion: {result['data']['emotion']['primary']}")
```

### JavaScript SDK

```javascript
// Analyze image
const formData = new FormData();
formData.append('image', fileInput.files[0]);

fetch('http://localhost:5000/api/v1/analyze', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => {
  console.log('Emotion:', data.data.emotion.primary);
});
```

## Deployment

### Docker

```bash
# Build and run
docker build -t wellness-facs-api .
docker run -p 5000:5000 wellness-facs-api
```

### Production Considerations

- Use a production WSGI server (Gunicorn, uWSGI)
- Implement proper authentication
- Set up rate limiting and monitoring
- Configure CORS for web applications
- Use HTTPS in production
- Implement request logging and error tracking

## Support

For API support and questions:
- GitHub Issues: [Report bugs or request features](https://github.com/Gzeu/ai-wellness-assistant-facs/issues)
- Documentation: [Full project documentation](https://github.com/Gzeu/ai-wellness-assistant-facs/docs)
