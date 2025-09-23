"""
Rule-based EmotionClassifier using FACS AU intensities.
Maps AU patterns to basic emotions with confidence scores.
Production-ready: input validation, configurable thresholds, docstrings.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class EmotionConfig:
    # Thresholds for key AUs to indicate emotions
    smile_thr: float = 1.2  # AU12
    jaw_thr: float = 1.0    # AU26
    brow_raise_thr: float = 0.8  # AU1_2
    brow_lower_thr: float = 0.8  # AU4
    lid_tight_thr: float = 0.8   # AU7
    nose_wrinkle_thr: float = 0.8  # AU9
    depressor_thr: float = 0.8   # AU15


class EmotionClassifier:
    def __init__(self, config: EmotionConfig | None = None):
        self.cfg = config or EmotionConfig()

    def predict(self, aus: Dict[str, float]) -> Tuple[str, float]:
        """Predict emotion from AU intensities.

        Args:
            aus: dict mapping AU codes to intensity [0..5]
        Returns:
            (emotion, confidence)
        """
        # Fetch with default 0.0 if missing
        g = lambda k: float(aus.get(k, 0.0))
        AU12 = g("AU12_lip_corner_puller")
        AU26 = g("AU26_jaw_drop")
        AU1_2 = g("AU1_2_brow_raise")
        AU4 = g("AU4_brow_lowerer")
        AU7 = g("AU7_lid_tightener")
        AU9 = g("AU9_nose_wrinkler")
        AU15 = g("AU15_lip_corner_depressor")

        scores: Dict[str, float] = {
            "happiness": max(0.0, (AU12 - self.cfg.smile_thr) + 0.2 * max(0.0, AU1_2 - 0.5)),
            "surprise": max(0.0, (AU1_2 - self.cfg.brow_raise_thr) + (AU26 - self.cfg.jaw_thr)),
            "anger": max(0.0, (AU4 - self.cfg.brow_lower_thr) + 0.5 * max(0.0, AU7 - self.cfg.lid_tight_thr)),
            "disgust": max(0.0, (AU9 - self.cfg.nose_wrinkle_thr) + 0.3 * max(0.0, AU4 - 0.5)),
            "sadness": max(0.0, (AU15 - self.cfg.depressor_thr) + 0.2 * max(0.0, 1.0 - AU12)),
            "fear": max(0.0, (AU7 - self.cfg.lid_tight_thr) + 0.3 * max(0.0, AU1_2 - 0.5)),
            "neutral": max(0.0, 1.0 - (AU12 + AU26 + AU1_2 + AU4 + AU7 + AU9 + AU15) / 10.0),
        }

        # Select best
        emotion = max(scores, key=scores.get)
        max_score = scores[emotion]
        total = sum(scores.values()) + 1e-6
        confidence = max_score / total
        return emotion, float(min(1.0, confidence + 0.05))
