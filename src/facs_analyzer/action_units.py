"""
FACS Action Units Implementation

Facial Action Coding System (FACS) Action Unit computation utilities.
Takes landmark features from FacsDetector and computes AU intensities.
"""

from dataclasses import dataclass
from typing import Dict, Optional
import numpy as np


class ActionUnitsError(Exception):
    """Exception raised when action unit computation fails."""
    pass


@dataclass
class ActionUnitsConfig:
    """Configuration for Action Units computation."""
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


class ActionUnitsAnalyzer:
    """
    FACS Action Units analyzer that computes AU intensities from facial landmarks.
    
    Supported Action Units:
    - AU1: Inner Brow Raiser
    - AU2: Outer Brow Raiser  
    - AU4: Brow Lowerer
    - AU6: Cheek Raiser
    - AU7: Lid Tightener
    - AU9: Nose Wrinkler
    - AU10: Upper Lip Raiser
    - AU12: Lip Corner Puller
    - AU15: Lip Corner Depressor
    - AU20: Lip Stretcher
    - AU26: Jaw Drop
    """
    
    def __init__(self, config: Optional[ActionUnitsConfig] = None):
        """
        Initialize the Action Units analyzer.
        
        Args:
            config: Configuration for AU computation
        """
        self.config = config or ActionUnitsConfig()
    
    def _safe_distance(self, point1: np.ndarray, point2: np.ndarray) -> float:
        """Safely compute distance between two points."""
        if point1 is None or point2 is None:
            return 0.0
        try:
            return float(np.linalg.norm(point1 - point2))
        except Exception:
            return 0.0
    
    def _clamp(self, value: float, min_val: float, max_val: float) -> float:
        """Clamp value between min and max."""
        return max(min_val, min(max_val, value))
    
    def compute_action_units(self, landmarks: Dict[str, np.ndarray]) -> Dict[str, float]:
        """
        Compute FACS Action Units from facial landmarks.
        
        Args:
            landmarks: Dictionary containing facial landmark arrays
            
        Returns:
            Dictionary mapping AU names to intensity values (0-5 scale)
            
        Raises:
            ActionUnitsError: If required landmarks are missing
        """
        try:
            # Extract required landmarks
            if 'left_eyebrow' not in landmarks or 'right_eyebrow' not in landmarks:
                raise ActionUnitsError("Eyebrow landmarks required")
            if 'left_eye' not in landmarks or 'right_eye' not in landmarks:
                raise ActionUnitsError("Eye landmarks required")
            if 'mouth' not in landmarks:
                raise ActionUnitsError("Mouth landmarks required")
            if 'nose' not in landmarks:
                raise ActionUnitsError("Nose landmarks required")
            
            left_eyebrow = landmarks['left_eyebrow']
            right_eyebrow = landmarks['right_eyebrow']
            left_eye = landmarks['left_eye']
            right_eye = landmarks['right_eye']
            mouth = landmarks['mouth']
            nose = landmarks['nose']
            
            # Compute reference measurements
            face_width = self._safe_distance(left_eyebrow[0], right_eyebrow[4])
            if face_width == 0:
                face_width = 1.0  # Avoid division by zero
            
            # Initialize results
            action_units = {}
            
            # AU1/AU2: Inner/Outer Brow Raiser
            left_brow_height = self._safe_distance(left_eyebrow[2], left_eye[1])
            right_brow_height = self._safe_distance(right_eyebrow[2], right_eye[4])
            avg_brow_height = (left_brow_height + right_brow_height) / 2
            brow_raise_intensity = (avg_brow_height / face_width) * self.config.brow_raise_gain
            action_units['AU1_inner_brow_raiser'] = self._clamp(brow_raise_intensity, 0.0, self.config.max_intensity)
            action_units['AU2_outer_brow_raiser'] = self._clamp(brow_raise_intensity * 0.8, 0.0, self.config.max_intensity)
            
            # AU4: Brow Lowerer (inverse of brow raise)
            brow_lower_intensity = max(0, (0.5 - brow_raise_intensity)) * self.config.brow_lower_gain
            action_units['AU4_brow_lowerer'] = self._clamp(brow_lower_intensity, 0.0, self.config.max_intensity)
            
            # AU6: Cheek Raiser (approximated by eye squinting)
            left_eye_height = self._safe_distance(left_eye[1], left_eye[5])
            right_eye_height = self._safe_distance(right_eye[1], right_eye[5])
            avg_eye_height = (left_eye_height + right_eye_height) / 2
            cheek_raise_intensity = max(0, (0.3 - avg_eye_height / face_width)) * 15
            action_units['AU6_cheek_raiser'] = self._clamp(cheek_raise_intensity, 0.0, self.config.max_intensity)
            
            # AU7: Lid Tightener
            lid_tightener_intensity = max(0, (0.25 - avg_eye_height / face_width)) * self.config.lid_tightener_gain
            action_units['AU7_lid_tightener'] = self._clamp(lid_tightener_intensity, 0.0, self.config.max_intensity)
            
            # AU9: Nose Wrinkler
            nose_width = self._safe_distance(nose[3], nose[4])
            nose_wrinkle_intensity = max(0, (nose_width / face_width - 0.1)) * self.config.nose_wrinkler_gain
            action_units['AU9_nose_wrinkler'] = self._clamp(nose_wrinkle_intensity, 0.0, self.config.max_intensity)
            
            # AU10: Upper Lip Raiser
            upper_lip_height = self._safe_distance(nose[2], mouth[13])
            upper_lip_intensity = max(0, (0.4 - upper_lip_height / face_width)) * self.config.upper_lip_raise_gain
            action_units['AU10_upper_lip_raiser'] = self._clamp(upper_lip_intensity, 0.0, self.config.max_intensity)
            
            # AU12: Lip Corner Puller (smile)
            mouth_width = self._safe_distance(mouth[0], mouth[6])
            mouth_height = self._safe_distance(mouth[3], mouth[9])
            if mouth_height > 0:
                smile_ratio = mouth_width / mouth_height
                smile_intensity = max(0, (smile_ratio - 3.0)) * self.config.lip_corner_puller_gain
                action_units['AU12_lip_corner_puller'] = self._clamp(smile_intensity, 0.0, self.config.max_intensity)
            else:
                action_units['AU12_lip_corner_puller'] = 0.0
            
            # AU15: Lip Corner Depressor (frown)
            frown_intensity = max(0, (3.5 - smile_ratio)) * self.config.lip_corner_depressor_gain
            action_units['AU15_lip_corner_depressor'] = self._clamp(frown_intensity, 0.0, self.config.max_intensity)
            
            # AU20: Lip Stretcher
            lip_stretch_intensity = max(0, (mouth_width / face_width - 0.2)) * self.config.lip_stretcher_gain
            action_units['AU20_lip_stretcher'] = self._clamp(lip_stretch_intensity, 0.0, self.config.max_intensity)
            
            # AU26: Jaw Drop
            jaw_drop_intensity = max(0, (mouth_height / face_width - 0.05)) * self.config.jaw_drop_gain
            action_units['AU26_jaw_drop'] = self._clamp(jaw_drop_intensity, 0.0, self.config.max_intensity)
            
            return action_units
            
        except Exception as e:
            raise ActionUnitsError(f"Failed to compute action units: {str(e)}")
    
    def get_primary_action_units(self, action_units: Dict[str, float], threshold: float = 1.0) -> Dict[str, float]:
        """
        Get action units above threshold.
        
        Args:
            action_units: Computed action units
            threshold: Minimum intensity threshold
            
        Returns:
            Dictionary of action units above threshold
        """
        return {au: intensity for au, intensity in action_units.items() if intensity >= threshold}
