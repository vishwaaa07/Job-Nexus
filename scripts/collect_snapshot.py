import json
import sys
import time
from pathlib import Path
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from database import get_catalog, initialize
from demand import skill_shares
from jobs import search_postings

initialize()
catalog, out = get_catalog(), {}
for role in catalog["roles"]:
    try:
        found = search_postings(role["name"])
    except HTTPError as error:
        sys.exit(f"The job service returned HTTP {error.code}. Check the key.")
    if not found or not found["texts"]:
        sys.exit("No postings returned. Check that a key is set in this terminal.")
    total = found["total"]
    out[role["id"]] = {
        "as_of": time.strftime("%Y-%m-%d"),
        "n_postings": total if total is not None else len(found["texts"]),
        "total_known": total is not None,
        "where": None,
        "skills": skill_shares(found["texts"], catalog["skills"]),
    }
    print(role["name"], len(found["texts"]))
    time.sleep(2)
(ROOT / "data" / "demand_snapshot.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
