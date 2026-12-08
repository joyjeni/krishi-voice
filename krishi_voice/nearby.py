"""Sellers nearby: a farmer or street seller says what they are selling, and buyers close by can see it.

A farmer who brings fruit to a street corner is often not found by the people who would buy it, though they sit
fifty metres away. The seller cannot be asked to type a listing and keep it up to date. Here the seller says
one sentence, in Kannada, Hindi, Tamil or English, and that is the listing.

The rules
  1. Only a sentence that says, in the first person, "I am selling ..." is an offer. A question never is.
  2. The offer is said back, and it is listed only after a yes. Typed or spoken makes no difference here: a
     listing shows where the seller is, so the seller is always asked first.
  3. The place is the phone's own location at the moment of the yes. Without it nothing is listed.
  4. A listing holds the item, the price as it was said, the place and the time. It ends by itself after
     LISTING_HOURS, and the seller can end it sooner. Nothing else about the seller is kept: no name, no number.
  5. A buyer's place is used to work out the distance and is not kept.
  6. The app does not check the produce or the price. Every listing is shown as the seller's own words.

Held in memory only: restarting the app clears every listing.
"""
from __future__ import annotations

import datetime as dt
import math
import re
import threading
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, NamedTuple, Optional, Tuple

from . import catalogue as cat
from . import router
from .languages import CODES, Line
from .strings import phrase

LISTING_HOURS = 4            # a listing ends by itself after this long
NEAR_KM = 2.0                # a buyer is shown sellers within this distance
MAX_LISTINGS = 2000          # held at once, across all sellers
MAX_PER_SELLER = 5           # live listings one seller may hold
MAX_PRICE = 100000           # a larger number is not taken for a price
ROUGH_PLACE_M = 150          # a place known less exactly than this is shown as rough

# Fruit sold on the street that is not among the 55 crops of the price and pest services. Same shape as
# catalogue.CROPS, so the router's own matching reads them. They are for selling only: the mandi price and the
# pest advisory do not cover them.
EXTRA = {
    "pineapple": {
        "en": "pineapple", "kn": "ಅನಾನಸ್", "hi": "अनानास", "ta": "அன்னாசி",
        "alias": ["pineapple", "pineapples", "ananas", "anaanas", "annasi"],
        "kn_alt": ["ಅನಾನಸು", "ಅನಾನಸ"], "hi_alt": ["अनन्नास"], "ta_stem": ["அன்னாசி"]},
    "orange": {
        "en": "orange", "kn": "ಕಿತ್ತಳೆ", "hi": "संतरा", "ta": "ஆரஞ்சு",
        "alias": ["orange", "oranges", "santra", "kittale"],
        "kn_alt": [], "hi_alt": ["संतरे"], "ta_stem": ["ஆரஞ்சு"]},
    "apple": {
        "en": "apple", "kn": "ಸೇಬು", "hi": "सेब", "ta": "ஆப்பிள்",
        "alias": ["apple", "apples", "seb"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["ஆப்பிள்"]},
    "jackfruit": {
        "en": "jackfruit", "kn": "ಹಲಸು", "hi": "कटहल", "ta": "பலாப்பழம்",
        "alias": ["jackfruit", "jackfruits", "kathal", "halasu"],
        "kn_alt": ["ಹಲಸಿನ"], "hi_alt": [], "ta_stem": ["பலாப்பழ", "பலா"]},
    "sweetlime": {
        "en": "sweet lime", "kn": "ಮೂಸಂಬಿ", "hi": "मौसंबी", "ta": "சாத்துக்குடி",
        "alias": ["sweet lime", "sweet limes", "mosambi", "mousambi", "musambi"],
        "kn_alt": ["ಮೋಸಂಬಿ"], "hi_alt": ["मोसंबी", "मौसमी"], "ta_stem": ["சாத்துக்குடி"]},
    "muskmelon": {
        "en": "muskmelon", "kn": "ಕರಬೂಜ", "hi": "खरबूजा", "ta": "முலாம்பழம்",
        "alias": ["muskmelon", "muskmelons", "kharbuja", "kharbooja"],
        "kn_alt": [], "hi_alt": ["खरबूजे"], "ta_stem": ["முலாம்பழ"]},
    "custardapple": {
        "en": "custard apple", "kn": "ಸೀತಾಫಲ", "hi": "सीताफल", "ta": "சீத்தாப்பழம்",
        "alias": ["custard apple", "custard apples", "sitaphal", "seethaphal", "sitafal"],
        "kn_alt": [], "hi_alt": ["शरीफा"], "ta_stem": ["சீத்தாப்பழ", "சீதாப்பழ"]},
}
ITEMS: Dict[str, Dict[str, Any]] = dict(cat.CROPS)
ITEMS.update(EXTRA)

# "I am selling", in the first person only. "Selling price of onion" and "where can I sell" are not offers.
SELLING = ["i am selling", "i m selling", "im selling", "we are selling", "we re selling", "am selling",
           "ಮಾರುತ್ತಿದ್ದೇನೆ", "ಮಾರುತ್ತಿದ್ದೇವೆ", "ಮಾರುತ್ತಿದ್ದೀನಿ", "ಮಾರ್ತಿದ್ದೀನಿ", "ಮಾರ್ತಿದೀನಿ", "ಮಾರ್ತಾ ಇದ್ದೀನಿ",
           "ಮಾರಾಟ ಮಾಡುತ್ತಿದ್ದೇನೆ", "ಮಾರಾಟ ಮಾಡುತ್ತಿದ್ದೇವೆ",
           "बेच रहा", "बेच रही", "बेच रहे", "bech raha", "bech rahi", "bech rahe",
           "விற்கிறேன்", "விற்கிறோம்", "விக்கிறேன்", "விக்கறேன்", "விற்பனை செய்கிறேன்"]

# A sentence with one of these is a question, and a question is never an offer.
ASKING = ["what", "how", "where", "which", "when", "why", "who", "kya", "kitna", "kitne", "kitni", "kahan",
          "kaise", "eshtu", "yeshtu", "yenu", "elli", "enna", "evvalavu", "evlo", "enge",
          "ಎಷ್ಟು", "ಏನು", "ಯಾವ", "ಎಲ್ಲಿ", "ಹೇಗೆ", "ಯಾರು",
          "क्या", "कितना", "कितने", "कितनी", "कहाँ", "कहां", "कैसे", "कौन",
          "என்ன", "எவ்வளவு", "எங்கே", "எப்படி", "யார்"]

KG = ["kg", "kgs", "kilo", "kilos", "kilogram", "kilograms", "ಕೆಜಿ", "ಕೇಜಿ", "ಕಿಲೋ", "किलो", "கிலோ"]
DOZEN = ["dozen", "dozens", "ಡಜನ್", "दर्जन", "டஜன்"]
EACH = ["each", "per piece", "a piece", "apiece", "one piece", "for one", "per fruit",
        "ಒಂದಕ್ಕೆ", "ಒಂದು", "एक का", "एक के", "प्रति नग", "एक", "ஒன்று", "ஒன்றுக்கு", "ஒண்ணு"]

_NATIVE_DIGITS = {start + i: str(i) for start in (0x0CE6, 0x0966, 0x0BE6) for i in range(10)}
_NUMBER = r"\d{1,3}(?:,\d{3})+|\d+"
_RUPEE = r"(?:₹|rs\.?|inr|rupees?|ರೂಪಾಯಿಗಳು|ರೂಪಾಯಿ|ರೂ\.?|रुपये|रुपए|रुपया|रूपये|रु\.?|ரூபாய்|ரூ\.?)"
_RUPEE_BEFORE = re.compile(_RUPEE + r"\s*(" + _NUMBER + ")")
_RUPEE_AFTER = re.compile("(" + _NUMBER + r")\s*(?:/-)?\s*" + _RUPEE)
_UNIT = "(?:" + "|".join(re.escape(w) for w in sorted(KG + DOZEN, key=len, reverse=True)) + ")"
_ONE_OF_A_UNIT = re.compile(r"(?<!\d)1\s*(?=" + _UNIT + ")")
# "2 kg for 50", "three dozen for a hundred": a price for several. It cannot be said as a price for one.
_SEVERAL = re.compile(r"(?<![\d.,])(?!1\s*" + _UNIT + r")\d+\s*" + _UNIT
                      + r"|\b(?:two|three|four|five|six|seven|eight|nine|ten|half)\s+(?:a\s+)?" + _UNIT)
_ONES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_TEENS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
          "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
         "eighty": 80, "ninety": 90}


class Offer(NamedTuple):
    items: Tuple[str, ...]       # every item the sentence names, as keys of ITEMS
    price: Optional[int]         # rupees, as said; None when no price could be read
    unit: Optional[str]          # "kg", "dozen" or "each"; None when no unit was said

    @property
    def item(self) -> Optional[str]:
        """The one item, or None when none or several were named."""
        return self.items[0] if len(self.items) == 1 else None


class Place(NamedTuple):
    lat: float
    lon: float
    accuracy: Optional[float]    # metres, as the phone gave it


@dataclass
class Listing:
    id: str
    seller: str                  # the conversation that made it, so that the same conversation can end it
    item: str
    price: Optional[int]
    unit: Optional[str]
    place: Place
    at: dt.datetime
    until: dt.datetime


# ------------------------------------------------------------------ reading the seller's sentence
def find_items(text: str) -> List[str]:
    """Every item the sentence names. A name inside a longer name that was also found is not a second item:
    "custard apple" is not custard apple and apple."""
    s = router._sentence(text)
    found: Dict[str, List[str]] = {}
    for key, item in ITEMS.items():
        hits = router._crop_hits(item, s)
        if hits:
            found[key] = hits
    return [key for key, hits in found.items()
            if not any(other != key and router._inside(hits, found[other]) for other in found)]


def _spoken_numbers(words: List[str]) -> List[int]:
    """English number words from ten to nine hundred and ninety-nine. "One" alone is never a price."""
    out, i = [], 0
    while i < len(words):
        value, j = 0, i
        if words[j] in _ONES and j + 1 < len(words) and words[j + 1] == "hundred":
            value, j = _ONES[words[j]] * 100, j + 2
        elif words[j] == "hundred":
            value, j = 100, j + 1
        if value and j + 1 < len(words) and words[j] == "and" and (words[j + 1] in _TENS or words[j + 1] in _TEENS
                                                                    or words[j + 1] in _ONES):
            j += 1
        if j < len(words) and words[j] in _TENS:
            value, j = value + _TENS[words[j]], j + 1
            if j < len(words) and words[j] in _ONES:
                value, j = value + _ONES[words[j]], j + 1
        elif j < len(words) and words[j] in _TEENS:
            value, j = value + _TEENS[words[j]], j + 1
        elif value and j < len(words) and words[j] in _ONES:
            value, j = value + _ONES[words[j]], j + 1
        if value:
            out.append(value)
            i = j
        else:
            i += 1
    return out


def find_price(text: str) -> Optional[int]:
    """The price in rupees, or None when the sentence gives none or more than one that could be it.

    A number next to a rupee word is the price. With no rupee word, a sentence with exactly one number means
    that number. Digits may be in Kannada, Devanagari or Tamil. Number words are read in English only.
    A price for several ("2 kg for 50") is not read: the listing then goes without a price, and the say-back
    tells the seller so.
    """
    plain = text.translate(_NATIVE_DIGITS).lower()
    if _SEVERAL.search(plain):
        return None
    value = lambda number: int(number.replace(",", ""))
    marked = [value(n) for n in _RUPEE_BEFORE.findall(plain) + _RUPEE_AFTER.findall(plain)]
    if marked:
        found = sorted(set(marked))
    else:
        found = [value(n) for n in re.findall(_NUMBER, _ONE_OF_A_UNIT.sub(" ", plain))]
        if not found:
            found = _spoken_numbers(router._sentence(text).latin.split())
    if len(found) != 1 or not 1 <= found[0] <= MAX_PRICE:
        return None
    return found[0]


def find_unit(text: str) -> Optional[str]:
    s = router._sentence(text)
    for unit, words in (("kg", KG), ("dozen", DOZEN), ("each", EACH)):
        if router._any_hit(words, s):
            return unit
    return None


def read_offer(text: str) -> Optional[Offer]:
    """The offer in a sentence, or None when the sentence is not an offer."""
    text = (text or "").strip()
    if not text or "?" in text:
        return None
    s = router._sentence(text)
    if not router._any_hit(SELLING, s) or router._any_hit(ASKING, s):
        return None
    price = find_price(text)
    return Offer(tuple(find_items(text)), price, find_unit(text) if price is not None else None)


def read_place(given: Any) -> Optional[Place]:
    """The place a phone sent, or None when it is missing or not a place on the earth."""
    if not isinstance(given, dict):
        return None
    try:
        lat, lon = float(given.get("lat")), float(given.get("lon"))
        accuracy = given.get("accuracy")
        accuracy = float(accuracy) if accuracy is not None else None
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    if accuracy is not None and not (math.isfinite(accuracy) and accuracy >= 0):
        accuracy = None
    return Place(round(lat, 5), round(lon, 5), accuracy)


# ------------------------------------------------------------------ words
def item_name(key: str) -> Line:
    return {lang: ITEMS[key][lang] for lang in CODES}


def price_words(price: Optional[int], unit: Optional[str]) -> Line:
    if price is None:
        return phrase("sell_price_none")
    return phrase({"kg": "sell_price_kg", "dozen": "sell_price_dozen", "each": "sell_price_each"}
                  .get(unit or "", "sell_price_plain"), n=price)


def clock_words(when: dt.datetime) -> Line:
    """The time of day on the 24-hour clock, as the rest of the app writes it."""
    return {lang: when.strftime("%H:%M") for lang in CODES}


def metres_between(a: Place, b: Place) -> float:
    lat1, lat2 = math.radians(a.lat), math.radians(b.lat)
    half = (math.sin((lat2 - lat1) / 2) ** 2
            + math.cos(lat1) * math.cos(lat2) * math.sin(math.radians(b.lon - a.lon) / 2) ** 2)
    return 2 * 6371000 * math.asin(min(1.0, math.sqrt(half)))


def distance_words(metres: float) -> Line:
    """About 50 m; about 1.2 km. Never more exact than a phone's own fix."""
    if metres < 1000:
        return phrase("near_m", n=max(10, int(round(metres / 10.0)) * 10))
    return phrase("near_km", n="%.1f" % (metres / 1000.0))


def map_link(place: Place) -> str:
    """A link that opens walking directions to the seller in the buyer's own maps app."""
    return "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=%.5f,%.5f" % (place.lat, place.lon)


# ------------------------------------------------------------------ the listings
class Stall:
    """Every live listing. One lock, so a seller and a buyer may come at the same moment."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._listings: Dict[str, Listing] = {}

    def _prune(self, now: dt.datetime) -> None:
        for key in [k for k, listing in self._listings.items() if listing.until <= now]:
            del self._listings[key]

    def add(self, seller: str, offer: Offer, place: Place, now: dt.datetime) -> Listing:
        """List one item. The same seller saying the same item again replaces the earlier listing."""
        if offer.item is None:
            raise ValueError("an offer must name one item")
        with self._lock:
            self._prune(now)
            mine = sorted((x for x in self._listings.values() if x.seller == seller), key=lambda x: x.at)
            for old in [x for x in mine if x.item == offer.item]:
                del self._listings[old.id]
                mine.remove(old)
            while len(mine) >= MAX_PER_SELLER:                 # the oldest makes room
                del self._listings[mine.pop(0).id]
            while len(self._listings) >= MAX_LISTINGS:
                del self._listings[min(self._listings.values(), key=lambda x: x.at).id]
            listing = Listing(uuid.uuid4().hex[:12], seller, offer.item, offer.price, offer.unit, place, now,
                              now + dt.timedelta(hours=LISTING_HOURS))
            self._listings[listing.id] = listing
            return listing

    def stop(self, seller: str) -> int:
        """End every listing of one seller. Returns how many there were."""
        with self._lock:
            mine = [k for k, listing in self._listings.items() if listing.seller == seller]
            for key in mine:
                del self._listings[key]
            return len(mine)

    def live(self, now: dt.datetime) -> List[Listing]:
        with self._lock:
            self._prune(now)
            return sorted(self._listings.values(), key=lambda x: x.at)

    def near(self, place: Place, now: dt.datetime, item: Optional[str] = None, km: float = NEAR_KM
             ) -> List[Tuple[Listing, float]]:
        """Live listings within km of a place, nearest first, each with its distance in metres."""
        found = [(listing, metres_between(place, listing.place)) for listing in self.live(now)
                 if item is None or listing.item == item]
        return sorted([pair for pair in found if pair[1] <= km * 1000], key=lambda pair: pair[1])


def seller_view(listing: Listing, metres: float) -> Dict[str, Any]:
    """One listing as a buyer sees it. Only what the seller agreed to show."""
    rough = listing.place.accuracy is not None and listing.place.accuracy > ROUGH_PLACE_M
    return {"id": listing.id, "item": item_name(listing.item), "price": price_words(listing.price, listing.unit),
            "metres": int(round(metres)), "away": phrase("near_away", distance=distance_words(metres)),
            "listed": phrase("near_listed", time=clock_words(listing.at), until=clock_words(listing.until)),
            "rough": rough, "walk": map_link(listing.place)}
