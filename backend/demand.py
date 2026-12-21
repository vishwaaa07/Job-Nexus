import json
import re
import time
from pathlib import Path

from jobs import JobServiceError, search_postings

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "data" / "demand_snapshot.json"
CACHE_FILE = ROOT / "data" / "demand_cache.json"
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


def skill_shares(texts, skills):
    total, lowered, found = (len(texts) or 1, [t.casefold() for t in texts], [])
    for skill in skills:
        patterns = [re.compile('(?<!\\w)' + re.escape(a.casefold()) + '(?!\\w)') for a in [skill['name'], *skill.get('aliases', [])] if len(a) >= 3]
        count = sum((1 for t in lowered if any((p.search(t) for p in patterns))))
        if count:
            found.append({'skill_id': skill['id'], 'name': skill['name'], 'share': round(count / total, 2), 'count': count})
    return sorted(found, key=lambda item: -item['share'])

def demand(role, skills, where=None):
    key = f"{role['id']}|{(where or '').casefold()}"
    cached = read_cache(key)
    if cached:
        return cached
    result, note = None, None
    try:
        found = search_postings(role["name"], where)
        if found and found["texts"]:
            total = found["total"]
            result = {
                "source": "live",
                "as_of": time.strftime("%Y-%m-%d"),
                "n_postings": total if total is not None else len(found["texts"]),
                "total_known": total is not None,
                "sample_size": len(found["texts"]),
                "where": where,
                "skills": skill_shares(found["texts"], skills),
            }
            write_cache(key, result)
        elif found is None:
            note = "No job-search key is set in the terminal that runs the backend."
        else:
            note = f"The job service returned no postings for {role['name']}" + (f" in {where}." if where else ".")
    except JobServiceError as error:
        note = f"{error}."
    except Exception as error:
        note = f"The job request failed ({type(error).__name__})."
    if result is None and SNAPSHOT.exists():
        snap = json.loads(SNAPSHOT.read_text(encoding="utf-8")).get(role["id"])
        if snap:
            result = {"source": "snapshot", **snap, "note": note}
    if result is None:
        result = {"source": "none", "n_postings": 0, "skills": [], "note": note}
    return result
