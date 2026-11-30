"""Live district forecast from Open-Meteo. No key is needed.

The app reads only what the forecast says and never fills a gap: if the service cannot be
reached, or sends something unexpected, WeatherUnavailable is raised and the farmer is told
that the forecast is not available.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import socket
import ssl
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import catalogue as cat

API_URL = "https://api.open-meteo.com/v1/forecast"
DAILY = "precipitation_sum,precipitation_probability_max,temperature_2m_max,temperature_2m_min"
DAYS = 7
# Open-Meteo starts its daily list at the UTC date. From midnight to 05:30 in India that is still
# yesterday there, so one day more than is spoken is asked for, and summarise() drops the past day.
FETCH_DAYS = DAYS + 1
TIMEOUT_SECONDS = 6
CACHE_SECONDS = 30 * 60
RAIN_DAY_MM = 1.0           # a day counts as a rain day from this much rain
IST = dt.timezone(dt.timedelta(hours=5, minutes=30), "IST")
# A Python installed from python.org on a Mac has no certificate list of its own until its
# "Install Certificates" step has been run, so the first try fails there. macOS keeps a list at
# this path, and the second try uses it. Certificates and host names are still checked, always.
SYSTEM_CA_FILES = ("/etc/ssl/cert.pem",)


class WeatherUnavailable(Exception):
    """The forecast could not be fetched or could not be read."""


def build_url(lat: float, lon: float) -> str:
    query = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "daily": DAILY,
                                    "timezone": "Asia/Kolkata", "forecast_days": FETCH_DAYS})
    return API_URL + "?" + query


def india_date(moment: dt.datetime) -> dt.date:
    """The calendar date in India at this moment."""
    return moment.astimezone(IST).date()


def _system_context() -> Optional[ssl.SSLContext]:
    """A checking context built on the operating system's own certificate list, if it keeps one as a file."""
    for path in SYSTEM_CA_FILES:
        if os.path.isfile(path):
            return ssl.create_default_context(cafile=path)
    return None


def _open(request: urllib.request.Request):
    try:
        return urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS)
    except urllib.error.URLError as exc:
        if not isinstance(exc.reason, ssl.SSLCertVerificationError):
            raise
        context = _system_context()
        if context is None:
            raise
        return urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS, context=context)


def _why(exc: Exception) -> str:
    """A short plain reason for the tester. The full error goes to the terminal only."""
    if isinstance(exc, urllib.error.HTTPError):
        return "the forecast service answered with HTTP %d" % exc.code
    reason = getattr(exc, "reason", exc)
    if isinstance(reason, ssl.SSLCertVerificationError):
        return "this machine could not check the forecast service's certificate"
    if isinstance(reason, (TimeoutError, socket.timeout)) or "timed out" in str(reason):
        return "the forecast service did not answer within %d seconds" % TIMEOUT_SECONDS
    if isinstance(exc, urllib.error.URLError):
        return "no connection to the forecast service"
    if isinstance(exc, ValueError):                # not JSON, or not text
        return "the reply from the forecast service could not be read"
    if isinstance(exc, OSError):
        return "no connection to the forecast service"
    return "the forecast could not be fetched"


def _tell_the_terminal(exc: Exception) -> None:
    """The full error, for whoever runs the server. It is never shown to the farmer."""
    try:
        print("Forecast not fetched: %s: %s" % (type(exc).__name__, exc), file=sys.stderr, flush=True)
        if isinstance(getattr(exc, "reason", None), ssl.SSLCertVerificationError):
            print("  This Python could not check the certificate. See docs/run_it.md, "
                  "\"If the rain answer says the forecast cannot be reached\".", file=sys.stderr, flush=True)
    except Exception:                              # a terminal that cannot print must not break the answer
        pass


def fetch_daily(lat: float, lon: float) -> Dict[str, Any]:
    """Ask Open-Meteo for the daily forecast. Returns the "daily" part of the reply."""
    request = urllib.request.Request(build_url(lat, lon), headers={"User-Agent": "krishi-voice-prototype"})
    try:
        with _open(request) as reply:
            data = json.loads(reply.read().decode("utf-8"))
    except Exception as exc:                       # no network, time-out, certificate, bad reply
        _tell_the_terminal(exc)
        raise WeatherUnavailable(_why(exc))
    daily = data.get("daily") if isinstance(data, dict) else None
    if not isinstance(daily, dict):
        raise WeatherUnavailable("the reply has no daily forecast")
    return daily


def summarise(daily: Dict[str, Any], today: Optional[dt.date] = None) -> Dict[str, Any]:
    """Turn the daily lists into the few facts the app speaks. Days with no value are left out.

    `today` is the date in India. With it the days are read by their dates: days before today are
    dropped, at most DAYS days are read, and "tomorrow" is the day after today. A place in the list
    is not a day: the list starts at the UTC date, which between midnight and 05:30 in India is
    still yesterday. Without `today` the list is read as it stands and "tomorrow" is its second day.

    Returns {"days", "rain_days", "total_mm", "wettest_date", "wettest_mm", "tomorrow"}, where
    "tomorrow" is {"date", "mm", "chance"} or None. Dates are ISO strings in Indian time.
    """
    dates = daily.get("time")
    rain = daily.get("precipitation_sum")
    chance = daily.get("precipitation_probability_max") or []
    if not isinstance(dates, list) or not isinstance(rain, list) or not dates or len(dates) != len(rain):
        raise WeatherUnavailable("the reply has no usable rain forecast")
    rows = [(d, r, chance[i] if i < len(chance) else None) for i, (d, r) in enumerate(zip(dates, rain))]
    next_day = rows[1][0] if len(rows) > 1 else None
    if today is not None:
        first = today.isoformat()                  # ISO dates sort as text
        rows = [row for row in rows if isinstance(row[0], str) and row[0] >= first][:DAYS]
        if not rows:
            raise WeatherUnavailable("the reply has no forecast for today or later")
        next_day = (today + dt.timedelta(days=1)).isoformat()
    known: List[Tuple[str, float]] = [(d, float(r)) for d, r, _ in rows if isinstance(r, (int, float))]
    if not known:
        raise WeatherUnavailable("the reply has no rain values")
    wettest = max(known, key=lambda dr: dr[1])
    tomorrow = None
    for d, r, c in rows:
        if d == next_day and isinstance(r, (int, float)):
            tomorrow = {"date": d, "mm": float(r), "chance": c if isinstance(c, (int, float)) else None}
            break
    return {"days": len(known), "rain_days": sum(1 for _, r in known if r >= RAIN_DAY_MM),
            "total_mm": sum(r for _, r in known), "wettest_date": wettest[0], "wettest_mm": wettest[1],
            "tomorrow": tomorrow}


def millimetres(value: float) -> str:
    """12.44 -> "12", 3.26 -> "3.3", 0.0 -> "0". Spoken with the word "about"."""
    if value >= 10:
        return str(int(round(value)))
    text = "%.1f" % value
    return text[:-2] if text.endswith(".0") else text


class Forecasts:
    """Fetches, keeps each district's forecast for half an hour, and summarises it for today's date.

    The reply is what is kept, not its summary, so a copy that is still held when the day changes at
    midnight is read again for the new day."""

    def __init__(self, fetch: Callable[[float, float], Dict[str, Any]] = fetch_daily,
                 clock: Optional[Callable[[], dt.datetime]] = None) -> None:
        self._fetch = fetch
        self._clock = clock or (lambda: dt.datetime.now(IST))
        self._cache: Dict[str, Tuple[dt.datetime, Dict[str, Any]]] = {}
        self._lock = threading.Lock()

    def traced(self, district: str) -> Tuple[Dict[str, Any], dt.datetime, bool]:
        """(summary, time the forecast was fetched, True when it is the kept copy). Raises WeatherUnavailable."""
        now = self._clock()
        today = india_date(now)
        with self._lock:
            held = self._cache.get(district)
        if held and (now - held[0]).total_seconds() < CACHE_SECONDS:
            return summarise(held[1], today), held[0], True
        place = cat.DISTRICTS[district]
        daily = self._fetch(place["lat"], place["lon"])
        summary = summarise(daily, today)              # a reply that cannot be read is not kept
        with self._lock:
            self._cache[district] = (now, daily)
        return summary, now, False

    def for_district(self, district: str) -> Tuple[Dict[str, Any], dt.datetime]:
        """(summary, time the forecast was fetched). Raises WeatherUnavailable."""
        summary, fetched, _ = self.traced(district)
        return summary, fetched
