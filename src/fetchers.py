import feedparser, html
from datetime import datetime
from dateutil import tz

TZ = tz.gettz("America/New_York")

def fetch_feed(url, limit=50):
    f = feedparser.parse(url)
    items = []
    for e in f.entries[:limit]:
        title = (e.get("title") or "").strip()
        link  = e.get("link") or ""
        summary = html.unescape((e.get("summary") or "").strip())
        published = e.get("published_parsed") or e.get("updated_parsed")
        date = datetime(*published[:6], tzinfo=TZ) if published else datetime.now(TZ)
        items.append({
            "title": title,
            "link": link,
            "summary": summary,
            "date": date,
            "source": f.feed.get("title", "")
        })
    return items
