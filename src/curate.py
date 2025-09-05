import hashlib
from datetime import datetime, timedelta

# keyword sets
KEYWORDS_TODAY = ["boca", "mizner", "library", "council", "board", "hearing", "downtown"]
KEYWORDS_POLICE = ["police", "safety", "investigate", "arrest", "traffic"]
KEYWORDS_FOOD   = ["restaurant", "opening", "bar", "cafe", "kitchen"]

def dedupe(items):
    """
    Remove duplicates by hashing title+link.
    """
    seen, out = set(), []
    for it in items:
        key = hashlib.md5((it.get("title","") + it.get("link","")).encode()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out

def shortlist(items, contains=None, after_days=1):
    """
    Filter items by keyword list and recency.
    """
    now = datetime.now(items[0]["date"].tzinfo) if items else datetime.now()
    rows = []
    for it in items:
        title = it.get("title","").lower()
        if contains and not any(k in title for k in contains):
            continue
        if (now - it["date"]).days > after_days:
            continue
        rows.append(it)
    return rows
