
import os

from pathlib import Path
from dotenv import load_dotenv
from groq import AsyncGroq

from contextvars import ContextVar

usage_tracker = ContextVar("usage_tracker", default=None)


def start_usage_tracking():
    return usage_tracker.set({
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "llm_calls": 0
    })


def get_usage():
    return usage_tracker.get() or {}


def stop_usage_tracking(token):
    usage_tracker.reset(token)


load_dotenv(
    Path(__file__).resolve().parents[2] / ".env"
)

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

client = AsyncGroq(
    api_key=os.environ["GROQ_API_KEY"],
    timeout=60.0,
    max_retries=2
)


async def generate_response(messages, tools=None):

    params = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_completion_tokens": 768
    }

    if tools:
        params["tools"] = tools
        params["tool_choice"] = "auto"

    response = await client.chat.completions.create(
        **params
    )

    tracker = usage_tracker.get()

    if tracker is not None:
        tracker["llm_calls"] += 1

        if response.usage:
            tracker["prompt_tokens"] += (
                response.usage.prompt_tokens or 0
            )

            tracker["completion_tokens"] += (
                response.usage.completion_tokens or 0
            )

    return response

    
