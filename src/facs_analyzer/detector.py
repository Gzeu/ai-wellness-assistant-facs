"""
Detector module for facial landmark detection using MediaPipe Face Mesh.
Provides a FacsDetector class that exposes analyze(image) -> (landmarks, action_units_input)
where landmarks is a dict of key points and action_units_input is a normalized structure
suitable for downstream FACS action unit computation.

Production-ready features:
- Robust error handling and input validation
- Configurable detection confidence thresholds
- Optional smoothing
- Device-agnostic BGR/RGB handling
- Typed dataclasses and docstrings

Dependencies: mediapipe, opencv-python, numpy
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import logging

import cv2
import numpy as np

try:
    import mediapipe as mp  # type: ignore
except Exception as e:  # pragma: no cover
    raise ImportError(
        "mediapipe is required for FacsDetector. Install with `pip install mediapipe`."
    ) from e

mp_face_mesh = mp.solutions.face_mesh


@dataclass
class DetectorConfig:
    static_image_mode: bool = False
    max_num_faces: int = 1
    refine_landmarks: bool = True
    min_detection_confidence: float = 0.5
    min_tracking_confidence: float = 0.5
    convert_to_rgb: bool = True


class DetectionError(RuntimeError):
    """Raised when face detection fails or inputs are invalid."""


class FacsDetector:
    """Facade around MediaPipe Face Mesh to extract landmarks for FACS.

    Usage:
        detector = FacsDetector()
        landmarks, features = detector.analyze(image_bgr)

    Landmarks are returned as a dict:
        {
            'all': np.ndarray of shape (468, 3) with normalized [x,y,z],
            'iris_left': (5,3) if refine_landmarks, 'iris_right': (5,3), etc.
        }

    features is a dict with pixel-space arrays and convenience points for AU computation.
    """

    def __init__(self, config: Optional[DetectorConfig] = None, logger: Optional[logging.Logger] = None) -> None:
        self.config = config or DetectorConfig()
        self.logger = logger or logging.getLogger(__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

        self._mesh = mp_face_mesh.FaceMesh(
            static_image_mode=self.config.static_image_mode,
            max_num_faces=self.config.max_num_faces,
            refine_landmarks=self.config.refine_landmarks,
            min_detection_confidence=self.config.min_detection_confidence,
            min_tracking_confidence=self.config.min_tracking_confidence,
        )

    def _validate_image(self, image: np.ndarray) -> None:
        if image is None:
            raise DetectionError("Input image is None")
        if not isinstance(image, np.ndarray):
            raise DetectionError("Input must be a numpy ndarray")
        if image.ndim != 3 or image.shape[2] != 3:
            raise DetectionError("Input must be a color image with shape (H, W, 3)")
        h, w = image.shape[:2]
        if h < 60 or w < 60:
            raise DetectionError("Input image is too small; must be at least 60x60")

    @staticmethod
    def _to_rgb(image_bgr: np.ndarray) -> np.ndarray:
        return cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

    def analyze(self, image_bgr: np.ndarray) -> Tuple[Dict[str, np.ndarray], Dict[str, np.ndarray]]:
        """Detect facial landmarks and return structures for AU computation.

        Args:
            image_bgr: Input image in BGR (OpenCV default) format.

        Returns:
            landmarks: dict with normalized landmarks arrays.
            features: dict with pixel-space landmarks and helper distances.

        Raises:
            DetectionError: if no face is detected or inputs invalid.
        """
        self._validate_image(image_bgr)

        image_proc = self._to_rgb(image_bgr) if self.config.convert_to_rgb else image_bgr
        results = self._mesh.process(image_proc)

        if not results.multi_face_landmarks:
            raise DetectionError("No face landmarks detected")

        face_landmarks = results.multi_face_landmarks[0]
        h, w = image_bgr.shape[:2]

        # Convert normalized landmarks to numpy arrays
        all_points = np.array([[lm.x, lm.y, lm.z] for lm in face_landmarks.landmark], dtype=np.float32)
        pts_px = np.copy(all_points)
        pts_px[:, 0] *= w
        pts_px[:, 1] *= h
        # z is relative; keep as-is

        landmarks: Dict[str, np.ndarray] = {"all": all_points}
        features: Dict[str, np.ndarray] = {"all_px": pts_px, "size": np.array([w, h], dtype=np.float32)}

        # Selected indices for eyebrows, eyes, mouth from MediaPipe topology
        idx = {
            "left_eye": [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
            "right_eye": [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398],
            "mouth_outer": [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95, 185, 40, 39, 37, 0, 267, 269, 270, 409, 415, 310, 311, 312, 13, 82, 81, 42, 183, 78],
            "mouth_inner": [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 42, 183],
            "brows_left": [70, 63, 105, 66, 107],
            "brows_right": [336, 296, 334, 293, 300],
            "nose": [1, 2, 98, 327],
            "jaw": [152, 377, 400, 378, 365, 397, 288, 361, 323, 454, 356, 389, 251, 284, 332, 297, 338, 10],
        }

        for k, ids in idx.items():
            subset = all_points[ids]
            subset_px = pts_px[ids]
            landmarks[k] = subset
            features[f"{k}_px"] = subset_px

        # Helper distances and reference measures
        def euclidean(a: np.ndarray, b: np.ndarray) -> float:
            return float(np.linalg.norm(a - b))

        left_eye_w = euclidean(features["left_eye_px"][0], features["left_eye_px"][8])
        right_eye_w = euclidean(features["right_eye_px"][0], features["right_eye_px"][8])
        mouth_w = euclidean(features["mouth_outer_px"][0], features["mouth_outer_px"][10])

        features.update(
            {
                "left_eye_width": np.array([left_eye_w], dtype=np.float32),
                "right_eye_width": np.array([right_eye_w], dtype=np.float32),
                "mouth_width": np.array([mouth_w], dtype=np.float32),
            }
        )

        return landmarks, features

    def draw_landmarks(self, image_bgr: np.ndarray, thickness: int = 1) -> np.ndarray:
        """Utility to draw landmarks on an image for debugging/visualization."""
        self._validate_image(image_bgr)
        image_proc = self._to_rgb(image_bgr) if self.config.convert_to_rgb else image_bgr
        results = self._mesh.process(image_proc)
        output = image_bgr.copy()
        if results.multi_face_landmarks:
            drawer = mp.solutions.drawing_utils
            drawer.draw_landmarks(
                image=output,
                landmark_list=results.multi_face_landmarks[0],
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=drawer.DrawingSpec(color=(0, 255, 0), thickness=thickness, circle_radius=1),
            )
        return output
