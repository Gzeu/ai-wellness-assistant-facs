"""
Emotion Classification Implementation

Classifies emotions from FACS Action Units using rule-based and ML approaches.
Supports basic emotions: happiness, sadness, anger, fear, surprise, disgust, neutral.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import numpy as np
from collections import defaultdict


class EmotionClassificationError(Exception):
    """Exception raised when emotion classification fails."""
    pass


@dataclass
class EmotionClassifierConfig:
    """Configuration for emotion classification."""
    confidence_threshold: float = 0.3
    use_weighted_voting: bool = True
    
    # AU patterns for each emotion (AU name -> expected intensity range)
    emotion_patterns: Dict[str, Dict[str, Tuple[float, float]]] = None
    
    def __post_init__(self):
        if self.emotion_patterns is None:
            self.emotion_patterns = {
                'happiness': {
                    'AU6_cheek_raiser': (1.5, 5.0),
                    'AU12_lip_corner_puller': (2.0, 5.0),
                    'AU25_lips_part': (0.0, 2.0)
                },
                'sadness': {
                    'AU1_inner_brow_raiser': (1.0, 4.0),
                    'AU4_brow_lowerer': (1.0, 3.0),
                    'AU15_lip_corner_depressor': (1.5, 5.0),
                    'AU17_chin_raiser': (0.5, 3.0)
                },
                'anger': {
                    'AU4_brow_lowerer': (2.0, 5.0),
                    'AU7_lid_tightener': (1.0, 4.0),
                    'AU23_lip_tightener': (1.5, 5.0),
                    'AU24_lip_presser': (1.0, 4.0)
                },
                'fear': {
                    'AU1_inner_brow_raiser': (2.0, 5.0),
                    'AU2_outer_brow_raiser': (1.5, 5.0),
                    'AU4_brow_lowerer': (0.0, 2.0),
                    'AU5_upper_lid_raiser': (1.5, 5.0),
                    'AU20_lip_stretcher': (1.0, 4.0),
                    'AU25_lips_part': (1.0, 4.0)
                },
                'surprise': {
                    'AU1_inner_brow_raiser': (2.5, 5.0),
                    'AU2_outer_brow_raiser': (2.0, 5.0),
                    'AU5_upper_lid_raiser': (2.0, 5.0),
                    'AU26_jaw_drop': (1.5, 5.0)
                },
                'disgust': {
                    'AU9_nose_wrinkler': (2.0, 5.0),
                    'AU10_upper_lip_raiser': (1.5, 4.0),
                    'AU25_lips_part': (0.0, 2.0),
                    'AU26_jaw_drop': (0.0, 2.0)
                },
                'neutral': {
                    # Neutral has low intensities across all AUs
                    'AU1_inner_brow_raiser': (0.0, 1.5),
                    'AU4_brow_lowerer': (0.0, 1.5),
                    'AU6_cheek_raiser': (0.0, 1.0),
                    'AU12_lip_corner_puller': (0.0, 1.5),
                    'AU15_lip_corner_depressor': (0.0, 1.0)
                }
            }


@dataclass
class EmotionResult:
    """Result of emotion classification."""
    emotion: str
    confidence: float
    all_scores: Dict[str, float]
    active_aus: List[str]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary format."""
        return {
            'emotion': self.emotion,
            'confidence': self.confidence,
            'all_scores': self.all_scores,
            'active_aus': self.active_aus
        }


class EmotionClassifier:
    """
    FACS-based emotion classifier using rule-based pattern matching.
    
    Classifies emotions by matching Action Unit patterns to known emotional expressions.
    Supports the seven basic emotions plus neutral state.
    
    Emotions supported:
    - Happiness: Primarily AU6 (cheek raiser) + AU12 (lip corner puller)
    - Sadness: AU1 (inner brow raiser) + AU15 (lip corner depressor)
    - Anger: AU4 (brow lowerer) + AU7 (lid tightener) + AU23 (lip tightener)
    - Fear: AU1+AU2 (brow raisers) + AU5 (upper lid raiser) + AU20 (lip stretcher)
    - Surprise: AU1+AU2 (brow raisers) + AU5 (upper lid raiser) + AU26 (jaw drop)
    - Disgust: AU9 (nose wrinkler) + AU10 (upper lip raiser)
    - Neutral: Low activity across all AUs
    """
    
    def __init__(self, config: Optional[EmotionClassifierConfig] = None):
        """
        Initialize the emotion classifier.
        
        Args:
            config: Configuration for emotion classification
        """
        self.config = config or EmotionClassifierConfig()
        self.emotion_history: List[EmotionResult] = []
    
    def _compute_emotion_score(self, emotion: str, action_units: Dict[str, float]) -> float:
        """
        Compute score for a specific emotion based on AU pattern matching.
        
        Args:
            emotion: Name of the emotion to score
            action_units: Dictionary of AU intensities
            
        Returns:
            Score for the emotion (0-1 range)
        """
        if emotion not in self.config.emotion_patterns:
            return 0.0
        
        pattern = self.config.emotion_patterns[emotion]
        total_score = 0.0
        total_weight = 0.0
        
        for au_name, (min_val, max_val) in pattern.items():
            au_intensity = action_units.get(au_name, 0.0)
            
            # Compute how well this AU fits the expected pattern
            if min_val <= au_intensity <= max_val:
                # Perfect fit - score based on intensity within range
                if max_val > min_val:
                    fit_score = 1.0 - abs(au_intensity - (min_val + max_val) / 2) / ((max_val - min_val) / 2)
                else:
                    fit_score = 1.0
            else:
                # Poor fit - penalize based on distance from range
                if au_intensity < min_val:
                    distance = min_val - au_intensity
                else:
                    distance = au_intensity - max_val
                
                # Exponential decay for poor fits
                fit_score = max(0.0, np.exp(-distance * 0.5))
            
            # Weight by the expected maximum intensity (more important AUs get higher weight)
            weight = max_val if max_val > 0 else 1.0
            total_score += fit_score * weight
            total_weight += weight
        
        if total_weight > 0:
            return total_score / total_weight
        return 0.0
    
    def _get_active_aus(self, action_units: Dict[str, float], threshold: float = 1.0) -> List[str]:
        """
        Get list of active Action Units above threshold.
        
        Args:
            action_units: Dictionary of AU intensities
            threshold: Minimum intensity to consider AU active
            
        Returns:
            List of active AU names
        """
        return [au for au, intensity in action_units.items() if intensity >= threshold]
    
    def classify_emotion(self, action_units: Dict[str, float]) -> EmotionResult:
        """
        Classify emotion from Action Units.
        
        Args:
            action_units: Dictionary mapping AU names to intensity values
            
        Returns:
            EmotionResult containing predicted emotion and confidence
            
        Raises:
            EmotionClassificationError: If classification fails
        """
        try:
            if not action_units:
                return EmotionResult(
                    emotion='neutral',
                    confidence=0.5,
                    all_scores={'neutral': 0.5},
                    active_aus=[]
                )
            
            # Compute scores for all emotions
            emotion_scores = {}
            for emotion in self.config.emotion_patterns.keys():
                emotion_scores[emotion] = self._compute_emotion_score(emotion, action_units)
            
            # Find the emotion with the highest score
            best_emotion = max(emotion_scores, key=emotion_scores.get)
            best_score = emotion_scores[best_emotion]
            
            # If the best score is below threshold, classify as neutral
            if best_score < self.config.confidence_threshold:
                best_emotion = 'neutral'
                best_score = max(best_score, 0.3)  # Minimum confidence for neutral
            
            # Get active AUs
            active_aus = self._get_active_aus(action_units)
            
            # Create result
            result = EmotionResult(
                emotion=best_emotion,
                confidence=min(1.0, best_score),
                all_scores=emotion_scores,
                active_aus=active_aus
            )
            
            # Add to history
            self.emotion_history.append(result)
            
            # Keep only last 50 classifications
            if len(self.emotion_history) > 50:
                self.emotion_history = self.emotion_history[-50:]
            
            return result
            
        except Exception as e:
            raise EmotionClassificationError(f"Failed to classify emotion: {str(e)}")
    
    def get_emotion_probabilities(self, action_units: Dict[str, float]) -> Dict[str, float]:
        """
        Get probability distribution over all emotions.
        
        Args:
            action_units: Dictionary of AU intensities
            
        Returns:
            Dictionary mapping emotion names to probabilities
        """
        try:
            # Compute raw scores
            emotion_scores = {}
            for emotion in self.config.emotion_patterns.keys():
                emotion_scores[emotion] = self._compute_emotion_score(emotion, action_units)
            
            # Apply softmax to convert to probabilities
            scores_array = np.array(list(emotion_scores.values()))
            if np.max(scores_array) == 0:
                # All zeros - return uniform distribution
                prob = 1.0 / len(emotion_scores)
                return {emotion: prob for emotion in emotion_scores.keys()}
            
            # Softmax with temperature to avoid extreme probabilities
            temperature = 2.0
            exp_scores = np.exp(scores_array / temperature)
            probabilities = exp_scores / np.sum(exp_scores)
            
            return dict(zip(emotion_scores.keys(), probabilities))
            
        except Exception as e:
            raise EmotionClassificationError(f"Failed to compute emotion probabilities: {str(e)}")
    
    def get_dominant_emotion_trend(self, window_size: int = 10) -> Dict[str, float]:
        """
        Get the dominant emotion trend over recent classifications.
        
        Args:
            window_size: Number of recent classifications to consider
            
        Returns:
            Dictionary with dominant emotion and stability metrics
        """
        try:
            if not self.emotion_history:
                return {
                    'dominant_emotion': 'neutral',
                    'stability': 0.0,
                    'confidence': 0.5
                }
            
            # Get recent classifications
            recent = self.emotion_history[-window_size:]
            
            # Count emotion occurrences
            emotion_counts = defaultdict(int)
            total_confidence = 0.0
            
            for result in recent:
                emotion_counts[result.emotion] += 1
                total_confidence += result.confidence
            
            # Find dominant emotion
            dominant_emotion = max(emotion_counts, key=emotion_counts.get)
            dominance_ratio = emotion_counts[dominant_emotion] / len(recent)
            avg_confidence = total_confidence / len(recent)
            
            return {
                'dominant_emotion': dominant_emotion,
                'stability': dominance_ratio,
                'confidence': avg_confidence,
                'window_size': len(recent)
            }
            
        except Exception as e:
            raise EmotionClassificationError(f"Failed to compute emotion trend: {str(e)}")
