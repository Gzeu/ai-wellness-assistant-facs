"""FACS Analyzer Package

Facial Action Coding System (FACS) based facial analysis package
for emotion detection and wellness monitoring.
"""

from .detector import FacsDetector
from .action_units import ActionUnitsAnalyzer
from .emotion_classifier import EmotionClassifier
from .wellness_metrics import WellnessAnalyzer

__version__ = "1.0.0"
__author__ = "Gzeu"

__all__ = [
    "FacsDetector",
    "ActionUnitsAnalyzer",
    "EmotionClassifier",
    "WellnessAnalyzer"
]
