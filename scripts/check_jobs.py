import sys
from pathlib import Path
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
from config import JOOBLE_API_KEY, JSEARCH_API_KEY
from jobs import search_postings

query = sys.argv[1] if len(sys.argv) > 1 else "data analyst"
where = sys.argv[2] if len(sys.argv) > 2 else None
provider = "Jooble" if JOOBLE_API_KEY else "JSearch" if JSEARCH_API_KEY else "none"
print(f"Provider: {provider}  Query: {query}  Place: {where}")
try:
    found = search_postings(query, where)
    if found is None:
        print("No key is set in this terminal.")
    else:
        print("Postings in sample:", len(found["texts"]), " Total reported:", found["total"])
        for text in found["texts"][:3]:
            print("-", text[:90])
except HTTPError as error:
    print("HTTP error:", error.code, error.read().decode("utf-8", "ignore")[:200])
except Exception as error:
    print("Failed:", type(error).__name__, error)
