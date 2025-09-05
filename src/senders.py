import os, requests
from typing import List, Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BEEHIIV_BASE = "https://api.beehiiv.com/v2"

class BeehiivError(RuntimeError): ...
class MailchimpError(RuntimeError): ...

def _session() -> requests.Session:
    retries = Retry(
        total=4, connect=4, read=4,
        backoff_factor=0.7,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET","POST"],
        raise_on_status=False,
    )
    s = requests.Session()
    s.trust_env = False  # ignore system proxies that can MITM TLS
    s.headers.update({
        # Some WAFs dislike custom UAs. Use a boring browser-ish UA.
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AutoBoca/1",
        "Connection": "close",
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    s.mount("https://", HTTPAdapter(max_retries=retries, pool_maxsize=2))
    s.mount("http://", HTTPAdapter(max_retries=retries, pool_maxsize=2))
    return s

def beehiiv_create_post(api_key: str, publication_id: str,
                        subject: str, html: str,
                        tags: Optional[List[str]] = None,
                        status: str = "draft"):
    s = _session()
    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {"title": subject, "html_body": html, "status": status}
    if tags: payload["tags"] = tags
    url = f"{BEEHIIV_BASE}/publications/{publication_id}/posts"
    r = s.post(url, headers=headers, json=payload, timeout=(10, 45))  # 10s connect, 45s read
    if not r.ok:
        raise BeehiivError(f"Beehiiv create failed: {r.status_code} {r.text}")
    return r.json()

def beehiiv_publish_now(api_key: str, publication_id: str, post_id: str):
    s = _session()
    headers = {"Authorization": f"Bearer {api_key}"}
    url = f"{BEEHIIV_BASE}/publications/{publication_id}/posts/{post_id}/publish"
    r = s.post(url, headers=headers, json={}, timeout=(10, 45))
    if not r.ok:
        raise BeehiivError(f"Beehiiv publish failed: {r.status_code} {r.text}")
    return r.json()

def beehiiv_send(subject: str, html: str, tags: Optional[List[str]] = None, publish_now: bool = False):
    api_key = os.getenv("BEEHIIV_API_KEY")
    pub_id  = os.getenv("BEEHIIV_PUBLICATION_ID")
    if not api_key or not pub_id:
        raise BeehiivError("Missing BEEHIIV_API_KEY or BEEHIIV_PUBLICATION_ID in .env")
    status = "published" if publish_now else "draft"
    return beehiiv_create_post(api_key, pub_id, subject, html, tags or ["Boca AM"], status)
