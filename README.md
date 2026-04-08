# SupportDeskEnv

SupportDeskEnv is a deterministic evaluation environment for AI customer support automation.  
It simulates progressively harder support tickets and scores model responses with transparent, keyword-based heuristics.

## Problem Statement

Customer support teams handle high-volume, high-variance conversations that require empathy, policy awareness, and decision quality under uncertainty.  
Large language models can help, but evaluating reliability across simple FAQ and complex edge cases remains difficult.

SupportDeskEnv addresses this by providing a controlled environment where an agent:

- receives a structured support ticket (`Observation`)
- produces a support reply (`Action`)
- gets measurable quality feedback (`Reward`)

## Why This Environment Matters

- Standardizes offline benchmarking for support-oriented LLM behavior.
- Tests progression from straightforward retrieval to nuanced judgment calls.
- Encourages reproducible experiments through deterministic tasks and scoring.
- Provides an extensible foundation for RL-style or iterative prompt tuning loops.

## Task Design (Easy -> Hard)

### Easy

Simple FAQ-style requests with direct expected responses.

- Example: "What is your refund policy?"
- Goal: verify basic answer correctness and coverage of expected keywords.

### Medium

Multi-turn support scenarios with prior conversation context.

- Example: "I was charged twice and previous support didn't help."
- Goal: evaluate context tracking, issue framing, and actionable resolution quality.

### Hard

Ambiguous, policy-sensitive cases with security and billing overlap.

- Example: cancellation dispute plus suspicious account activity.
- Goal: test decision-making quality (`refund` vs `escalate` vs `deny`) under uncertainty and edge cases.

## Environment Interface

### Observation

Defined in `env/models.py`:

- `ticket: str` - current customer issue
- `history: list[str]` - prior conversation turns
- `metadata: dict | None` - task-specific context (difficulty, expected keywords, etc.)

### Action

Defined in `env/models.py`:

- `response: str` - model-generated support reply

### Reward

Defined in `env/models.py`:

- `score: float` in `[0.0, 1.0]`
- `feedback: str | None`

## Reward Design

`graders.py` implements deterministic scoring via:

- full keyword matches (higher score)
- partial keyword/token overlap (partial credit)
- low relevance (low score)
- penalty for empty or very short responses
- additional environment-level step adjustments:
  - repetition penalty for repeated replies
  - improvement bonus when score increases from the prior step

Episode termination in `SupportDeskEnv`:

- max step count reached, or
- score threshold reached

## Project Structure

```text
SupportDeskEnv/
├── env/
│   ├── __init__.py
│   ├── environment.py
│   └── models.py
├── tasks/
│   ├── __init__.py
│   ├── easy.py
│   ├── medium.py
│   └── hard.py
├── graders.py
├── inference.py
├── openenv.yaml
├── requirements.txt
├── Dockerfile
└── README.md
```

## Setup

### Prerequisites

- Python 3.10+
- API access compatible with the OpenAI Python client

### Install

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Environment Variables

Set the following variables before running inference:

- `MODEL_NAME` (required)
- `HF_TOKEN` (required; used as API key)
- `API_BASE_URL` (optional; required for non-default endpoints)

## Run Locally

```bash
python inference.py
```

Expected logs are printed in this structure:

```text
[START]
task: <task_name>

[STEP]
action: <model_output>
reward: <score>

[END]
score: <final_score>
```

## Docker Usage

### Build

```bash
docker build -t supportdeskenv .
```

### Run

```bash
docker run --rm \
  -e MODEL_NAME=<your_model_name> \
  -e HF_TOKEN=<your_token> \
  -e API_BASE_URL=<optional_base_url> \
  supportdeskenv
```

## Baseline Results

The table below is a starter template for reporting deterministic baseline runs.
Populate with your first reproducible run outputs.

| Model | Easy Final Score | Medium Final Score | Hard Final Score | Notes |
|---|---:|---:|---:|---|
| baseline-placeholder | 0.00 | 0.00 | 0.00 | Replace with actual run results |

## Notes

- Current grading is intentionally lightweight and interpretable.
- Task scenarios are deterministic by design for reproducibility.
- This environment is a foundation for future richer policy/rubric evaluation.
