"""Local inference runner for SupportDeskEnv."""

from __future__ import annotations

import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PARENT_DIR = _THIS_DIR.parent

for _p in (_THIS_DIR, _PARENT_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import os

from openai import OpenAI

from env.environment import SupportDeskEnv
from env.models import Action
from tasks import EasyTask, HardTask, MediumTask


def _dummy_response(task_name: str, step_index: int) -> str:
    """Generate deterministic placeholder responses."""
    return f"Step {step_index + 1} response for {task_name} task. Thank you."


def _model_response(client: OpenAI, ticket: str, task_name: str, step_index: int) -> str:
    """Call OpenAI-compatible API with safe fallback."""
    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=[
                {"role": "system", "content": "You are a helpful customer support agent."},
                {"role": "user", "content": ticket},
            ],
        )
        response_text = response.choices[0].message.content
        if not response_text:
            return _dummy_response(task_name, step_index)
        return " ".join(response_text.splitlines()).strip()
    except Exception:
        return _dummy_response(task_name, step_index)


def run_inference() -> None:
    """Run inference over all task difficulties."""
    client = OpenAI(
        base_url=os.getenv("API_BASE_URL"),
        api_key=os.getenv("HF_TOKEN"),
    )

    task_plan = [
        ("easy", EasyTask),
        ("medium", MediumTask),
        ("hard", HardTask),
    ]
    steps_per_task = 3

    for task_name, task_class in task_plan:
        env = SupportDeskEnv(max_steps=5)
        env._task_pool = [task_class]
        observation = env.reset()
        done = False
        final_score = 0.0

        print("[START]")
        print(f"task: {task_name}")
        print()

        for step_index in range(steps_per_task):
            if done:
                break
            response_text = _model_response(client, observation.ticket, task_name, step_index)
            observation, reward, done, _info = env.step(Action(response=response_text))
            final_score = reward.score

            print("[STEP]")
            print(f"action: {response_text}")
            print(f"reward: {reward.score}")
            print()

        print("[END]")
        print(f"score: {final_score}")
        print()


if __name__ == "__main__":
    run_inference()
