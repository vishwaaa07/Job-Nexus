import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL


class LLMUnavailable(Exception):
    pass


def build_headers():
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "jobnexus/1.0",
    }
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"
    return headers


def is_ready():
    try:
        with urlopen(Request(f"{LLM_BASE_URL}/models", headers=build_headers()), timeout=5):
            return True
    except (OSError, ValueError):
        return False


def send_chat(payload):
    request = Request(
        f"{LLM_BASE_URL}/chat/completions",
        json.dumps(payload).encode(),
        build_headers(),
    )
    with urlopen(request, timeout=120) as response:
        return json.load(response)["choices"][0]["message"]["content"]


def request_with_fallbacks(payload):
    waited = False
    while True:
        try:
            return send_chat(payload)
        except HTTPError as error:
            if error.code == 400 and ("response_format" in payload or "reasoning_effort" in payload):
                payload.pop("response_format", None)
                payload.pop("reasoning_effort", None)
            elif error.code == 429 and not waited:
                waited = True
                time.sleep(min(float(error.headers.get("retry-after") or 15), 30))
            else:
                raise


def ask_json(prompt, schema):
    payload = {
        "model": LLM_MODEL,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "user",
                "content": (
                    f"{prompt}\n\n"
                    "Reply with only a JSON object that follows this JSON schema:\n"
                    f"{json.dumps(schema)}"
                ),
            }
        ],
    }
    if "gpt-oss" in LLM_MODEL:
        payload["reasoning_effort"] = "low"
    try:
        text = request_with_fallbacks(payload)
        match = re.search(r"\{.*\}", text, re.S)
        return json.loads(match.group(0))
    except HTTPError as error:
        if error.code in (401, 403):
            raise LLMUnavailable("The model service rejected the API key. Check LLM_API_KEY.")
        if error.code == 429:
            raise LLMUnavailable("The free usage limit was reached. Wait a minute and try again, or check your daily limit.")
        detail = error.read().decode("utf-8", "ignore")[:200]
        raise LLMUnavailable(f"The model service returned HTTP {error.code}: {detail}")
    except URLError:
        raise LLMUnavailable(
            "The model service cannot be reached. "
            "Check your internet connection and LLM_BASE_URL."
        )
    except (OSError, ValueError, KeyError, IndexError, AttributeError):
        raise LLMUnavailable("The model gave an unreadable answer. Please try again.")
