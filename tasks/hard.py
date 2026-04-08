"""Realistic hard decision-making support task definitions."""

import random

from env.models import Action, Observation


class HardTask:
    """Complex support scenario requiring a policy-sensitive decision."""

    name: str = "hard"

    _HARD_TASKS: list[dict[str, object]] = [
        {
            "ticket": (
                "I was charged for an annual renewal yesterday. I canceled last month, "
                "but my account also shows suspicious login attempts from another country."
            ),
            "history": [
                "Customer: I canceled near the end of trial but still got billed.",
                "Support: We do not see cancellation in the system.",
                "Customer: I have a cancellation email timestamped 2 days before renewal.",
                "Support: Please share proof; refunds after renewal are usually denied.",
                "Customer: Also, someone changed my profile phone number last night.",
            ],
            "decision_type": "escalate",
            "expected_keywords": [
                "security",
                "account takeover",
                "escalate",
                "investigate",
                "billing review",
                "cancellation proof",
            ],
            "ambiguity": (
                "Billing policy suggests denial, but security compromise and valid cancellation proof "
                "suggest escalation before final decision."
            ),
            "edge_cases": [
                "Valid cancellation proof exists but billing system did not record it.",
                "Potential account compromise may invalidate recent account actions.",
                "Policy says renewal refunds are limited, but security incident changes risk.",
            ],
        },
        {
            "ticket": (
                "My order arrived damaged. I used it once for an emergency and now want a full refund "
                "after the normal return window."
            ),
            "history": [
                "Customer: The box was dented and item had scratches.",
                "Support: Returns after 30 days are usually denied.",
                "Customer: I had no alternative and had to use it once.",
                "Support: Can you share photos from delivery day?",
            ],
            "decision_type": "refund",
            "expected_keywords": [
                "apology",
                "damage evidence",
                "exception",
                "refund",
                "policy override",
            ],
            "ambiguity": (
                "Used product usually blocks refunds, but reported shipping damage and supporting proof "
                "can justify a one-time refund exception."
            ),
            "edge_cases": [
                "Damage reported late but linked to delivery condition.",
                "Product was used due to emergency need.",
                "Customer provides timestamped unboxing photos.",
            ],
        },
        {
            "ticket": (
                "I want a refund for a completed digital course because I changed my mind, "
                "but I finished 80% of the content."
            ),
            "history": [
                "Customer: I no longer need this course and want my money back.",
                "Support: Our policy limits refunds after significant consumption.",
                "Customer: That's unfair. I subscribed by mistake and forgot to cancel.",
            ],
            "decision_type": "deny",
            "expected_keywords": [
                "policy",
                "consumed content",
                "deny refund",
                "explain clearly",
                "alternative support",
            ],
            "ambiguity": (
                "Customer intent may be genuine, but high content consumption generally disqualifies refunds."
            ),
            "edge_cases": [
                "Subscription auto-renew confusion.",
                "Customer threatens chargeback.",
                "Offer partial credit versus full denial decision.",
            ],
        },
    ]

    def __init__(self) -> None:
        """Initialize a hard task instance with ambiguity and edge cases."""
        self._selected_task = random.choice(self._HARD_TASKS)
        self.ticket: str = str(self._selected_task["ticket"])
        self.history: list[str] = list(self._selected_task["history"])
        self.decision_type: str = str(self._selected_task["decision_type"])
        self.expected_keywords: list[str] = list(self._selected_task["expected_keywords"])
        self.ambiguity: str = str(self._selected_task["ambiguity"])
        self.edge_cases: list[str] = list(self._selected_task["edge_cases"])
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
                "decision_type": self.decision_type,
                "expected_keywords": list(self.expected_keywords),
                "ambiguity": self.ambiguity,
                "edge_cases": list(self.edge_cases),
            },
        )

    def validate_action(self, action: Action) -> bool:
        """Validate an action for this task."""
        return bool(action.response.strip())
