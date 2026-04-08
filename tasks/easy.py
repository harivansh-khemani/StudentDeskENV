"""Deterministic easy FAQ task definitions."""

import random

from env.models import Action, Observation


class EasyTask:
    """Simple deterministic FAQ-style task for easy difficulty."""

    name: str = "easy"

    _FAQ_TASKS: list[dict[str, object]] = [
        {
            "ticket": "What is your refund policy?",
            "expected_keywords": ["refund", "30 days", "purchase"],
            "history": [],
        },
        {
            "ticket": "How long does shipping take for standard delivery?",
            "expected_keywords": ["shipping", "3 to 5 business days", "standard"],
            "history": [],
        },
        {
            "ticket": "Can I change my delivery address after placing an order?",
            "expected_keywords": ["address", "before dispatch", "support team"],
            "history": [],
        },
        {
            "ticket": "How do I reset my account password?",
            "expected_keywords": ["reset link", "email", "password"],
            "history": [],
        },
        {
            "ticket": "Do you offer international shipping?",
            "expected_keywords": ["international", "country", "shipping fee"],
            "history": [],
        },
        {
            "ticket": "Where can I download my invoice?",
            "expected_keywords": ["invoice", "billing section", "download"],
            "history": [],
        },
        {
            "ticket": "Can I cancel my order before it ships?",
            "expected_keywords": ["cancel", "before shipment", "refund"],
            "history": [],
        },
        {
            "ticket": "What payment methods do you accept?",
            "expected_keywords": ["credit card", "debit card", "digital wallet"],
            "history": [],
        },
        {
            "ticket": "How can I contact support?",
            "expected_keywords": ["support email", "chat", "business hours"],
            "history": [],
        },
    ]

    def __init__(self) -> None:
        """Initialize an easy task instance from realistic FAQs."""
        self._selected_task = random.choice(self._FAQ_TASKS)
        self.ticket: str = str(self._selected_task["ticket"])
        self.history: list[str] = list(self._selected_task["history"])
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
                "expected_keywords": list(self.expected_keywords),
            },
        )

    def validate_action(self, action: Action) -> bool:
        """Validate an action for this task."""
        return bool(action.response.strip())
