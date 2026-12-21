import json
import time
from pathlib import Path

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
    CACHE_FILE.write_text(json.dumps(data), encoding="utf-8")
