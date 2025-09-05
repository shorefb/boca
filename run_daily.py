# run_daily.py
import os, yaml
from datetime import datetime
from dateutil import tz
from dotenv import load_dotenv

from src.fetchers import fetch_feed
from src.weather_tides import nws_forecast, noaa_tides
from src.curate import dedupe, shortlist, KEYWORDS_TODAY, KEYWORDS_POLICE, KEYWORDS_FOOD
from src.render import render_email
from src.senders import beehiiv_send

load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".env"))
TZ = tz.gettz(os.getenv("TIMEZONE", "America/New_York"))

# 1) fetch
feeds = yaml.safe_load(open("feeds.yaml", "r", encoding="utf-8"))
items = []
for group in feeds.values():
    for url in group:
        items += fetch_feed(url)

# 2) curate
items = dedupe(items)
today  = shortlist(items, KEYWORDS_TODAY, after_days=2)[:10]
safety = shortlist(items, KEYWORDS_POLICE, after_days=5)[:5]
food   = shortlist(items, KEYWORDS_FOOD,   after_days=30)[:6]

# 3) weather/tides (graceful fallbacks already in module)
ua = os.getenv("NWS_USER_AGENT", "boca-newsletter/1 (example@example.com)")
wx = nws_forecast(ua)

tides = []
if os.getenv("TIDES_ENABLED", "1").lower() in ("1","true","yes"):
    tides = noaa_tides()


# 4) render
ctx = {
    "date_str": datetime.now(TZ).strftime("%A, %B %d"),
    "weather": wx,
    "today": today,
    "safety": safety,
    "tides": tides,
    "food": food,
    "unsubscribe_url": "#",
    "manage_prefs_url": "#",
}
html = render_email(ctx)

# write a copy for manual review
os.makedirs("out", exist_ok=True)
with open("out/daily.html", "w", encoding="utf-8") as f:
    f.write(html)

# 5) create Beehiiv draft (soft-fail)
publish_now = os.getenv("PUBLISH_NOW", "").lower() in ("1","true","yes")
subject = f"Boca AM - {ctx['date_str']}"

try:
    resp = beehiiv_send(subject=subject, html=html, tags=["Boca AM"], publish_now=publish_now)
    print("beehiiv:", {"id": resp.get("id"), "status": resp.get("status"), "publish_now": publish_now})
except Exception as e:
    print("ERROR posting to Beehiiv:", repr(e))
    # still exit 0 so Task Scheduler doesn’t mark the job failed

if os.getenv("BEEHIIV_SEND_API", "0") != "1":
    print("Beehiiv Send API disabled; skipping API post. Draft HTML at out/daily.html")
else:
    try:
        resp = beehiiv_send(subject=subject, html=html, tags=["Boca AM"], publish_now=publish_now)
        print("beehiiv:", {"id": resp.get("id"), "status": resp.get("status"), "publish_now": publish_now})
    except Exception as e:
        print("ERROR posting to Beehiiv:", repr(e))
