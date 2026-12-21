import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from config import JOOBLE_API_KEY, JSEARCH_API_KEY


class JobServiceError(Exception):
    pass


def request_json(url, payload=None, headers=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(url, data, {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "jobnexus/1.0", **(headers or {})})
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def search_jooble(query, where):
    location = f"{where}, India" if where else "India"
    data = request_json(f"https://jooble.org/api/{JOOBLE_API_KEY}", {"keywords": query, "location": location, "page": "1"})
    texts = [f"{job.get('title', '')}. {job.get('snippet', '')}" for job in data.get("jobs", [])]
    total = data.get("totalCount")
    return {"texts": texts, "total": int(total) if total is not None else None}


def find_jobs(node):
    if isinstance(node, list):
        if node and all(isinstance(item, dict) for item in node) and any("job_title" in item or "title" in item for item in node):
            return node
        for item in node:
            found = find_jobs(item)
            if found:
                return found
    elif isinstance(node, dict):
        for value in node.values():
            found = find_jobs(value)
            if found:
                return found
    return []


def search_jsearch(query, where):
    place = f"{where}, India" if where else "India"
    params = urlencode({"query": f"{query} jobs in {place}", "page": 1, "num_pages": 1, "country": "in"})
    if JSEARCH_API_KEY.startswith("ak_"):
        url = f"https://api.openwebninja.com/jsearch/search-v2?{params}"
        headers = {"x-api-key": JSEARCH_API_KEY}
    else:
        url = f"https://jsearch.p.rapidapi.com/search-v2?{params}"
        headers = {"x-rapidapi-key": JSEARCH_API_KEY, "x-rapidapi-host": "jsearch.p.rapidapi.com"}
    data = request_json(url, headers=headers)
    found = find_jobs(data)
    if not found:
        keys = list(data)[:8] if isinstance(data, dict) else type(data).__name__
        raise JobServiceError(f"JSearch returned no jobs. Response keys: {keys}")
    texts = [f"{job.get('job_title') or job.get('title') or ''}. {(job.get('job_description') or job.get('description') or '')[:3000]}" for job in found]
    return {"texts": texts, "total": None}


def attempt(name, search, query, where, errors):
    try:
        return search(query, where)
    except HTTPError as error:
        errors.append(f"{name} returned HTTP {error.code}: {error.read().decode('utf-8', 'ignore')[:120]}")
    except JobServiceError as error:
        errors.append(f"{name}: {error}")
    except Exception as error:
        errors.append(f"{name} failed ({type(error).__name__})")
    return None


def search_postings(query, where=None):
    if not (JOOBLE_API_KEY or JSEARCH_API_KEY):
        return None
    errors = []
    jooble = attempt("Jooble", search_jooble, query, where, errors) if JOOBLE_API_KEY else None
    jsearch = attempt("JSearch", search_jsearch, query, where, errors) if JSEARCH_API_KEY else None
    texts = (jsearch["texts"] if jsearch else []) or (jooble["texts"] if jooble else [])
    if not texts and errors:
        raise JobServiceError("; ".join(errors))
    return {"texts": texts, "total": jooble["total"] if jooble else None}
