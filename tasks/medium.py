"""Realistic medium multi-turn support task definitions."""

import random

from env.models import Action, Observation


class MediumTask:
    """Multi-turn customer support task with prior conversation context."""

    name: str = "medium"

    _MEDIUM_TASKS: list[dict[str, object]] = [
        {
            "ticket": "I was charged twice and previous support didn't help.",
            "history": [
                "Customer: I see two charges for one order on my card.",
                "Support: Please wait 3-5 days and check again.",
                "Customer: It's been a week and both charges are still posted.",
            ],
            "emotional_tone": "frustrated",
            "expected_keywords": [
                "duplicate charge",
                "apology",
                "refund",
                "investigate",
                "timeline",
            ],
        },
        {
            "ticket": "My package says delivered, but I never received it.",
            "history": [
                "Customer: Tracking says delivered at 2 PM, but nothing is here.",
                "Support: Please check with neighbors.",
                "Customer: I already did that. Nobody has it, and this is urgent.",
            ],
            "emotional_tone": "frustrated",
            "expected_keywords": [
                "apology",
                "carrier investigation",
                "replacement",
                "claim",
                "timeline",
            ],
        },
        {
            "ticket": "I upgraded my plan but premium features are still locked.",
            "history": [
                "Customer: I paid for upgrade this morning.",
                "Support: We do not see payment yet.",
                "Customer: My card was charged and I sent screenshot already.",
            ],
            "emotional_tone": "frustrated",
            "expected_keywords": [
                "verify payment",
                "manual activation",
                "escalate billing",
                "temporary access",
                "follow-up",
            ],
        },
    ]

    def __init__(self) -> None:
        """Initialize a medium task instance with contextual history."""
        self._selected_task = random.choice(self._MEDIUM_TASKS)
        self.ticket: str = str(self._selected_task["ticket"])
        self.history: list[str] = list(self._selected_task["history"])
        self.emotional_tone: str = str(self._selected_task["emotional_tone"])
        self.expected_keywords: list[str] = list(self._selected_task["expected_keywords"])
        self.difficulty: str = self.name

    def get_task(self) -> tuple[str, list[str], list[str], str]:
        """Return ticket, history, expected keywords, and difficulty."""
        return self.ticket, list(self.history), list(self.expected_keywords), self.difficulty

    def build_initial_observation(self) -> Observation:
        """Create an initial observation for the task."""
        return Observation(
            ticket=self.ticket,
            history=list(self.history),
            metadata={
                "difficulty": self.difficulty,
                "emotional_tone": self.emotional_tone,
                "expected_keywords": list(self.expected_keywords),
            },
        )

    def validate_action(self, action: Action) -> bool:
        """Validate an action for this task."""
        return bool(action.response.strip())
