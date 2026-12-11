"""Farm videos found on YouTube at the time of the question, in the farmer's language.

The owner's own list (data/videos.json) comes first. When it has fewer than three videos for the crop the farmer asked
about, and YOUTUBE_API_KEY is set, the app asks the YouTube Data API for more: videos that can be played on another
site, in India, searched with the crop's name in the farmer's language ("ಬಾಳೆ ಕೃಷಿ", "केले की खेती").

The owner's rules for her own list are applied as far as a program can apply them:
  - comments open, at least MIN_VIEWS views, and likes from at least 1 viewer in 100
  - no word in the title, description or tags that says the video was made with AI
  - the 20 most relevant comments read, and the video left out when most of them carry a word of complaint
    ("fake", "wrong", "waste", "ತಪ್ಪು", "गलत", "தவறு", ...). That is a count of words, not a reading, so the page
    marks these videos "Found on YouTube" and not as the owner's choice.

A video found this way has no translated voiceover: it is chosen in the farmer's own language instead.

Costs: one search is 100 units of the free 10,000 a day, the details 1 unit, each comment read 1 unit. Results are
kept for six hours per crop and language, so a demo that asks the same thing again spends nothing.
"""
from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import catalogue as cat
from .videos import Video

API = "https://www.googleapis.com/youtube/v3/"
MIN_VIEWS = 1000
KEEP_SECONDS = 6 * 3600
TIMEOUT = 4

# The crop's name and a farming word, in each language.
FARMING = {"en": "{crop} farming", "kn": "{crop} ಕೃಷಿ", "hi": "{crop} की खेती", "ta": "{crop} சாகுபடி",
           "te": "{crop} సాగు", "ml": "{crop} കൃഷി"}

# When the question names a topic as well (catalogue.NOT_COVERED), the search asks for that: "நெல் உர மேலாண்மை"
# finds paddy fertiliser videos, where "நெல் சாகுபடி" finds any paddy video.
TOPIC_SEARCH = {
    "fertilizer": {"en": "{crop} fertilizer management", "kn": "{crop} ಗೊಬ್ಬರ ನಿರ್ವಹಣೆ", "hi": "{crop} में खाद प्रबंधन",
                   "ta": "{crop} உர மேலாண்மை", "te": "{crop} ఎరువుల యాజమాన్యం", "ml": "{crop} വളപ്രയോഗം"},
    "irrigation": {"en": "{crop} irrigation", "kn": "{crop} ನೀರಾವರಿ", "hi": "{crop} में सिंचाई",
                   "ta": "{crop} நீர் மேலாண்மை", "te": "{crop} నీటి యాజమాన్యం", "ml": "{crop} ജലസേചനം"},
    "seeds": {"en": "{crop} seed variety", "kn": "{crop} ಬೀಜ ತಳಿ", "hi": "{crop} बीज किस्म",
              "ta": "{crop} விதை ரகம்", "te": "{crop} విత్తన రకం", "ml": "{crop} വിത്ത് ഇനം"},
}

# A short clip (YouTube Shorts and the like) rarely answers a question, so videos shorter than this are left out.
MIN_SECONDS = 120

# How many videos that pass the checks are kept from one search, so the reranker has more than it shows to pick from.
CANDIDATES = 6

AI_WORDS = ["ai generated", "ai-generated", "made with ai", "#ai", "ai video", "ai animation", "synthetic", "deepfake",
            "chatgpt", "midjourney"]
COMPLAINT_WORDS = ["fake", "wrong", "waste", "useless", "false", "misleading", "lie", "lies", "fraud", "scam", "bogus",
                   "ತಪ್ಪು", "ಸುಳ್ಳು", "ಮೋಸ", "ವೇಸ್ಟ್",
                   "गलत", "झूठ", "बकवास", "फर्जी", "धोखा", "बेकार",
                   "தவறு", "பொய்", "ஏமாற்று", "மோசடி", "வேஸ்ட்",
                   "తప్పు", "అబద్ధం", "మోసం", "వేస్ట్",
                   "തെറ്റ്", "നുണ", "തട്ടിപ്പ്"]


class RefusedError(Exception):
    """YouTube answered with an error. The message is YouTube's own reason, never the address or the key."""


def _reason(body: bytes) -> str:
    """YouTube's own reason from an error answer, such as 'keyInvalid: API key not valid', cut short."""
    try:
        err = json.loads(body.decode("utf-8")).get("error") or {}
    except (ValueError, UnicodeDecodeError, AttributeError):
        return ""
    if not isinstance(err, dict):
        return ""
    why = ""
    for part in (err.get("errors") or []) + (err.get("details") or []):
        if isinstance(part, dict) and part.get("reason"):
            why = str(part["reason"])
            break
    text = str(err.get("message") or "")
    out = (str(why) + ": " if why else "") + text
    return out[:160]


def _get(path: str, params: Dict[str, Any]) -> Dict[str, Any]:
    url = API + path + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:   # say why, from YouTube's answer; the address holds the key, so not that
        why = _reason(exc.read() or b"")
        key = params.get("key")
        if key and why:
            why = why.replace(str(key), "[key]")
        raise RefusedError("HTTP %d%s" % (exc.code, " " + why if why else "")) from None


def _has(words: List[str], text: str) -> bool:
    low = " " + unicodedata.normalize("NFC", text or "").lower() + " "
    for w in words:
        if w.isascii():
            if (" " + w + " ") in low or (" " + w + ",") in low or (" " + w + ".") in low or (w.startswith("#") and w in low):
                return True
        elif w in low:
            return True
    return False


def _seconds(duration: str) -> Optional[int]:
    """YouTube's length, such as PT9M31S, in seconds. None: not given or not read."""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration or "")
    if not duration or not m:
        return None
    d, h, mi, sec = (int(x or 0) for x in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + sec


class Finder:
    """Searches YouTube for a crop, in a language. Without a key it finds nothing, and the owner's list is all."""

    def __init__(self, key: Optional[str], get: Callable[[str, Dict[str, Any]], Dict[str, Any]] = _get,
                 clock: Callable[[], float] = time.time) -> None:
        self.key = (key or "").strip()
        self.get = get
        self.clock = clock
        self.kept: Dict[Tuple[str, str, str], Tuple[float, List[Video]]] = {}
        self.last_error = ""

    def __bool__(self) -> bool:
        return bool(self.key)

    def query(self, crop: str, lang: str, topic: Optional[str] = None) -> str:
        names = cat.CROPS.get(crop, {})
        name = names.get(lang) or names.get("en") or crop
        forms = TOPIC_SEARCH.get(topic or "", FARMING)
        return forms.get(lang, forms["en"]).format(crop=name)

    def find(self, crop: str, lang: str, skip: Optional[List[str]] = None, want: int = 3,
             topic: Optional[str] = None) -> List[Video]:
        """Up to `want` videos about the crop in that language, not counting the links in `skip`. Any failure
        (no key, no network, the day's quota used up) finds nothing: the farmer still sees the owner's list."""
        if not self.key or crop not in cat.CROPS or want <= 0:
            return []
        lang = lang if lang in FARMING else "en"
        now = self.clock()
        topic = topic if topic in TOPIC_SEARCH else ""
        kept = self.kept.get((crop, lang, topic))
        if kept and now - kept[0] < KEEP_SECONDS:
            found = kept[1]
        else:
            try:
                found = self._search(crop, lang, topic)
                self.last_error = ""
            except Exception as exc:  # the network, the key, the quota: the owner's list stands alone
                self.last_error = "%s: %s" % (type(exc).__name__, exc)
                return []
            self.kept[(crop, lang, topic)] = (now, found)
        skip = set(skip or [])
        return [v for v in found if v.link not in skip][:want]

    def _search(self, crop: str, lang: str, topic: str = "") -> List[Video]:
        params = {"part": "snippet", "type": "video", "q": self.query(crop, lang, topic), "maxResults": 10,
                  "regionCode": "IN", "safeSearch": "strict", "videoEmbeddable": "true", "key": self.key}
        if lang != "en":
            params["relevanceLanguage"] = lang
        ids = [item["id"]["videoId"] for item in self.get("search", params).get("items", [])
               if isinstance(item.get("id"), dict) and item["id"].get("videoId")]
        if not ids:
            return []
        details = self.get("videos", {"part": "snippet,statistics,status,contentDetails", "id": ",".join(ids), "key": self.key})
        out: List[Video] = []
        for item in details.get("items", []):
            if len(out) >= CANDIDATES:
                break
            video = self._judge(item, crop, lang)
            if video:
                out.append(video)
        return out

    def _judge(self, item: Dict[str, Any], crop: str, lang: str) -> Optional[Video]:
        snippet, stats, status = item.get("snippet", {}), item.get("statistics", {}), item.get("status", {})
        if not status.get("embeddable", False) or snippet.get("liveBroadcastContent", "none") != "none":
            return None
        views, likes = int(stats.get("viewCount") or 0), int(stats.get("likeCount") or 0)
        if views < MIN_VIEWS or likes * 100 < views or "commentCount" not in stats:
            return None
        about = " ".join([snippet.get("title", ""), snippet.get("description", "")] + list(snippet.get("tags") or []))
        if _has(AI_WORDS, about):
            return None
        length = _seconds(item.get("contentDetails", {}).get("duration", ""))
        if (length is not None and length < MIN_SECONDS) or "#shorts" in about.lower():
            return None
        comments = self.get("commentThreads", {"part": "snippet", "videoId": item["id"], "maxResults": 20,
                                               "order": "relevance", "textFormat": "plainText", "key": self.key})
        said = [c["snippet"]["topLevelComment"]["snippet"].get("textDisplay", "")
                for c in comments.get("items", []) if c.get("snippet", {}).get("topLevelComment")]
        if not said or sum(_has(COMPLAINT_WORDS, c) for c in said) * 2 > len(said):
            return None
        title = unicodedata.normalize("NFC", snippet.get("title", "")).strip()[:120]
        return Video(link="https://www.youtube.com/watch?v=" + item["id"], crops=[crop], words=[], source="found",
                     comments="mostly positive", checked=time.strftime("%Y-%m-%d", time.gmtime(self.clock())),
                     title={lang: title, "en": title}, by=(snippet.get("channelTitle") or "")[:60], language="",
                     about=unicodedata.normalize("NFC", about)[:2000])
