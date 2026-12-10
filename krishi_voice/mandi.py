"""Mandi prices as AGMARKNET reports them, read through data.gov.in. The app never produces a price itself.

A report can come from two places, and from nowhere else:

1. Dated files in data/mandi/*.csv: rows copied from the source, under the source's own column names

       State,District,Market,Commodity,Variety,Grade,Arrival_Date,Min_Price,Max_Price,Modal_Price

2. The live API, only when DATA_GOV_IN_API_KEY is set (the owner's own key from data.gov.in):
   "Variety-wise Daily Market Prices Data of Commodity", published by the Directorate of Marketing and
   Inspection under the Government Open Data License - India. Prices are rupees per quintal.

With a key, answers come from the live API alone: the dated files are not used, so every price a farmer hears
is one data.gov.in holds for today or one of the 29 days before it. Without a key, the dated files are the only
source.

A row is used only if every part of it can be read: a district and a commodity this file has a name for, a
date, and three prices with lowest <= usual <= highest. Any other row is skipped and counted, never repaired.
The names below are a table, not a guess: a spelling that is not in the table is not matched.
"""
from __future__ import annotations

import csv
import datetime as dt
import glob
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Dict, Iterable, Iterator, List, NamedTuple, Optional, Tuple

RESOURCE = "35985678-0d79-46b4-9ed6-6f13308a1d24"
API_URL = "https://api.data.gov.in/resource/" + RESOURCE
SOURCE = "AGMARKNET (Directorate of Marketing and Inspection), through data.gov.in"
FIELDS = ["State", "District", "Market", "Commodity", "Variety", "Grade", "Arrival_Date",
          "Min_Price", "Max_Price", "Modal_Price"]
STATE = "Karnataka"
DAYS_BACK = 29           # the live API is asked for today and the 29 days before it, newest first: some crops,
                         # such as watermelon, are reported by few markets and not every day
FRESH_DAYS = 7           # reports this recent (today included) are looked for first, in every district, before
                         # older ones: a neighbour's report from yesterday says more than a three-week-old one
KEEP_SECONDS = 30 * 60   # one day's rows are kept this long before the API is asked again
RETRY_SECONDS = 60       # after a call that failed, the API is asked again this soon
WORKERS = 6              # days asked for at the same time, once today's call has shown the API is answering
PAGE = 1000              # rows asked for in one call
TIMEOUT = 8              # seconds

# The source's district spellings (lower case) -> the app's district. Old and new spellings both occur.
DISTRICTS = {
    "bagalkot": "bagalkote", "bagalkote": "bagalkote", "belagavi": "belagavi", "belgaum": "belagavi",
    "bellary": "ballari", "ballari": "ballari", "bengaluru": "bengaluru", "bangalore": "bengaluru",
    "bengaluru rural": "bengaluru_north", "bangalore rural": "bengaluru_north",
    "bengaluru north": "bengaluru_north", "bengaluru south": "bengaluru_south",
    "ramanagara": "bengaluru_south", "ramanagar": "bengaluru_south", "bidar": "bidar",
    "chamarajanagar": "chamarajanagara", "chamrajnagar": "chamarajanagara",
    "chikkaballapur": "chikkaballapura", "chikkaballapura": "chikkaballapura",
    "chikkamagaluru": "chikkamagaluru", "chikmagalur": "chikkamagaluru", "chitradurga": "chitradurga",
    "dakshina kannada": "dakshina_kannada", "mangalore(dakshin kannad)": "dakshina_kannada",
    "davangere": "davanagere", "davanagere": "davanagere", "dharwad": "dharwad", "gadag": "gadag",
    "hassan": "hassan", "haveri": "haveri", "kalaburagi": "kalaburagi", "gulbarga": "kalaburagi",
    "kalburgi": "kalaburagi",
    "kodagu": "kodagu", "madikeri(kodagu)": "kodagu", "kolar": "kolar", "koppal": "koppal", "mandya": "mandya",
    "mysuru": "mysuru", "mysore": "mysuru", "raichur": "raichur", "shivamogga": "shivamogga",
    "shimoga": "shivamogga", "tumakuru": "tumakuru", "tumkur": "tumakuru", "udupi": "udupi",
    "uttara kannada": "uttara_kannada", "karwar(uttar kannad)": "uttara_kannada",
    "vijayanagara": "vijayanagara", "vijayapura": "vijayapura", "bijapur": "vijayapura",
    "yadgir": "yadgir", "yadgiri": "yadgir",
}

# The source's commodity names (lower case) -> the app's crop. A commodity that is a different product from the
# plain crop (rice is not paddy, dal is not the whole grain) is left out on purpose.
COMMODITIES = {
    "ragi(finger millet)": "ragi", "ragi (finger millet)": "ragi",
    "paddy(common)": "paddy", "paddy(dhan)(common)": "paddy",
    "tomato": "tomato", "maize": "maize", "cotton": "cotton", "groundnut": "groundnut",
    "sugarcane": "sugarcane", "arecanut(betelnut/supari)": "arecanut", "onion": "onion",
    "jowar(sorghum)": "jowar", "bajra(pearl millet/cumbu)": "bajra", "wheat": "wheat",
    "red gram/arhar/tur(whole)": "tur", "arhar (tur/red gram)(whole)": "tur",
    "bengal gram(gram)(whole)": "bengalgram",
    "green gram(moong)(whole)": "greengram", "green gram (moong)(whole)": "greengram",
    "black gram(urd beans)(whole)": "blackgram", "black gram (urd beans)(whole)": "blackgram",
    "kulthi(horse gram)": "horsegram", "cowpea(lobia/karamani)": "cowpea", "alasande gram": "cowpea",
    "soyabean": "soybean", "sunflower/sunflower seed": "sunflower", "sunflower": "sunflower",
    "safflower": "safflower", "sesamum(sesame,gingelly,til)": "sesame",
    "dry chillies": "chilli", "green chilli": "chilli", "black pepper": "pepper",
    "coconut": "coconut", "copra": "copra", "banana": "banana", "banana - green": "banana",
    "mango": "mango", "grapes": "grapes", "pomegranate": "pomegranate", "papaya": "papaya",
    "chikoos(sapota)": "sapota", "potato": "potato", "brinjal": "brinjal", "cabbage": "cabbage",
    "beans": "beans", "ladies finger": "okra", "bhindi(ladies finger)": "okra", "turmeric": "turmeric",
    "ginger(green)": "ginger", "ginger(dry)": "ginger", "coffee": "coffee", "cardamoms": "cardamom",
    "tobacco": "tobacco", "marigold(calcutta)": "marigold", "chrysanthemum(loose)": "chrysanthemum",
    "jasmine": "jasmine", "rose(loose))": "rose", "garlic": "garlic", "carrot": "carrot",
    "coriander(leaves)": "coriander", "corriander seed": "coriander", "drumstick": "drumstick",
    "water melon": "watermelon", "lime": "lemon", "lemon": "lemon", "guava": "guava",
    "cashewnuts": "cashew",
}

# Commodities that are one form of a crop, not the whole of it. An answer always names these as the source does,
# so that the price of dry chilli is never heard as the price of green chilli.
NAMED_FORMS = {"dry chillies", "green chilli", "banana - green", "ginger(green)", "ginger(dry)",
               "coriander(leaves)", "corriander seed", "alasande gram", "lime"}


class Report(NamedTuple):
    date: str          # YYYY-MM-DD
    district: str      # the app's district
    crop: str          # the app's crop
    market: str        # as the source writes it
    commodity: str     # as the source writes it
    variety: str
    grade: str
    low: float
    high: float
    modal: float


def _number(cell: Any) -> Optional[float]:
    try:
        number = float(str(cell).strip())
    except ValueError:
        return None
    return number if number == number and number not in (float("inf"), float("-inf")) else None


def _iso(cell: Any) -> Optional[str]:
    """04/12/2026 (day/month/year, as the source writes it) -> 2026-12-04."""
    try:
        return dt.datetime.strptime(str(cell).strip(), "%d/%m/%Y").date().isoformat()
    except ValueError:
        return None


def read_reports(records: Iterable[Dict[str, Any]]) -> Tuple[List[Report], Dict[str, int]]:
    """The rows that can be used, and how many were skipped for each reason."""
    reports: List[Report] = []
    skipped: Dict[str, int] = {}
    seen = set()

    def skip(reason: str) -> None:
        skipped[reason] = skipped.get(reason, 0) + 1

    for row in records:
        cell = lambda name: " ".join(str(row.get(name) or "").split())
        if cell("State").lower() != STATE.lower():
            skip("another state")
            continue
        district = DISTRICTS.get(cell("District").lower())
        crop = COMMODITIES.get(cell("Commodity").lower())
        date = _iso(row.get("Arrival_Date"))
        low, high, modal = (_number(row.get(n)) for n in ("Min_Price", "Max_Price", "Modal_Price"))
        if not district:
            skip("district name not in the table")
        elif not crop:
            skip("commodity the app has no crop for")
        elif not date or None in (low, high, modal) or not cell("Market"):
            skip("date, market or price could not be read")
        elif not 0 < low <= modal <= high:
            skip("prices not in order (lowest, usual, highest)")
        else:
            report = Report(date, district, crop, cell("Market"), cell("Commodity"), cell("Variety"),
                            cell("Grade"), low, high, modal)
            if report in seen:
                skip("the same row twice")
            else:
                seen.add(report)
                reports.append(report)
    return reports, skipped


def fetch_day(key: str, day: dt.date, url: str = API_URL, opener: Optional[Callable[..., Any]] = None) -> List[Dict[str, Any]]:
    """Every Karnataka row the live API has for one day. Raises OSError or ValueError if it cannot be read.

    The key travels in the address, as the API requires. It is never logged, printed or shown.
    """
    opener = opener or urllib.request.urlopen
    records: List[Dict[str, Any]] = []
    offset = 0
    while True:
        query = urllib.parse.urlencode({"api-key": key, "format": "json", "limit": PAGE, "offset": offset,
                                        "filters[State]": STATE,
                                        "filters[Arrival_Date]": day.strftime("%d/%m/%Y")})
        request = urllib.request.Request(url + "?" + query, headers={"Accept": "application/json",
                                                                     "User-Agent": "krishi-voice"})
        try:
            with opener(request, timeout=TIMEOUT) as reply:
                body = json.loads(reply.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:          # the address holds the key: keep it out of the message
            raise OSError("data.gov.in answered with status %s" % exc.code) from None
        except urllib.error.URLError as exc:
            raise OSError("data.gov.in could not be reached: %s" % exc.reason) from None
        page = body.get("records") if isinstance(body, dict) else None
        if not isinstance(page, list):
            raise ValueError("data.gov.in sent no rows: %s" % str((body or {}).get("message", ""))[:80]
                             if isinstance(body, dict) else "data.gov.in sent something that is not a table")
        records.extend(r for r in page if isinstance(r, dict))
        offset += len(page)
        total = _number(body.get("total")) or 0
        if not page or offset >= total or offset >= 20 * PAGE:
            return records


class MandiBook:
    """The reports the app may speak: the dated files, and the live API when a key is set."""

    def __init__(self, folder: str, key: Optional[str] = None,
                 fetch: Optional[Callable[[str, dt.date], List[Dict[str, Any]]]] = None) -> None:
        self.folder = folder
        self.key = (key or "").strip() or None
        self._fetch = fetch or fetch_day
        self.by: Dict[Tuple[str, str], Dict[str, List[Report]]] = {}    # (district, crop) -> date -> reports
        self.skipped: Dict[str, int] = {}
        self.files: List[str] = []
        self.last_error = ""                                            # why the live API was not used, if so
        self.live_down = False                                          # today's call to the live API failed
        self.unknown_districts: set = set()                             # Karnataka spellings not in the table
        self._stamp: Optional[Tuple[Tuple[str, float], ...]] = None
        self._live: Dict[str, Tuple[float, Optional[List[Report]]]] = {}
        self.reload()

    def reload(self) -> None:
        """Read the files again if any of them changed. A missing folder is the same as an empty one."""
        paths = sorted(glob.glob(os.path.join(self.folder, "*.csv")))
        try:
            stamp = tuple((p, os.path.getmtime(p)) for p in paths)
        except OSError:
            stamp = ()
        if stamp == self._stamp:
            return
        by: Dict[Tuple[str, str], Dict[str, List[Report]]] = {}
        skipped: Dict[str, int] = {}
        for path in paths:
            with open(path, newline="", encoding="utf-8-sig") as f:
                reports, missed = read_reports(csv.DictReader(f))
            for reason, count in missed.items():
                skipped[reason] = skipped.get(reason, 0) + count
            for r in reports:
                day = by.setdefault((r.district, r.crop), {}).setdefault(r.date, [])
                if r not in day:
                    day.append(r)
        self.by, self.skipped, self._stamp = by, skipped, stamp
        self.files = [os.path.basename(p) for p in paths]

    def has_rows(self) -> bool:
        self.reload()
        return bool(self.by) or bool(self.key)

    def _kept(self, day: dt.date) -> Optional[Tuple[float, Optional[List[Report]]]]:
        """The kept copy of one day, if it is still fresh: rows for KEEP_SECONDS, a failed call for RETRY_SECONDS."""
        kept = self._live.get(day.isoformat())
        if kept and time.monotonic() - kept[0] < (KEEP_SECONDS if kept[1] is not None else RETRY_SECONDS):
            return kept
        return None

    def _live_day(self, day: dt.date) -> Optional[List[Report]]:
        """One day from the live API, kept for KEEP_SECONDS. None if the API could not be read."""
        kept = self._kept(day)
        if kept:
            return kept[1]
        try:
            records = self._fetch(self.key, day)
            reports: Optional[List[Report]] = read_reports(records)[0]
            self.unknown_districts.update(
                name for name in {" ".join(str(r.get("District") or "").split()) for r in records
                                  if " ".join(str(r.get("State") or "").split()).lower() == STATE.lower()}
                if name and name.lower() not in DISTRICTS)
            self.last_error = ""
        except (OSError, ValueError) as exc:
            reports, self.last_error = None, str(exc)[:160]
        self._live[day.isoformat()] = (time.monotonic(), reports)
        return reports

    def _live_scan(self, today: dt.date, days: Optional[int] = None) -> Iterator[Tuple[str, List[Report]]]:
        """Today and the DAYS_BACK days before it (or the given number of days, today included), newest first, as
        (YYYY-MM-DD, reports), asked for only as far as the caller reads. Today is asked first: if that call fails, live_down is set and nothing comes back, so
        a farmer is not kept waiting for thirty calls that would all fail. Older days are asked for WORKERS at a
        time. A day whose call failed is left out, and asked for again after RETRY_SECONDS."""
        count = DAYS_BACK + 1 if days is None else max(1, min(days, DAYS_BACK + 1))
        days = [today - dt.timedelta(days=back) for back in range(count)]
        first = self._live_day(days[0])
        self.live_down = first is None
        if first is None:
            return
        yield days[0].isoformat(), first
        for start in range(1, len(days), WORKERS):
            batch = days[start:start + WORKERS]
            missing = [day for day in batch if not self._kept(day)]
            if len(missing) > 1:
                with ThreadPoolExecutor(max_workers=len(missing)) as pool:
                    list(pool.map(self._live_day, missing))
            elif missing:
                self._live_day(missing[0])
            for day in batch:
                kept = self._live.get(day.isoformat())
                if kept and kept[1] is not None:
                    yield day.isoformat(), kept[1]

    def _live_days(self, today: dt.date) -> Optional[List[Tuple[str, List[Report]]]]:
        """Every day _live_scan gives, or None if the live API is out of reach."""
        days = list(self._live_scan(today))
        return None if self.live_down else days

    def check(self, today: dt.date) -> Dict[str, Any]:
        """Where prices come from right now, for the owner to read: whether a key is set, what the dated files
        hold and, with a key, how many reports the app could read from the live service for today and each of
        the DAYS_BACK days before. It uses the same kept copies as the answers do, so opening it again and again
        asks the service no more often than answers would. The key itself is never part of it."""
        self.reload()
        on_file = sorted({day for days in self.by.values() for day in days})
        newest_file = on_file[-1] if on_file else None
        out: Dict[str, Any] = {"key_set": bool(self.key), "state": STATE, "files": list(self.files),
                               "newest_on_file": newest_file, "live": [], "error": "", "days_asked": DAYS_BACK + 1}
        if self.key:
            live = self._live_days(today)
            if live is None:
                out["error"] = self.last_error or "the live service could not be read"
            else:
                for iso, reports in live:
                    out["live"].append({"date": iso, "reports": len(reports),
                                        "district_and_crop_pairs": len({(r.district, r.crop) for r in reports})})
            out["district_spellings_not_in_the_table"] = sorted(self.unknown_districts)
        words = lambda iso: "%d %s" % (int(iso[8:]), dt.date.fromisoformat(iso).strftime("%B %Y"))
        files = ("the dated file of %s" % words(newest_file)) if newest_file else "no dated file"
        newest_live = next((d["date"] for d in out["live"] if d["reports"]), None)
        if not self.key:
            out["says"] = "No data.gov.in key is set on this server. Prices come from %s." % files
        elif out["error"]:
            out["says"] = ("A key is set, but the live service could not be read (%s). No price is given until it "
                           "answers; it is asked again after a minute." % out["error"])
        elif newest_live:
            out["says"] = ("Live prices are on. The newest day with reports the app can read is %s. Answers come "
                           "only from data.gov.in, for today and the %d days before it."
                           % (words(newest_live), DAYS_BACK))
        else:
            out["says"] = ("A key is set and the live service answered, but it gave no report the app can read "
                           "for the last %d days. No price is given." % (DAYS_BACK + 1))
        return out

    def latest(self, district: str, crop: str, today: dt.date, days: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """The newest day, not after today, that has a report for this district and crop. With a key, only the
        live service is asked, for today and the DAYS_BACK days before it, or for the given number of days, today
        included. Without a key, the dated files are read, with no limit on age.

        {"date": "YYYY-MM-DD", "reports": [Report, ...], "live": True or False}, or None.
        """
        self.reload()
        best: Optional[Dict[str, Any]] = None
        if self.key:                                # data.gov.in's live service only: never a file
            for iso, reports in self._live_scan(today, days):
                found = [r for r in reports if r.district == district and r.crop == crop]
                if found:
                    best = {"date": iso, "reports": found, "live": True}
                    break
        else:                                       # no key: the dated files are the only source
            days = self.by.get((district, crop), {})
            on_file = max((d for d in days if d <= today.isoformat()), default=None)
            if on_file:
                best = {"date": on_file, "reports": list(days[on_file]), "live": False}
        if best:
            best["reports"].sort(key=lambda r: (r.modal, r.market, r.variety))
        return best
