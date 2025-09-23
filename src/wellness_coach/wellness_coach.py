#!/usr/bin/env python3
"""
Wellness Coach
Provides personalized stress management recommendations based on wellness metrics,
emotion classification, and observed action units patterns.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
import datetime as _dt

from .techniques_library import TechniquesLibrary
from .recommendation_engine import RecommendationEngine, StressProfile, Recommendation


@dataclass
class CoachingReport:
    timestamp: str
    stress_level: float
    fatigue_level: float
    mood_score: float
    overall_wellness: float
    primary_emotion: str
    technique_plan: List[Recommendation]
    summary: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "stress_level": self.stress_level,
            "fatigue_level": self.fatigue_level,
            "mood_score": self.mood_score,
            "overall_wellness": self.overall_wellness,
            "primary_emotion": self.primary_emotion,
            "technique_plan": [r.to_dict() for r in self.technique_plan],
            "summary": self.summary,
        }


class WellnessCoach:
    """
    High-level coaching interface that converts raw wellness metrics into
    concrete, evidence-based action plans for stress management.
    """

    def __init__(self, techniques: Optional[TechniquesLibrary] = None,
                 engine: Optional[RecommendationEngine] = None):
        self.techniques = techniques or TechniquesLibrary()
        self.engine = engine or RecommendationEngine(self.techniques)

    def assess_and_recommend(self,
                             wellness: Dict[str, Any],
                             emotion: Dict[str, Any],
                             action_units: Optional[Dict[str, float]] = None,
                             context: Optional[Dict[str, Any]] = None) -> CoachingReport:
        """
        Build a stress profile from inputs and generate a coaching plan.
        Args:
            wellness: dict with keys stress_level, fatigue_level, mood_score, overall_wellness
            emotion: dict with keys primary_emotion, confidence, all_scores
            action_units: optional AU intensities dict
            context: optional dict (e.g., {"time_available": 5, "setting": "desk"})
        """
        context = context or {}
        profile = StressProfile(
            stress_level=float(wellness.get("stress_level", 0.0)),
            fatigue_level=float(wellness.get("fatigue_level", 0.0)),
            mood_score=float(wellness.get("mood_score", 0.0)),
            primary_emotion=str(emotion.get("primary_emotion", "neutral")),
            au_signals=action_units or {},
            time_available=int(context.get("time_available", 5)),
            setting=str(context.get("setting", "general")),
            goals=context.get("goals", []),
            sensitivity=context.get("sensitivity", "normal")
        )

        plan = self.engine.generate_recommendations(profile)
        summary = self._summarize_plan(profile, plan)

        return CoachingReport(
            timestamp=_dt.datetime.utcnow().isoformat() + "Z",
            stress_level=profile.stress_level,
            fatigue_level=profile.fatigue_level,
            mood_score=profile.mood_score,
            overall_wellness=float(wellness.get("overall_wellness", 0.0)),
            primary_emotion=profile.primary_emotion,
            technique_plan=plan,
            summary=summary
        )

    def _summarize_plan(self, profile: StressProfile, plan: List[Recommendation]) -> str:
        if not plan:
            return "No immediate intervention needed. Maintain regular mindful breaks today."
        top = plan[0]
        return (
            f"Detected {profile.primary_emotion} with stress {profile.stress_level:.1f}/10. "
            f"Recommended first step: {top.name} (~{top.duration_min} min). "
            f"Goal: {top.expected_benefit}."
        )
