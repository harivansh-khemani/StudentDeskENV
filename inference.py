from __future__ import annotations

import os
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PARENT_DIR = _THIS_DIR.parent
for _p in (_THIS_DIR, _PARENT_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from openai import OpenAI

from env.environment import SupportDeskEnv
from env.models import Action

client = OpenAI(
    base_url=os.getenv("API_BASE_URL"),
    api_key=os.getenv("HF_TOKEN")
)

def run_inference():
    env = SupportDeskEnv()

    tasks = ["easy", "medium", "hard"]

    for task in tasks:
        print("[START]")
        print(f"task: {task}\n")

        obs = env.reset()

        total_score = 0
        steps = 0

        for _ in range(3):

            try:
                response = client.chat.completions.create(
                    model=os.getenv("MODEL_NAME"),
                    messages=[
                        {"role": "system", "content": "You are a helpful customer support agent."},
                        {
                            "role": "user",
                            "content": f"""
Customer Ticket:
{obs.ticket}

Conversation History:
{obs.history}

Respond professionally, follow policy, and resolve the issue clearly.
"""
                        }
                    ]
                )

                response_text = response.choices[0].message.content

            except Exception as e:
                print("API error:", e)
                response_text = "We are sorry for the issue. Please check our policy."

            action = Action(response=response_text)

            obs, reward, done, info = env.step(action)

            print("[STEP]")
            print(f"action: {response_text}")
            print(f"reward: {reward.score}\n")

            total_score += reward.score
            steps += 1

            if done:
                break

        final_score = total_score / steps if steps > 0 else 0

        print("[END]")
        print(f"score: {final_score}\n")


if __name__ == "__main__":
    run_inference()