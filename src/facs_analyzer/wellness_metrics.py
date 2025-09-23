"""
Wellness Metrics Implementation

Computes wellness indicators from FACS Action Units and emotions.
Provides stress levels, fatigue indicators, and overall wellness scores.
"""

from dataclasses import dataclass
from typing import Dict, Optional, List, Tuple
import numpy as np
from datetime import datetime, timedelta


class WellnessError(Exception):
    """Exception raised when wellness computation fails."""
    pass


@dataclass
class WellnessConfig:
    """Configuration for wellness metrics computation."""
    stress_weight: float = 0.4
    fatigue_weight: float = 0.3
    mood_weight: float = 0.3
    
    # Action Units weights for stress computation
    stress_aus: Dict[str, float] = None
    
    # Action Units weights for fatigue computation
    fatigue_aus: Dict[str, float] = None
    
    def __post_init__(self):
        if self.stress_aus is None:
            self.stress_aus = {
                'AU4_brow_lowerer': 0.3,
                'AU7_lid_tightener': 0.2,
                'AU23_lip_tightener': 0.2,
                'AU14_dimpler': 0.1,
                'AU15_lip_corner_depressor': 0.2
            }
        
        if self.fatigue_aus is None:
            self.fatigue_aus = {
                'AU7_lid_tightener': 0.4,
                'AU43_eye_closure': 0.3,
                'AU45_blink': 0.2,
                'AU26_jaw_drop': 0.1
            }


@dataclass
class WellnessMetrics:
    """Container for wellness metric results."""
    stress_level: float  # 0-10 scale
    fatigue_level: float  # 0-10 scale
    mood_score: float  # -5 to +5 scale
    overall_wellness: float  # 0-10 scale
    timestamp: datetime
    confidence: float  # 0-1 scale
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary format."""
        return {
            'stress_level': self.stress_level,
            'fatigue_level': self.fatigue_level,
            'mood_score': self.mood_score,
            'overall_wellness': self.overall_wellness,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat()
        }


class WellnessAnalyzer:
    """
    Wellness metrics analyzer that computes wellness indicators from
    FACS Action Units and emotion classifications.
    
    Metrics computed:
    - Stress Level: Based on tension-related AUs (0-10 scale)
    - Fatigue Level: Based on eye-related and mouth indicators (0-10 scale)
    - Mood Score: Based on emotion classification confidence (-5 to +5 scale)
    - Overall Wellness: Weighted combination of above metrics (0-10 scale)
    """
    
    def __init__(self, config: Optional[WellnessConfig] = None):
        """
        Initialize the wellness analyzer.
        
        Args:
            config: Configuration for wellness computation
        """
        self.config = config or WellnessConfig()
        self.history: List[WellnessMetrics] = []
    
    def compute_stress_level(self, action_units: Dict[str, float]) -> Tuple[float, float]:
        """
        Compute stress level from action units.
        
        Args:
            action_units: Dictionary of action unit intensities
            
        Returns:
            Tuple of (stress_level, confidence)
        """
        try:
            stress_score = 0.0
            total_weight = 0.0
            
            for au_name, weight in self.config.stress_aus.items():
                if au_name in action_units:
                    # Normalize AU intensity (0-5) to contribution (0-1)
                    au_contribution = min(action_units[au_name] / 5.0, 1.0)
                    stress_score += au_contribution * weight
                    total_weight += weight
            
            if total_weight > 0:
                stress_level = (stress_score / total_weight) * 10.0  # Scale to 0-10
                confidence = min(total_weight / sum(self.config.stress_aus.values()), 1.0)
            else:
                stress_level = 0.0
                confidence = 0.0
            
            return stress_level, confidence
            
        except Exception as e:
            raise WellnessError(f"Failed to compute stress level: {str(e)}")
    
    def compute_fatigue_level(self, action_units: Dict[str, float]) -> Tuple[float, float]:
        """
        Compute fatigue level from action units.
        
        Args:
            action_units: Dictionary of action unit intensities
            
        Returns:
            Tuple of (fatigue_level, confidence)
        """
        try:
            fatigue_score = 0.0
            total_weight = 0.0
            
            for au_name, weight in self.config.fatigue_aus.items():
                if au_name in action_units:
                    # Normalize AU intensity (0-5) to contribution (0-1)
                    au_contribution = min(action_units[au_name] / 5.0, 1.0)
                    fatigue_score += au_contribution * weight
                    total_weight += weight
            
            if total_weight > 0:
                fatigue_level = (fatigue_score / total_weight) * 10.0  # Scale to 0-10
                confidence = min(total_weight / sum(self.config.fatigue_aus.values()), 1.0)
            else:
                fatigue_level = 0.0
                confidence = 0.0
            
            return fatigue_level, confidence
            
        except Exception as e:
            raise WellnessError(f"Failed to compute fatigue level: {str(e)}")
    
    def compute_mood_score(self, emotion: str, emotion_confidence: float) -> Tuple[float, float]:
        """
        Compute mood score from emotion classification.
        
        Args:
            emotion: Detected emotion name
            emotion_confidence: Confidence of emotion detection (0-1)
            
        Returns:
            Tuple of (mood_score, confidence)
        """
        try:
            # Map emotions to mood scores (-5 to +5)
            emotion_mood_map = {
                'happiness': 4.0,
                'joy': 4.5,
                'surprise': 1.0,
                'neutral': 0.0,
                'sadness': -3.0,
                'anger': -4.0,
                'fear': -3.5,
                'disgust': -2.5,
                'contempt': -2.0
            }
            
            # Get base mood score
            base_mood = emotion_mood_map.get(emotion.lower(), 0.0)
            
            # Scale by confidence
            mood_score = base_mood * emotion_confidence
            
            return mood_score, emotion_confidence
            
        except Exception as e:
            raise WellnessError(f"Failed to compute mood score: {str(e)}")
    
    def compute_overall_wellness(self, stress_level: float, fatigue_level: float, 
                               mood_score: float) -> float:
        """
        Compute overall wellness score.
        
        Args:
            stress_level: Stress level (0-10)
            fatigue_level: Fatigue level (0-10)
            mood_score: Mood score (-5 to +5)
            
        Returns:
            Overall wellness score (0-10)
        """
        try:
            # Invert stress and fatigue (lower is better for wellness)
            stress_wellness = max(0, 10 - stress_level)
            fatigue_wellness = max(0, 10 - fatigue_level)
            
            # Normalize mood score to 0-10 scale
            mood_wellness = (mood_score + 5) * 2  # Map -5:+5 to 0:10
            mood_wellness = max(0, min(10, mood_wellness))
            
            # Weighted combination
            overall_wellness = (
                stress_wellness * self.config.stress_weight +
                fatigue_wellness * self.config.fatigue_weight +
                mood_wellness * self.config.mood_weight
            )
            
            return max(0, min(10, overall_wellness))
            
        except Exception as e:
            raise WellnessError(f"Failed to compute overall wellness: {str(e)}")
    
    def analyze_wellness(self, action_units: Dict[str, float], 
                        emotion: str, emotion_confidence: float) -> WellnessMetrics:
        """
        Perform comprehensive wellness analysis.
        
        Args:
            action_units: Dictionary of action unit intensities
            emotion: Detected emotion name
            emotion_confidence: Confidence of emotion detection
            
        Returns:
            WellnessMetrics object containing all computed metrics
        """
        try:
            # Compute individual metrics
            stress_level, stress_confidence = self.compute_stress_level(action_units)
            fatigue_level, fatigue_confidence = self.compute_fatigue_level(action_units)
            mood_score, mood_confidence = self.compute_mood_score(emotion, emotion_confidence)
            
            # Compute overall wellness
            overall_wellness = self.compute_overall_wellness(stress_level, fatigue_level, mood_score)
            
            # Compute overall confidence
            overall_confidence = np.mean([stress_confidence, fatigue_confidence, mood_confidence])
            
            # Create metrics object
            metrics = WellnessMetrics(
                stress_level=stress_level,
                fatigue_level=fatigue_level,
                mood_score=mood_score,
                overall_wellness=overall_wellness,
                timestamp=datetime.now(),
                confidence=overall_confidence
            )
            
            # Add to history
            self.history.append(metrics)
            
            # Keep only last 100 measurements
            if len(self.history) > 100:
                self.history = self.history[-100:]
            
            return metrics
            
        except Exception as e:
            raise WellnessError(f"Failed to analyze wellness: {str(e)}")
    
    def get_wellness_trend(self, hours: int = 24) -> Dict[str, List[float]]:
        """
        Get wellness trend over specified time period.
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary containing trend data for each metric
        """
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            recent_metrics = [m for m in self.history if m.timestamp >= cutoff_time]
            
            if not recent_metrics:
                return {
                    'timestamps': [],
                    'stress_levels': [],
                    'fatigue_levels': [],
                    'mood_scores': [],
                    'overall_wellness': []
                }
            
            return {
                'timestamps': [m.timestamp.isoformat() for m in recent_metrics],
                'stress_levels': [m.stress_level for m in recent_metrics],
                'fatigue_levels': [m.fatigue_level for m in recent_metrics],
                'mood_scores': [m.mood_score for m in recent_metrics],
                'overall_wellness': [m.overall_wellness for m in recent_metrics]
            }
            
        except Exception as e:
            raise WellnessError(f"Failed to get wellness trend: {str(e)}")
    
    def get_wellness_summary(self, hours: int = 24) -> Dict[str, float]:
        """
        Get summary statistics for wellness metrics.
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary containing summary statistics
        """
        try:
            trend_data = self.get_wellness_trend(hours)
            
            if not trend_data['stress_levels']:
                return {
                    'avg_stress': 0.0,
                    'avg_fatigue': 0.0,
                    'avg_mood': 0.0,
                    'avg_wellness': 0.0,
                    'measurements_count': 0
                }
            
            return {
                'avg_stress': np.mean(trend_data['stress_levels']),
                'avg_fatigue': np.mean(trend_data['fatigue_levels']),
                'avg_mood': np.mean(trend_data['mood_scores']),
                'avg_wellness': np.mean(trend_data['overall_wellness']),
                'measurements_count': len(trend_data['stress_levels'])
            }
            
        except Exception as e:
            raise WellnessError(f"Failed to get wellness summary: {str(e)}")
