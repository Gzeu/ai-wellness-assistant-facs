#!/usr/bin/env python3
"""
Techniques Library
Evidence-based stress reduction techniques with step-by-step guidance.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List

@dataclass
class Technique:
    id: str
    name: str
    duration_min: int
    steps: List[str]
    tags: List[str]
    benefits: List[str]
    contraindications: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "duration_min": self.duration_min,
            "steps": self.steps,
            "tags": self.tags,
            "benefits": self.benefits,
            "contraindications": self.contraindications,
        }

class TechniquesLibrary:
    def __init__(self):
        self._techniques: Dict[str, Technique] = {}
        self._load_defaults()

    def _load_defaults(self):
        # 4-7-8 Breathing
        self._add(Technique(
            id="b478",
            name="4-7-8 Breathing",
            duration_min=3,
            steps=[
                "Sit comfortably, back straight.",
                "Inhale quietly through nose for 4 seconds.",
                "Hold breath for 7 seconds.",
                "Exhale audibly through mouth for 8 seconds.",
                "Repeat for 4-6 cycles.",
            ],
            tags=["breathing", "quick", "anxiety", "desk-friendly"],
            benefits=["Reduces sympathetic arousal", "Calms anxiety", "Improves focus"],
            contraindications=["Pregnancy (avoid extended breath holds)"]
        ))
        # Progressive Muscle Relaxation
        self._add(Technique(
            id="pmr",
            name="Progressive Muscle Relaxation",
            duration_min=8,
            steps=[
                "Find a comfortable seated or lying position.",
                "Starting from feet, tense muscles for 5 seconds, then release for 10 seconds.",
                "Move upward: calves, thighs, abdomen, hands, arms, shoulders, face.",
                "Breathe slowly and notice contrast between tension and relaxation.",
            ],
            tags=["body", "tension", "evening", "fatigue"],
            benefits=["Releases muscular tension", "Lowers stress hormones", "Improves sleep"],
            contraindications=["Recent muscle injury"]
        ))
        # Mindfulness (5-4-3-2-1 Grounding)
        self._add(Technique(
            id="mind_54321",
            name="Mindfulness Grounding (5-4-3-2-1)",
            duration_min=5,
            steps=[
                "Notice 5 things you can see.",
                "Notice 4 things you can feel.",
                "Notice 3 things you can hear.",
                "Notice 2 things you can smell.",
                "Notice 1 thing you can taste or recall a calming taste.",
            ],
            tags=["mindfulness", "grounding", "panic", "anywhere"],
            benefits=["Reduces rumination", "Anchors to present", "Eases overwhelm"],
            contraindications=[]
        ))

    def _add(self, t: Technique):
        self._techniques[t.id] = t

    def get(self, tech_id: str) -> Technique:
        return self._techniques[tech_id]

    def all(self) -> List[Technique]:
        return list(self._techniques.values())
