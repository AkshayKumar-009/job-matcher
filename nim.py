import os
import time
from dotenv import load_dotenv
import openai
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY"),
    timeout=60,
)
MODEL = "qwen/qwen4-35b-a3b"


def chat(**kwargs):
    """chat.completions.create with backoff on 429/5xx/timeouts."""
    for attempt in range(5):
        try:
            kwargs.setdefault("temperature", 0)
            return client.chat.completions.create(model=MODEL, **kwargs)
        except (openai.RateLimitError, openai.APITimeoutError, openai.InternalServerError) as e:
            if attempt == 4:
                raise
            time.sleep(min(5 * 2**attempt, 60))


if __name__ == "__main__":
    tools = [{"type": "function", "function": {
        "name": "search_jobs",
        "description": "Search jobs. Unset filters are ignored.",
        "parameters": {"type": "object", "properties": {
            "skills": {"type": "array", "items": {"type": "string"}},
            "remote": {"type": "boolean"},
            "min_stipend": {"type": "integer"}}}}}]
    r = chat(messages=[{"role": "user", "content": "remote python jobs paying at least 20000"}],
             tools=tools)
    msg = r.choices[0].message
    if msg.tool_calls:
        c = msg.tool_calls[0].function
        print("TOOL CALL:", c.name, c.arguments)
    else:
        print("NO TOOL CALL:", msg.content)
