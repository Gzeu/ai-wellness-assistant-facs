"""
Main application entry point for webcam-based real-time FACS analysis.
Displays webcam feed with detected AUs and predicted emotion.
"""
from __future__ import annotations

import time
import cv2
import numpy as np

from facs_analyzer.detector import FacsDetector, DetectorConfig, DetectionError
from facs_analyzer.action_units import ActionUnitCalculator, AUConfig
from facs_analyzer.emotion_classifier import EmotionClassifier, EmotionConfig


class WebcamAnalyzer:
    def __init__(self, camera_index: int = 0):
        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open webcam at index {camera_index}")
        self.detector = FacsDetector(DetectorConfig())
        self.au_calc = ActionUnitCalculator(AUConfig())
        self.emotion = EmotionClassifier(EmotionConfig())

    def _put_text(self, img, text, org, color=(0, 255, 0)):
        cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2, cv2.LINE_AA)

    def start_realtime_analysis(self):
        try:
            while True:
                ok, frame = self.cap.read()
                if not ok:
                    break
                try:
                    landmarks, features = self.detector.analyze(frame)
                    aus = self.au_calc.compute(features)
                    emotion, conf = self.emotion.predict(aus)
                except DetectionError:
                    aus = {}
                    emotion, conf = ("no_face", 0.0)

                # Overlay info
                y = 30
                self._put_text(frame, f"Emotion: {emotion} ({conf:.2f})", (10, y)); y += 25
                for k in sorted(aus.keys()):
                    self._put_text(frame, f"{k}: {aus[k]:.2f}", (10, y), (255, 255, 0)); y += 20

                cv2.imshow("FACS Analyzer", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == 27 or key == ord('q'):
                    break
        finally:
            self.cap.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    analyzer = WebcamAnalyzer()
    analyzer.start_realtime_analysis()
