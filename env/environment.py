"""Core environment definition for SupportDeskEnv."""

import random
from typing import Any

from graders import compute_reward
from tasks import EasyTask, HardTask, MediumTask

from .models import Action, Observation, Reward, State


class SupportDeskEnv:
    """Core SupportDesk environment with modular task handling."""

    def __init__(self, max_steps: int = 5) -> None:
        """Initialize the environment container."""
        self.max_steps = max_steps
        self._score_threshold = 0.9
        self._task_pool = [EasyTask, MediumTask, HardTask]
        self.current_task: Any | None = None
        self.expected_keywords: list[str] = []
        self._previous_response: str = ""
        self._difficulty: str = ""
        self._state = State(
            current_ticket="",
            conversation_history=[],
            step_count=0,
            done=False,
        )

    @property
    def conversation_history(self) -> list[str]:
        """Expose current conversation history from internal state."""
        return self._state.conversation_history

    @property
    def step_count(self) -> int:
        """Expose current step count from internal state."""
        return self._state.step_count

    def _load_task_data(self) -> tuple[str, list[str], list[str], str]:
        """Load task payload in a normalized format across difficulty levels."""
        if self.current_task is None:
            raise RuntimeError("Task is not initialized.")

        ticket = getattr(self.current_task, "ticket", "")
        history = list(getattr(self.current_task, "history", []))
        expected_keywords = list(getattr(self.current_task, "expected_keywords", []))
        difficulty = str(getattr(self.current_task, "difficulty", getattr(self.current_task, "name", "")))

        if hasattr(self.current_task, "get_task"):
            raw_data = self.current_task.get_task()
            ticket = str(raw_data[0])
            history = list(raw_data[1])
            expected_keywords = list(raw_data[2])
            difficulty = str(raw_data[3])

        return ticket, history, expected_keywords, difficulty

    def reset(self) -> Observation:
        """Select random task difficulty, reset state, and return observation."""
        task_class = random.choice(self._task_pool)
        self.current_task = task_class()
        ticket, history, expected_keywords, difficulty = self._load_task_data()
        self._difficulty = difficulty
        self.expected_keywords = expected_keywords
        self._state = State(
            current_ticket=ticket,
            conversation_history=list(history),
            step_count=0,
            done=False,
        )
        self._previous_response = ""
        return Observation(
            ticket=self._state.current_ticket,
            history=list(self._state.conversation_history),
            metadata={
                "difficulty": self._difficulty,
                "expected_keywords": list(self.expected_keywords),
            },
        )

    def step(self, action: Action) -> tuple[Observation, Reward, bool, dict[str, Any]]:
        """Apply one action, compute reward, and return transition outputs."""
        if self.current_task is None:
            raise RuntimeError("Call reset() before step().")

        response_text = action.response.strip()
        self._state.conversation_history.append(response_text)
        self._state.step_count += 1

        reward = compute_reward(
            response=response_text,
            expected_keywords=self.expected_keywords,
            previous_response=self._previous_response,
        )

        self._previous_response = response_text
        self._state.done = self._state.step_count >= self.max_steps or reward.score >= self._score_threshold

        observation = Observation(
            ticket=self._state.current_ticket,
            history=list(self._state.conversation_history),
            metadata={
                "difficulty": self._difficulty,
                "expected_keywords": list(self.expected_keywords),
            },
        )
        info = {
            "task_difficulty": self._difficulty,
            "step_count": self._state.step_count,
        }
        return observation, reward, self._state.done, info

    def state(self) -> State:
        """Return the full internal environment state."""
        return self._state.model_copy(deep=True)
