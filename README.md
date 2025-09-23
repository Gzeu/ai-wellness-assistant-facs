# AI Wellness Assistant - FACS

AI Wellness Assistant with FACS-based facial analysis using MediaPipe and OpenCV for emotion detection and wellness monitoring.

## Overview

This project implements a Facial Action Coding System (FACS) based AI wellness assistant that uses computer vision and machine learning to analyze facial expressions and provide wellness insights. The system leverages MediaPipe for facial landmark detection and OpenCV for image processing to identify emotional states and wellness indicators.

## Project Structure

```
ai-wellness-assistant-facs/
├── src/
│   ├── facs_analyzer/
│   │   ├── __init__.py
│   │   ├── detector.py          # Facial landmark detection using MediaPipe
│   │   ├── action_units.py      # FACS Action Unit implementation
│   │   ├── emotion_classifier.py # Emotion recognition from AU combinations
│   │   └── wellness_metrics.py  # Wellness scoring and analysis
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── image_processing.py  # Image preprocessing utilities
│   │   ├── config.py           # Configuration settings
│   │   └── logger.py           # Logging utilities
│   └── main.py                 # Main application entry point
├── models/
│   ├── emotion_model.pkl       # Pre-trained emotion classification model
│   └── wellness_weights.json   # Wellness scoring weights
├── data/
│   ├── sample_images/          # Sample images for testing
│   └── calibration/           # Calibration data
├── tests/
│   ├── __init__.py
│   ├── test_detector.py
│   ├── test_action_units.py
│   └── test_emotion_classifier.py
├── docs/
│   ├── FACS_reference.md       # FACS Action Units reference
│   ├── API_documentation.md    # API documentation
│   └── user_guide.md          # User guide
├── requirements.txt
├── setup.py
├── .gitignore
└── README.md
```

## Features

- **Real-time Facial Analysis**: Process live video streams or static images
- **FACS Action Unit Detection**: Identify 17+ key facial action units
- **Emotion Recognition**: Classify emotions (happiness, sadness, anger, fear, surprise, disgust, neutral)
- **Wellness Metrics**: Calculate stress levels, fatigue indicators, and overall wellness scores
- **Multi-format Support**: Works with images, videos, and webcam input
- **API Integration**: RESTful API for integration with other applications

## Prerequisites

- Python 3.8+
- OpenCV 4.5+
- MediaPipe 0.8+
- NumPy
- scikit-learn
- Flask (for API)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Gzeu/ai-wellness-assistant-facs.git
cd ai-wellness-assistant-facs
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv wellness_env

# Activate virtual environment
# On Windows:
wellness_env\Scripts\activate
# On macOS/Linux:
source wellness_env/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install the Package

```bash
pip install -e .
```

## Dependencies

Create a `requirements.txt` file with the following dependencies:

```
mediapipe>=0.10.0
opencv-python>=4.8.0
numpy>=1.21.0
scikit-learn>=1.0.0
flask>=2.0.0
pillow>=8.3.0
pandas>=1.3.0
matplotlib>=3.4.0
seaborn>=0.11.0
pytest>=6.2.0
requests>=2.25.0
jsonschema>=3.2.0
```

## Quick Start

### Basic Usage

```python
from src.facs_analyzer import FacsDetector
from src.facs_analyzer.emotion_classifier import EmotionClassifier
import cv2

# Initialize components
detector = FacsDetector()
emotion_classifier = EmotionClassifier()

# Load image
image = cv2.imread('path/to/your/image.jpg')

# Detect facial landmarks and action units
landmarks, action_units = detector.analyze(image)

# Classify emotion
emotion, confidence = emotion_classifier.predict(action_units)

print(f"Detected emotion: {emotion} (confidence: {confidence:.2f})")
```

### Webcam Real-time Analysis

```python
from src.main import WebcamAnalyzer

# Start webcam analysis
analyzer = WebcamAnalyzer()
analyzer.start_realtime_analysis()
```

## API Usage

Start the Flask API server:

```bash
python -m src.api.app
```

Make requests to analyze images:

```bash
curl -X POST -F "image=@path/to/image.jpg" http://localhost:5000/analyze
```

## Configuration

Edit `src/utils/config.py` to customize:

- Detection sensitivity thresholds
- Emotion classification parameters
- Wellness scoring weights
- Output formats

## Testing

Run the test suite:

```bash
pytest tests/
```

Run specific tests:

```bash
pytest tests/test_detector.py -v
```

## FACS Action Units Supported

| AU | Name | Description |
|----|------|-------------|
| AU1 | Inner Brow Raiser | Surprise, concern |
| AU2 | Outer Brow Raiser | Surprise, questioning |
| AU4 | Brow Lowerer | Anger, concentration |
| AU5 | Upper Lid Raiser | Surprise, fear |
| AU6 | Cheek Raiser | Genuine smile |
| AU7 | Lid Tightener | Squinting |
| AU9 | Nose Wrinkler | Disgust |
| AU10 | Upper Lip Raiser | Disgust, contempt |
| AU12 | Lip Corner Puller | Smile |
| AU14 | Dimpler | Sarcasm |
| AU15 | Lip Corner Depressor | Sadness |
| AU17 | Chin Raiser | Doubt |
| AU20 | Lip Stretcher | Fear |
| AU23 | Lip Tightener | Anger |
| AU25 | Lips Part | Surprise |
| AU26 | Jaw Drop | Surprise, shock |
| AU45 | Blink | Natural blink |

## Wellness Metrics

- **Stress Level**: Based on tension-related AUs (AU4, AU7, AU23)
- **Fatigue**: Eye-related indicators (AU43, blink frequency)
- **Mood Score**: Emotion classification confidence
- **Engagement**: Eye gaze and attention metrics

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- MediaPipe team for facial landmark detection
- OpenCV community for computer vision tools
- FACS research community for facial coding standards
- Paul Ekman's work on facial expressions and emotions

## Support

For questions or issues, please:
1. Check the [documentation](docs/)
2. Search existing [issues](https://github.com/Gzeu/ai-wellness-assistant-facs/issues)
3. Create a new issue if needed

## Roadmap

- [ ] Advanced emotion recognition models
- [ ] Real-time wellness dashboard
- [ ] Multi-person analysis
- [ ] Mobile app integration
- [ ] Cloud deployment options
- [ ] Integration with wearable devices
