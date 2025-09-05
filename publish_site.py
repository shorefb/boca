import os, pathlib, datetime as dt, hashlib, re, sys
from dotenv import load_dotenv
load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".env"))

SITE = pathlib.Path("site"); ITEMS = SITE / "items"
ITEMS.mkdir(parents=True, exist_ok=True)

def sanitize_html(s: str) -> str:
    return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", s or "")

def load_daily_html() -> str:
    p = pathlib.Path("out/daily.html")
    if not p.exists():
        print("ERROR: out/daily.html not found. Run: python run_daily.py", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8")

def write_item_and_feed(html: str):
    today = dt.date.today().strftime("%Y-%m-%d")
    title = f"Boca AM — {dt.date.today():%A, %B %d}"
    guid  = hashlib.md5((title + today).encode()).hexdigest()

    # 1) archive item html
    item_path = ITEMS / f"{today}.html"
    item_path.write_text(html, encoding="utf-8")

    # 2) build/update RSS feed.xml
    feed_path = SITE / "feed.xml"
    link_base = os.getenv("SITE_BASE", "https://YOUR_GH_USERNAME.github.io/boca")
    item_url = f"{link_base}/items/{today}.html"

    existing_items_xml = ""
    if feed_path.exists():
        parts = feed_path.read_text(encoding="utf-8").split("<!--ITEMS-->")
        if len(parts) == 3:
            existing_items_xml = parts[1]

    entry = f"""
<item>
  <title>{title}</title>
  <link>{item_url}</link>
  <guid isPermaLink="false">{guid}</guid>
  <pubDate>{dt.datetime.utcnow():%a, %d %b %Y %H:%M:%S} GMT</pubDate>
  <description><![CDATA[{sanitize_html(html)}]]></description>
  <content:encoded><![CDATA[{sanitize_html(html)}]]></content:encoded>
</item>""".strip()

    items_xml = entry + "\n" + existing_items_xml
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>Boca AM (Automated)</title>
    <link>{link_base}/</link>
    <description>Automated daily Boca Raton newsletter.</description>
    <lastBuildDate>{dt.datetime.utcnow():%a, %d %b %Y %H:%M:%S} GMT</lastBuildDate>
    <!--ITEMS-->{items_xml}<!--ITEMS-->
  </channel>
</rss>"""
    feed_path.write_text(feed, encoding="utf-8")
    print("Wrote:", feed_path, "and", item_path)

if __name__ == "__main__":
    html = load_daily_html()
    write_item_and_feed(html)
