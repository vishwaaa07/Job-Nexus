"""Load local API settings and expose them to the backend modules."""

import os
from pathlib import Path


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def load_env_file():
    """Read simple KEY=value settings without overriding system variables."""
    if not ENV_FILE.exists():
        return

    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        name, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(name.strip(), value)


load_env_file()

LLM_BASE_URL = os.getenv(
    "LLM_BASE_URL",
    "https://api.groq.com/openai/v1",
).rstrip("/")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
JOOBLE_API_KEY = os.getenv("JOOBLE_API_KEY", "").strip()
JSEARCH_API_KEY = os.getenv("JSEARCH_API_KEY", "").strip().strip('"').strip("'")
