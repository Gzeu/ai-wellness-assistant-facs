# User Guide - AI Wellness Assistant FACS

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Basic Usage](#basic-usage)
5. [Advanced Features](#advanced-features)
6. [Configuration](#configuration)
7. [Troubleshooting](#troubleshooting)
8. [FAQ](#faq)

## Introduction

The AI Wellness Assistant - FACS is a comprehensive tool for facial expression analysis based on the Facial Action Coding System (FACS). It provides real-time emotion detection, wellness metrics calculation, and detailed facial analysis capabilities.

### What is FACS?

The Facial Action Coding System (FACS) is a comprehensive system for taxonomizing human facial movements by their appearance on the face. Developed by Paul Ekman and Wallace V. Friesen, FACS breaks down facial expressions into individual components called Action Units (AUs).

### Key Features

- **Real-time Analysis**: Process live video streams from webcam
- **Batch Processing**: Analyze multiple images or video files
- **Emotion Recognition**: Detect 7 primary emotions
- **Wellness Metrics**: Calculate stress, fatigue, and mood indicators
- **API Integration**: RESTful API for application integration
- **Cross-platform**: Works on Windows, macOS, and Linux

## Installation

### System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Ubuntu 18.04+
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB, recommended 8GB+
- **Camera**: Any USB webcam or built-in camera (for real-time analysis)

### Installation Methods

#### Method 1: pip Install (Recommended)

```bash
# Install from PyPI (when available)
pip install ai-wellness-assistant-facs

# Or install from source
pip install git+https://github.com/Gzeu/ai-wellness-assistant-facs.git
```

#### Method 2: From Source

```bash
# Clone repository
git clone https://github.com/Gzeu/ai-wellness-assistant-facs.git
cd ai-wellness-assistant-facs

# Create virtual environment
python -m venv wellness_env
source wellness_env/bin/activate  # On Windows: wellness_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

#### Method 3: Docker

```bash
# Pull and run Docker image
docker pull gzeu/ai-wellness-assistant-facs
docker run -p 5000:5000 -v /dev/video0:/dev/video0 gzeu/ai-wellness-assistant-facs
```

### Verification

Test the installation:

```python
from src.facs_analyzer import FacsDetector

detector = FacsDetector()
print("Installation successful!")
```

## Quick Start

### 1. Analyze a Single Image

```python
from src.facs_analyzer import FacsDetector
from src.facs_analyzer.emotion_classifier import EmotionClassifier
import cv2

# Initialize components
detector = FacsDetector()
emotion_classifier = EmotionClassifier()

# Load and analyze image
image = cv2.imread('path/to/your/image.jpg')
landmarks, action_units = detector.analyze(image)
emotion, confidence = emotion_classifier.predict(action_units)

print(f"Detected emotion: {emotion} (confidence: {confidence:.2f})")
```

### 2. Real-time Webcam Analysis

```python
from src.main import WebcamAnalyzer

# Start real-time analysis
analyzer = WebcamAnalyzer()
analyzer.start_realtime_analysis()
```

### 3. Using the API

```bash
# Start the API server
python -m src.api.app

# Analyze an image via API
curl -X POST -F "image=@image.jpg" http://localhost:5000/api/v1/analyze
```

## Basic Usage

### Image Analysis

#### Single Image Processing

```python
import cv2
from src.facs_analyzer import FacsDetector
from src.facs_analyzer.emotion_classifier import EmotionClassifier
from src.facs_analyzer.wellness_metrics import WellnessCalculator

# Initialize components
detector = FacsDetector()
emotion_classifier = EmotionClassifier()
wellness_calc = WellnessCalculator()

# Load image
image = cv2.imread('sample.jpg')

# Detect facial landmarks and action units
landmarks, action_units = detector.analyze(image)

# Classify emotion
emotion_result = emotion_classifier.predict(action_units)

# Calculate wellness metrics
wellness_metrics = wellness_calc.calculate(action_units, emotion_result)

print(f"""Analysis Results:
Emotion: {emotion_result['emotion']} (confidence: {emotion_result['confidence']:.2f})
Stress Level: {wellness_metrics['stress_level']:.2f}
Fatigue: {wellness_metrics['fatigue']:.2f}
Mood Score: {wellness_metrics['mood_score']:.2f}
""")
```

#### Batch Image Processing

```python
import os
from src.utils.batch_processor import BatchProcessor

# Process multiple images
processor = BatchProcessor()
results = processor.process_directory('path/to/images/')

# Save results to CSV
processor.save_results(results, 'analysis_results.csv')
```

### Video Analysis

```python
from src.video_analyzer import VideoAnalyzer

# Analyze video file
analyzer = VideoAnalyzer()
results = analyzer.analyze_video('video.mp4', frame_interval=5)

# Generate summary report
analyzer.generate_report(results, 'video_analysis_report.pdf')
```

### Real-time Analysis

```python
from src.realtime_analyzer import RealtimeAnalyzer

# Configure real-time analyzer
analyzer = RealtimeAnalyzer(
    camera_id=0,  # Default webcam
    fps_limit=30,
    display_results=True
)

# Start analysis with callback
def on_analysis(result):
    print(f"Emotion: {result['emotion']}, Stress: {result['stress_level']:.2f}")

analyzer.start(callback=on_analysis)
```

## Advanced Features

### Custom Model Training

```python
from src.model_trainer import ModelTrainer

# Train custom emotion recognition model
trainer = ModelTrainer()
trainer.load_dataset('path/to/training/data')
model = trainer.train(
    epochs=100,
    batch_size=32,
    validation_split=0.2
)
trainer.save_model(model, 'custom_emotion_model.pkl')
```

### Action Unit Customization

```python
from src.facs_analyzer.action_units import ActionUnitDetector

# Configure custom action units
au_detector = ActionUnitDetector()
au_detector.configure_thresholds({
    'AU1': 0.3,  # Inner brow raiser
    'AU2': 0.4,  # Outer brow raiser
    'AU4': 0.5,  # Brow lowerer
    # ... other action units
})
```

### Wellness Metric Customization

```python
from src.facs_analyzer.wellness_metrics import WellnessCalculator

# Custom wellness calculation weights
wellness_calc = WellnessCalculator()
wellness_calc.set_weights({
    'stress_weight': 1.2,
    'fatigue_weight': 0.8,
    'mood_weight': 1.0,
    'engagement_weight': 0.9
})
```

## Configuration

### Configuration File

Create `config.yaml` for persistent settings:

```yaml
# Detection settings
detection:
  confidence_threshold: 0.5
  min_face_size: 50
  max_faces: 5

# Emotion classification
emotion:
  model_path: "models/emotion_model.pkl"
  threshold: 0.3
  smoothing: true
  smoothing_factor: 0.7

# Wellness metrics
wellness:
  stress_weight: 1.0
  fatigue_weight: 1.0
  mood_weight: 1.0
  update_interval: 1.0  # seconds

# Real-time settings
realtime:
  fps_limit: 30
  buffer_size: 10
  display_landmarks: true
  display_emotions: true

# API settings
api:
  host: "0.0.0.0"
  port: 5000
  debug: false
  rate_limit: 60  # requests per minute
```

### Environment Variables

```bash
# Set environment variables
export FACS_MODEL_PATH="/path/to/models"
export FACS_CONFIG_PATH="/path/to/config.yaml"
export FACS_LOG_LEVEL="INFO"
export FACS_CACHE_DIR="/path/to/cache"
```

### Runtime Configuration

```python
from src.utils.config import Config

# Load configuration
config = Config.load('config.yaml')

# Update settings at runtime
config.set('detection.confidence_threshold', 0.7)
config.set('wellness.stress_weight', 1.2)

# Save updated configuration
config.save('config.yaml')
```

## Troubleshooting

### Common Issues

#### 1. Camera Access Issues

**Problem**: "Camera not found" or "Permission denied"

**Solutions**:
- Check camera permissions in system settings
- Try different camera IDs (0, 1, 2...)
- Ensure no other applications are using the camera

```python
# Test camera access
import cv2
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Camera not accessible")
else:
    print("Camera working")
cap.release()
```

#### 2. Model Loading Errors

**Problem**: "Model file not found" or "Invalid model format"

**Solutions**:
- Verify model file path
- Check model file integrity
- Re-download or retrain models

```python
# Verify model files
import os
from src.utils.model_checker import check_models

if check_models():
    print("All models are valid")
else:
    print("Some models are missing or corrupted")
```

#### 3. Performance Issues

**Problem**: Slow analysis or high CPU usage

**Solutions**:
- Reduce input image resolution
- Decrease analysis frequency
- Use GPU acceleration if available
- Close other applications

```python
# Optimize performance
from src.facs_analyzer import FacsDetector

detector = FacsDetector(
    model_complexity=0,  # Use lighter model
    max_num_faces=1,     # Analyze only one face
    min_detection_confidence=0.7,  # Higher threshold
    min_tracking_confidence=0.5
)
```

#### 4. Installation Problems

**Problem**: Dependency conflicts or installation failures

**Solutions**:
```bash
# Create clean environment
python -m venv fresh_env
source fresh_env/bin/activate

# Update pip and setuptools
pip install --upgrade pip setuptools wheel

# Install with no cache
pip install --no-cache-dir -r requirements.txt
```

### Logging and Debugging

```python
import logging
from src.utils.logger import setup_logger

# Enable debug logging
setup_logger(level=logging.DEBUG)

# Run analysis with detailed logs
detector = FacsDetector(debug=True)
result = detector.analyze(image)
```

## FAQ

### General Questions

**Q: What emotions can the system detect?**
A: The system can detect 7 primary emotions: happiness, sadness, anger, fear, surprise, disgust, and neutral.

**Q: How accurate is the emotion detection?**
A: Accuracy varies depending on image quality and conditions, but typically ranges from 85-95% for clear, well-lit faces.

**Q: Can it analyze multiple faces in one image?**
A: Yes, the system can detect and analyze multiple faces simultaneously. Configure `max_faces` parameter to control the maximum number.

**Q: What image formats are supported?**
A: Supports common formats including JPEG, PNG, BMP, and TIFF.

### Technical Questions

**Q: Can I use my own emotion recognition model?**
A: Yes, you can train and integrate custom models. See the Advanced Features section for details.

**Q: Is GPU acceleration supported?**
A: MediaPipe supports GPU acceleration on compatible systems. Enable it in the configuration.

**Q: How do I integrate this with my web application?**
A: Use the REST API or embed the Python library directly. See API documentation for details.

**Q: Can I run this on a Raspberry Pi?**
A: Yes, but performance will be limited. Use the lightweight model configuration and reduce analysis frequency.

### Privacy and Ethics

**Q: Is facial data stored or transmitted?**
A: By default, no facial data is stored. All processing is done locally unless you explicitly save results.

**Q: How should I handle user consent?**
A: Always obtain explicit consent before analyzing someone's face. Follow local privacy regulations (GDPR, CCPA, etc.).

**Q: Can this be used for surveillance?**
A: While technically possible, consider ethical implications and legal requirements in your jurisdiction.

## Support and Community

- **GitHub Issues**: [Report bugs and request features](https://github.com/Gzeu/ai-wellness-assistant-facs/issues)
- **Discussions**: [Community forum](https://github.com/Gzeu/ai-wellness-assistant-facs/discussions)
- **Documentation**: [Full documentation](https://github.com/Gzeu/ai-wellness-assistant-facs/docs)
- **Email**: [pricopgeorge@gmail.com](mailto:pricopgeorge@gmail.com)

## Contributing

We welcome contributions! Please see our [Contributing Guidelines](../CONTRIBUTING.md) for details on how to get started.
