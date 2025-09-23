#!/usr/bin/env python3
"""
Wellness Coach Package
Provides personalized stress management and wellness coaching based on FACS analysis.
"""

from .wellness_coach import WellnessCoach
from .techniques_library import TechniquesLibrary
from .recommendation_engine import RecommendationEngine

__version__ = "1.0.0"
__author__ = "AI Wellness Assistant Team"

__all__ = [
    'WellnessCoach',
    'TechniquesLibrary', 
    'RecommendationEngine'
]
