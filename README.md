# AI Wellness Assistant - FACS

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-red.svg)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)](https://mediapipe.dev/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)
[![GitHub issues](https://img.shields.io/github/issues/Gzeu/ai-wellness-assistant-facs)](https://github.com/Gzeu/ai-wellness-assistant-facs/issues)
[![GitHub stars](https://img.shields.io/github/stars/Gzeu/ai-wellness-assistant-facs)](https://github.com/Gzeu/ai-wellness-assistant-facs/stargazers)

AI Wellness Assistant with FACS-based facial analysis using MediaPipe and OpenCV for emotion detection and wellness monitoring.

## 🌟 Features

- **🎯 Real-time Facial Analysis**: Process live video streams or static images
- **🔬 FACS Action Unit Detection**: Identify 17+ key facial action units
- **😊 Emotion Recognition**: Classify emotions (happiness, sadness, anger, fear, surprise, disgust, neutral)
- **💡 Wellness Metrics**: Calculate stress levels, fatigue indicators, and overall wellness scores
- **📹 Multi-format Support**: Works with images, videos, and webcam input
- **🚀 API Integration**: RESTful API for integration with other applications
- **⚡ High Performance**: Optimized for real-time processing

## 📸 Demo

![FACS Analysis Demo](https://via.placeholder.com/800x400/0366d6/ffffff?text=FACS+Analysis+Demo)

*Real-time facial expression analysis with emotion detection and wellness metrics*

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Gzeu/ai-wellness-assistant-facs.git
cd ai-wellness-assistant-facs

# Create virtual environment
python -m venv wellness_env
source wellness_env/bin/activate  # On Windows: wellness_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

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

## 📁 Project Structure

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

## 🔧 Prerequisites

- **Python**: 3.8+
- **OpenCV**: 4.5+
- **MediaPipe**: 0.8+
- **NumPy**: Latest
- **scikit-learn**: Latest
- **Flask**: For API (optional)

## 📊 FACS Action Units Supported

| AU | Name | Description | Emotion Association |
|----|------|-------------|--------------------|
| AU1 | Inner Brow Raiser | Surprise, concern | 😯 Surprise |
| AU2 | Outer Brow Raiser | Surprise, questioning | 🤔 Questioning |
| AU4 | Brow Lowerer | Anger, concentration | 😠 Anger |
| AU5 | Upper Lid Raiser | Surprise, fear | 😨 Fear |
| AU6 | Cheek Raiser | Genuine smile | 😊 Joy |
| AU7 | Lid Tightener | Squinting | 😑 Concentration |
| AU9 | Nose Wrinkler | Disgust | 🤢 Disgust |
| AU10 | Upper Lip Raiser | Disgust, contempt | 🤨 Contempt |
| AU12 | Lip Corner Puller | Smile | 😄 Happiness |
| AU14 | Dimpler | Sarcasm | 😏 Sarcasm |
| AU15 | Lip Corner Depressor | Sadness | 😔 Sadness |
| AU17 | Chin Raiser | Doubt | 🤷 Doubt |
| AU20 | Lip Stretcher | Fear | 😰 Fear |
| AU23 | Lip Tightener | Anger | 😤 Anger |
| AU25 | Lips Part | Surprise | 😮 Surprise |
| AU26 | Jaw Drop | Surprise, shock | 😲 Shock |
| AU45 | Blink | Natural blink | 😌 Neutral |

## 💡 Wellness Metrics

- **📈 Stress Level**: Based on tension-related AUs (AU4, AU7, AU23)
- **😴 Fatigue**: Eye-related indicators (AU43, blink frequency)
- **🎭 Mood Score**: Emotion classification confidence
- **👁️ Engagement**: Eye gaze and attention metrics

## 🔌 API Usage

Start the Flask API server:

```bash
python -m src.api.app
```

Make requests to analyze images:

```bash
curl -X POST -F "image=@path/to/image.jpg" http://localhost:5000/analyze
```

**Example Response:**
```json
{
  "emotion": "happiness",
  "confidence": 0.87,
  "action_units": {
    "AU6": 0.9,
    "AU12": 0.8
  },
  "wellness_metrics": {
    "stress_level": 0.2,
    "fatigue": 0.1,
    "mood_score": 0.9
  }
}
```

## 🧪 Testing

Run the test suite:

```bash
pytest tests/
```

Run with coverage:

```bash
pytest tests/ --cov=src --cov-report=html
```

Run specific tests:

```bash
pytest tests/test_detector.py -v
```

## ⚙️ Configuration

Edit `src/utils/config.py` to customize:

- Detection sensitivity thresholds
- Emotion classification parameters
- Wellness scoring weights
- Output formats

## 📚 Documentation

- [📖 User Guide](docs/user_guide.md)
- [🔧 API Documentation](docs/API_documentation.md)
- [📊 FACS Reference](docs/FACS_reference.md)
- [🤝 Contributing Guidelines](CONTRIBUTING.md)
- [🛡️ Security Policy](SECURITY.md)

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **MediaPipe team** for facial landmark detection
- **OpenCV community** for computer vision tools
- **FACS research community** for facial coding standards
- **Paul Ekman's work** on facial expressions and emotions

## 📞 Support

For questions or issues, please:
1. 📚 Check the [documentation](docs/)
2. 🔍 Search existing [issues](https://github.com/Gzeu/ai-wellness-assistant-facs/issues)
3. 🆕 Create a new issue if needed
4. 💬 Join our [discussions](https://github.com/Gzeu/ai-wellness-assistant-facs/discussions)

## 🗺️ Roadmap

- [ ] **🤖 Advanced emotion recognition models**
- [ ] **📊 Real-time wellness dashboard**
- [ ] **👥 Multi-person analysis**
- [ ] **📱 Mobile app integration**
- [ ] **☁️ Cloud deployment options**
- [ ] **⌚ Integration with wearable devices**
- [ ] **🔒 Privacy-preserving techniques**
- [ ] **📈 Analytics and reporting features**

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=Gzeu/ai-wellness-assistant-facs&type=Date)](https://star-history.com/#Gzeu/ai-wellness-assistant-facs&Date)

---

<div align="center">
  <p>Made with ❤️ by <a href="https://github.com/Gzeu">George Pricop</a></p>
  <p>If this project helped you, please consider giving it a ⭐!</p>
</div>
