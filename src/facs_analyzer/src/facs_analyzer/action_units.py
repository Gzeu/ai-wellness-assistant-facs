"""
FACS Action Units computation utilities.
Takes landmark features from FacsDetector and computes AU intensities (0..5 scale).

Production-ready features:
- Geometric ratios normalized by inter-feature distances
- Clamped outputs with configurable gains
- Safe handling when features are missing
- Documented AU mappings
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple
import numpy as np


class AUComputationError(RuntimeError):
    pass


@dataclass
class AUConfig:
    # Gains scale raw geometric signals to AU intensities
    brow_raise_gain: float = 12.0
    brow_lower_gain: float = 10.0
    lid_tightener_gain: float = 8.0
    upper_lip_raise_gain: float = 10.0
    lip_corner_puller_gain: float = 10.0
    lip_corner_depressor_gain: float = 10.0
    jaw_drop_gain: float = 8.0
    lip_stretcher_gain: float = 10.0
    nose_wrinkler_gain: float = 12.0

    max_intensity: float = 5.0


def _safe_dist(a: np.ndarray, b: np.ndarray) -> float:
    if a is None or b is None:
        return 0.0
    return float(np.linalg.norm(a - b))


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


class ActionUnitCalculator:
    """Compute a subset of FACS AUs from pixel-space features.

    Expected features keys (from FacsDetector):
      - left_eye_px, right_eye_px, brows_left_px, brows_right_px
      - mouth_outer_px, mouth_inner_px, nose_px
      - left_eye_width, right_eye_width, mouth_width, size
    """

    def __init__(self, config: AUConfig | None = None):
        self.cfg = config or AUConfig()

    def _require(self, features: Dict[str, np.ndarray], key: str) -> np.ndarray:
        if key not in features:
            raise AUComputationError(f"Missing feature: {key}")
        return features[key]

    def compute(self, features: Dict[str, np.ndarray]) -> Dict[str, float]:
        # Required references
        size = self._require(features, "size")
        mouth_w = float(self._require(features, "mouth_width")[0]) + 1e-6
        le_w = float(self._require(features, "left_eye_width")[0]) + 1e-6
        re_w = float(self._require(features, "right_eye_width")[0]) + 1e-6
        norm_face = float(max(size[0], size[1])) + 1e-6

        left_eye = self._require(features, "left_eye_px")
        right_eye = self._require(features, "right_eye_px")
        brows_l = self._require(features, "brows_left_px")
        brows_r = self._require(features, "brows_right_px")
        mouth_outer = self._require(features, "mouth_outer_px")
        mouth_inner = self._require(features, "mouth_inner_px")
        nose = self._require(features, "nose_px")

        # Reference points
        eyeL_top = left_eye[3]; eyeL_bot = left_eye[13]
        eyeR_top = right_eye[10]; eyeR_bot = right_eye[4]
        browL_mid = brows_l[2]; browR_mid = brows_r[2]
        eyeL_center = left_eye.mean(axis=0)
        eyeR_center = right_eye.mean(axis=0)
        mouth_top = mouth_inner[13]
        mouth_bot = mouth_inner[3]
        mouth_left = mouth_outer[0]
        mouth_right = mouth_outer[10]
        nose_tip = nose[0]

        # Normalizations
        eyeL_open = _safe_dist(eyeL_top, eyeL_bot) / le_w
        eyeR_open = _safe_dist(eyeR_top, eyeR_bot) / re_w
        mouth_open = _safe_dist(mouth_top, mouth_bot) / mouth_w
        browL_raise = (eyeL_center[1] - browL_mid[1]) / norm_face
        browR_raise = (eyeR_center[1] - browR_mid[1]) / norm_face
        lip_stretch = _safe_dist(mouth_left, mouth_right) / mouth_w
        jaw_drop = mouth_open
        nose_wrinkle = _safe_dist(nose_tip, mouth_top) / norm_face

        # Map to AU intensities
        au: Dict[str, float] = {}
        # AU1/2 Inner/Outer Brow Raiser (approx combined)
        au12_brow_raise = (browL_raise + browR_raise) * 0.5 * self.cfg.brow_raise_gain
        au["AU1_2_brow_raise"] = _clamp(au12_brow_raise, 0.0, self.cfg.max_intensity)
        # AU4 Brow Lowerer (inverse of raise vs eye center)
        brow_lower_raw = (-(browL_raise + browR_raise) * 0.5) * self.cfg.brow_lower_gain
        au["AU4_brow_lowerer"] = _clamp(brow_lower_raw, 0.0, self.cfg.max_intensity)
        # AU7 Lid Tightener (inverse of eye openness)
        lid_tight_raw = (2.0 - (eyeL_open + eyeR_open)) * 0.5 * self.cfg.lid_tightener_gain
        au["AU7_lid_tightener"] = _clamp(lid_tight_raw, 0.0, self.cfg.max_intensity)
        # AU10 Upper Lip Raiser (mouth top elevation vs nose)
        upper_lip_raw = (nose_wrinkle) * self.cfg.upper_lip_raise_gain
        au["AU10_upper_lip_raiser"] = _clamp(upper_lip_raw, 0.0, self.cfg.max_intensity)
        # AU12 Lip Corner Puller (smile width)
        smile_raw = (lip_stretch - 1.0) * self.cfg.lip_corner_puller_gain
        au["AU12_lip_corner_puller"] = _clamp(smile_raw, 0.0, self.cfg.max_intensity)
        # AU15 Lip Corner Depressor (inverse of smile width small heuristic)
        depress_raw = max(0.0, 1.0 - lip_stretch) * self.cfg.lip_corner_depressor_gain
        au["AU15_lip_corner_depressor"] = _clamp(depress_raw, 0.0, self.cfg.max_intensity)
        # AU26 Jaw Drop (mouth opening)
        jaw_raw = jaw_drop * self.cfg.jaw_drop_gain
        au["AU26_jaw_drop"] = _clamp(jaw_raw, 0.0, self.cfg.max_intensity)
        # AU20 Lip Stretcher (horizontal stretch beyond baseline)
        stretch_raw = (lip_stretch - 1.0) * self.cfg.lip_stretcher_gain
        au["AU20_lip_stretcher"] = _clamp(stretch_raw, 0.0, self.cfg.max_intensity)
        # AU9 Nose Wrinkler (proxy using nose-mouth distance change)
        nose_raw = (1.0 - nose_wrinkle) * self.cfg.nose_wrinkler_gain
        au["AU9_nose_wrinkler"] = _clamp(nose_raw, 0.0, self.cfg.max_intensity)

        return au
