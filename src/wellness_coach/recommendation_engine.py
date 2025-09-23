#!/usr/bin/env python3
"""
Recommendation Engine
Maps stress profiles to appropriate techniques from the library.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any

from .techniques_library import TechniquesLibrary, Technique

@dataclass
class StressProfile:
    stress_level: float  # 0-10
    fatigue_level: float  # 0-10
    mood_score: float     # -5 to +5
    primary_emotion: str
    au_signals: Dict[str, float]
    time_available: int   # minutes
    setting: str          # e.g., 'desk', 'home', 'commute', 'general'
    goals: List[str]
    sensitivity: str      # 'low', 'normal', 'high'

@dataclass
class Recommendation:
    id: str
    name: str
    duration_min: int
    expected_benefit: str
    rationale: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "duration_min": self.duration_min,
            "expected_benefit": self.expected_benefit,
            "rationale": self.rationale,
        }

class RecommendationEngine:
    def __init__(self, library: TechniquesLibrary):
        self.lib = library

    def generate_recommendations(self, profile: StressProfile) -> List[Recommendation]:
        techniques = self._filter_by_context(profile)
        scored = []
        for t in techniques:
            score, rationale = self._score_technique(t, profile)
            scored.append((score, t, rationale))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [self._to_rec(t, rationale, profile) for score, t, rationale in scored[:3] if score > 0]
        return top

    def _filter_by_context(self, profile: StressProfile) -> List[Technique]:
        techniques = self.lib.all()
        # Filter by time availability
        techniques = [t for t in techniques if t.duration_min <= max(profile.time_available, 3)]
        # Basic setting constraints
        if profile.setting == 'desk':
            techniques = [t for t in techniques if 'desk-friendly' in t.tags or 'anywhere' in t.tags or 'breathing' in t.tags]
        return techniques

    def _score_technique(self, t: Technique, p: StressProfile):
        score = 0.0
        reasons = []
        # Base on stress level
        if p.stress_level >= 7:
            if 'breathing' in t.tags: score += 3; reasons.append('acute stress relief')
            if 'grounding' in t.tags: score += 2
        elif p.stress_level >= 4:
            if 'mindfulness' in t.tags: score += 2
            if 'breathing' in t.tags: score += 1
        else:
            if 'mindfulness' in t.tags: score += 1
        # Fatigue considerations
        if p.fatigue_level >= 6:
            if 'evening' in t.tags or 'body' in t.tags: score += 2; reasons.append('tension release for fatigue')
        # Emotion-specific cues
        emo = p.primary_emotion.lower()
        if emo in ('anxious', 'fear', 'surprise') or 'AU7' in p.au_signals or 'AU23' in p.au_signals:
            if 'breathing' in t.tags: score += 2; reasons.append('downshift arousal')
        if emo in ('anger',) or 'AU4' in p.au_signals:
            if 'body' in t.tags: score += 1; reasons.append('release brow/shoulder tension')
        if emo in ('sadness', 'disgust'):
            if 'mindfulness' in t.tags: score += 1; reasons.append('present-moment grounding')
        # Sensitivity
        if p.sensitivity == 'high' and 'breath holds' in ' '.join(t.steps).lower():
            score -= 1; reasons.append('avoid long holds')
        # Goals alignment
        if p.goals:
            for g in p.goals:
                if g in ('sleep',) and 'evening' in t.tags: score += 1
                if g in ('focus',) and 'breathing' in t.tags: score += 1
        rationale = ', '.join(reasons) if reasons else 'general stress reduction'
        return score, rationale

    def _to_rec(self, t: Technique, rationale: str, p: StressProfile) -> Recommendation:
        expected = 'Lower perceived stress and improve calm within minutes'
        if 'sleep' in p.goals or 'evening' in t.tags:
            expected = 'Reduce muscular tension and prepare body for rest'
        return Recommendation(
            id=t.id,
            name=t.name,
            duration_min=min(t.duration_min, p.time_available),
            expected_benefit=expected,
            rationale=rationale
        )
