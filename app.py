from __future__ import annotations

import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from env.environment import SupportDeskEnv
from env.models import Action

app = FastAPI()

env = SupportDeskEnv()
current_obs = None


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <head>
        <title>SupportDeskEnv</title>
    </head>
    <body style="font-family: Arial; max-width: 600px; margin: auto;">
        <h2>Customer Support Simulator</h2>

        <form action="/start" method="post">
            <button type="submit">Start New Ticket</button>
        </form>

        <br>

        <form action="/step" method="post">
            <input type="text" name="response" placeholder="Type your response..." style="width:80%" />
            <button type="submit">Send</button>
        </form>

        <br>

        <form action="/reset" method="post">
            <button type="submit">Reset</button>
        </form>
    </body>
    </html>
    """


@app.post("/start", response_class=HTMLResponse)
def start():
    global current_obs
    current_obs = env.reset()

    return f"""
    <h3>New Ticket:</h3>
    <p>{current_obs.ticket}</p>
    <a href="/">Back</a>
    """


@app.post("/step", response_class=HTMLResponse)
async def step(request: Request):
    global current_obs

    form = await request.form()
    user_response = form.get("response")

    action = Action(response=user_response)
    current_obs, reward, done, info = env.step(action)

    return f"""
    <h3>Agent Response:</h3>
    <p>{user_response}</p>

    <h3>Reward:</h3>
    <p>{reward.score}</p>

    <h3>Next State:</h3>
    <p>{current_obs.ticket}</p>

    <a href="/">Back</a>
    """


@app.post("/reset", response_class=HTMLResponse)
def reset():
    global current_obs
    current_obs = env.reset()

    return f"""
    <h3>Environment Reset</h3>
    <p>{current_obs.ticket}</p>
    <a href="/">Back</a>
    """