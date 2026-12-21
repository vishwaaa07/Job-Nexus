import json
import os
import tempfile
import time
from pathlib import Path

# Vercel's filesystem is read-only except for /tmp, so the cache lives there.
# It is best-effort: it can disappear between invocations and that is fine.
if os.environ.get("VERCEL"):
    CACHE_FILE = Path(tempfile.gettempdir()) / "demand_cache.json"
else:
    CACHE_FILE = Path(__file__).resolve().parent.parent / "data" / "demand_cache.json"
TTL = 7 * 24 * 3600


def read_cache(key):
    try:
        entry = json.loads(CACHE_FILE.read_text(encoding="utf-8")).get(key)
    except (OSError, ValueError):
        return None
    return entry["result"] if entry and time.time() - entry["saved"] < TTL else None


def write_cache(key, result):
    try:
        data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data[key] = {"saved": time.time(), "result": result}
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass  # a failed cache write must never break the request
