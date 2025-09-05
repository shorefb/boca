# publish_site.py
import os, pathlib, datetime as dt, hashlib, re
from dotenv import load_dotenv

# load env
load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".env"))

SITE = pathlib.Path("site")
ITEMS = SITE / "items"
ITEMS.mkdir(parents=True, exist_ok=True)

def sanitize_html(s: str) -> str:
    # Beehiiv allows HTML via HTML Snippet, but RSS needs CDATA-safe content.
    # Strip problematic control chars; wrap in CDATA below.
    return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", s)

def write_item_and_update_feed(html: str):
    today = dt.date.today().strftime("%Y-%m-%d")
    title = f"Boca AM — {dt.date.today():%A, %B %d}"
    guid  = hashlib.md5((title + today).encode()).hexdigest()

    # 1) write the html file for archival
    item_path = ITEMS / f"{today}.html"
    item_path.write_text(html, encoding="utf-8")

    # 2) build or update feed.xml (simple 1-file RSS)
    feed_path = SITE / "feed.xml"
    link_base = os.getenv("SITE_BASE", "https://YOUR_GH_USERNAME.github.io/boca")  # set later
    item_url = f"{link_base}/items/{today}.html"

    # Load existing items (very lightweight)
    existing = []
    if feed_path.exists():
        existing = feed_path.read_text(encoding="utf-8").split("<!--ITEMS-->")
        # existing[1] contains serialized items if previously written
    items_xml = ""
    if len(existing) == 3:
        items_xml = existing[1]

    # prepend today
    item_block = f"""
<item>
  <title>{title}</title>
  <link>{item_url}</link>
  <guid isPermaLink="false">{guid}</guid>
  <pubDate>{dt.datetime.utcnow():%a, %d %b %Y %H:%M:%S} GMT</pubDate>
  <description><![CDATA[{sanitize_html(html)}]]></description>
  <content:encoded><![CDATA[{sanitize_html(html)}]]></content:encoded>
</item>""".strip()

    items_xml = item_block + "\n" + items_xml

    # write full feed
    feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>Boca AM (Automated)</title>
    <link>{link_base}/</link>
    <description>Automated daily Boca Raton newsletter.</description>
    <lastBuildDate>{dt.datetime.utcnow():%a, %d %b %Y %H:%M:%S} GMT</lastBuildDate>
    <!--ITEMS-->{items_xml}<!--ITEMS-->
  </channel>
</rss>
"""
    feed_path.write_text(feed_xml, encoding="utf-8")
    print("Wrote:", feed_path, "and", item_path)

if __name__ == "__main__":
    # render today’s HTML by reusing your pipeline
    from run_daily import html  # imports the html we already built in run_daily.py
    write_item_and_update_feed(html)
