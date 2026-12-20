import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.8-flash"

_raw_generate = client.models.generate_content


def _generate_with_retry(*args, **kwargs):
    for attempt in range(6):
        try:
            return _raw_generate(*args, **kwargs)
        except Exception as e:
            if attempt == 5 or not any(c in str(e) for c in ("503", "429", "500")):
                raise
            time.sleep(min(5 * 2**attempt, 60))


client.models.generate_content = _generate_with_retry


def ask(prompt: str) -> str:
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text


if __name__ == "__main__":
    print(ask("Say hello in five words."))
