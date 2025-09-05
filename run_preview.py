import os, yaml
from datetime import datetime
from dateutil import tz
from dotenv import load_dotenv
from src.fetchers import fetch_feed
from src.weather_tides import nws_forecast, noaa_tides
from src.curate import dedupe, shortlist, KEYWORDS_TODAY, KEYWORDS_POLICE, KEYWORDS_FOOD
from src.render import render_email

load_dotenv()
TZ = tz.gettz(os.getenv("TIMEZONE", "America/New_York"))

# 1) fetch
feeds = yaml.safe_load(open("feeds.yaml", "r", encoding="utf-8"))
items = []
for group in feeds.values():
    for url in group:
        items += fetch_feed(url)

# 2) curate
items = dedupe(items)
today = shortlist(items, KEYWORDS_TODAY, after_days=2)[:10]
safety = shortlist(items, KEYWORDS_POLICE, after_days=5)[:5]
food   = shortlist(items, KEYWORDS_FOOD,   after_days=30)[:6]

# 3) weather & tides
user_agent = os.getenv("NWS_USER_AGENT", "boca-newsletter/1 (example@example.com)")
wx = nws_forecast(user_agent)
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

# 5) write preview
os.makedirs("out", exist_ok=True)
with open("out/preview.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Preview written to out/preview.html")
