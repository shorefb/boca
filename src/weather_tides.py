import datetime as dt
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dateutil import tz

TZ = tz.gettz("America/New_York")

# Boca coordinates + default NOAA tide station
BOCA_LAT, BOCA_LON = 26.3683, -80.1289
NOAA_STATION = "8722816"  # Boca Raton (alt fallback below)

def _session() -> requests.Session:
    """Requests session with retry/backoff for flaky endpoints."""
    retries = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=0.8,  # 0.8s, 1.6s, 3.2s
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    s = requests.Session()
    s.mount("https://", HTTPAdapter(max_retries=retries))
    s.mount("http://", HTTPAdapter(max_retries=retries))
    return s

def nws_forecast(user_agent: str, lat: float = BOCA_LAT, lon: float = BOCA_LON):
    """
    Returns first two forecast periods (today/tonight) from NWS.
    Gracefully returns [] on error.
    """
    try:
        headers = {"User-Agent": user_agent or "boca-newsletter/1 (example@example.com)"}
        s = _session()
        points = s.get(f"https://api.weather.gov/points/{lat},{lon}", headers=headers, timeout=15)
        points.raise_for_status()
        fc_url = points.json()["properties"]["forecast"]
        fc = s.get(fc_url, headers=headers, timeout=15)
        fc.raise_for_status()
        periods = fc.json()["properties"]["periods"]
        return periods[:2]
    except Exception as e:
        print("WARN: NWS forecast unavailable:", e)
        return []

def noaa_tides(station: str = NOAA_STATION, when: dt.datetime | None = None):
    """
    Returns today's high/low tide predictions for the given station.
    Gracefully returns [] on error, and tries a nearby fallback station once.
    """
    day = (when or dt.datetime.now(TZ)).strftime("%Y%m%d")
    params = {
        "product": "predictions",
        "application": "boca-newsletter",
        "begin_date": day,
        "end_date": day,
        "datum": "MLLW",
        "station": station,
        "time_zone": "lst_ldt",
        "units": "english",
        "interval": "hilo",
        "format": "json",
    }
    try:
        s = _session()
        r = s.get(
            "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter",
            params=params,
            timeout=30,
        )
        r.raise_for_status()
        data = r.json().get("predictions", [])
        if data:
            return data
        # fallback to nearby Lake Wyman if empty
        params["station"] = "8722802"
        r2 = s.get(
            "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter",
            params=params,
            timeout=30,
        )
        r2.raise_for_status()
        return r2.json().get("predictions", [])
    except Exception as e:
        print("WARN: NOAA tides unavailable:", e)
        return []
