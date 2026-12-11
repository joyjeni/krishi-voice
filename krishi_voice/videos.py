"""Farm videos on Instagram, chosen by the app's owner, found by voice.

A farmer says (through Wispr Flow, or typed) that they want to see a video: "Show me tomato videos",
"ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ", "टमाटर की खेती का वीडियो", "தக்காளி வீடியோ". The app picks the posts that fit from
data/videos.json and the page shows each one with Instagram's own embed, so the video plays in Instagram's player
and keeps its creator's name and link.

What is in data/videos.json is the owner's choice. The app never searches Instagram and never copies a video: it
only holds the links. Each entry:

    {"link": "https://www.instagram.com/reel/SHORTCODE/",     the public post or reel (required)
     "crops": ["tomato"],                                     crops of krishi_voice/catalogue.py it is about
     "words": ["drip irrigation", "ಹನಿ ನೀರಾವರಿ"],              other words, in any of the four languages
     "source": "official",                                    who posted it: "official" or "farmer" (required)
     "comments": "mostly positive",                           the owner's read of its comments (required):
                                                              "mostly positive", "mixed" or "mostly negative"
     "checked": "2026-12-11",                                 the day the owner read them (required)
     "title": {"en": "...", "kn": "..."},                     optional: a few words shown if the embed cannot load
     "by": "@creator"}                                        optional: the creator, as Instagram shows it

The owner's rule for choosing: posts from official sources (a university, a department, a KVK, a research body) and
from farmers who post good content, judged by what viewers say. A post whose comments are mostly negative is not
shown. The app cannot read Instagram comments itself (Instagram's embed gives no comments, and its API reads the
comments of the account's own posts only), so the owner reads them and writes down what she found. An entry
without that check is not shown.

An entry that cannot be used (not an Instagram post or reel link, no crop and no words, no source, no check of its
comments, or comments that are mostly negative) is skipped and named in the check: python -m krishi_voice.videos
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from . import catalogue as cat
from .languages import CODES
from .router import _hindi_hit, _kannada_hit, _norm, _scripts, _sentence, _tamil_hit, find_crops

MAX_SHOWN = 3
SOURCES = ("official", "farmer")
COMMENTS = ("mostly positive", "mixed", "mostly negative")
_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Words that ask to see a video, in each language. Kannada and Tamil are matched at the start of a word, so the
# stem ವಿಡಿಯ covers ವಿಡಿಯೋ, ವಿಡಿಯೊ and ವಿಡಿಯೋಗಳು; Hindi words also match their plural forms.
VIDEO_WORDS = [
    "video", "videos", "vidio", "vidios", "reel", "reels", "clip", "clips", "instagram", "insta",
    "ವಿಡಿಯ", "ವೀಡಿಯ", "ವಿಡಿಯೊ", "ರೀಲ್", "ಇನ್ಸ್ಟಾ", "ಇನ್‌ಸ್ಟಾ",
    "वीडियो", "विडियो", "वीडियोज", "विडियोज", "रील", "रील्स", "इंस्टा", "इंस्टाग्राम",
    "வீடியோ", "விடியோ", "காணொளி", "காணொலி", "ரீல்", "இன்ஸ்டா",
]

_LINK = re.compile(r"^https?://(?:www\.)?instagram\.com/(p|reel|reels|tv)/([A-Za-z0-9_-]{5,40})/?(?:[?#].*)?$")


def said(word: str, text: Any) -> bool:
    """Is this word in the sentence? Matched the way the router matches its own words, by the word's script."""
    s = _sentence(text)
    scripts = _scripts(word)
    if "kannada" in scripts:
        return _kannada_hit(word, s.text, word_start=True)
    if "hindi" in scripts:
        return _hindi_hit(word, s.hindi)
    if "tamil" in scripts:
        return _tamil_hit(word, s.tamil, word_start=True)
    return (" " + _norm(word) + " ") in s.latin


def asks_for_videos(text: Any) -> bool:
    return any(said(w, text) for w in VIDEO_WORDS)


def clean_link(link: Any) -> Optional[str]:
    """A public Instagram post or reel link, written one way: https://www.instagram.com/reel/SHORTCODE/.
    None for anything else, so nothing but an Instagram post is ever put on the page."""
    found = _LINK.match(link.strip()) if isinstance(link, str) else None
    if not found:
        return None
    kind = "reel" if found.group(1) in ("reel", "reels") else found.group(1)
    return "https://www.instagram.com/%s/%s/" % (kind, found.group(2))


@dataclass
class Video:
    link: str
    crops: List[str]
    words: List[str]
    source: str = "official"
    comments: str = "mostly positive"
    checked: str = ""
    title: Dict[str, str] = field(default_factory=dict)
    by: str = ""

    def view(self) -> Dict[str, Any]:
        """What the page needs to show it."""
        title = {lang: self.title.get(lang) or self.title.get("en") or "" for lang in CODES} if self.title else None
        return {"link": self.link, "by": self.by, "title": title, "source": self.source,
                "comments": self.comments, "checked": self.checked,
                "crops": [cat.CROPS[c]["en"] for c in self.crops]}


class Shelf:
    """The owner's videos, read once from data/videos.json."""

    def __init__(self, videos: Optional[List[Video]] = None, skipped: Optional[List[str]] = None) -> None:
        self.videos = videos or []
        self.skipped = skipped or []

    @classmethod
    def from_file(cls, path: str) -> "Shelf":
        """Read the file. A missing file is an empty shelf; an entry that cannot be used is skipped and named,
        so one wrong link never stops the server."""
        try:
            with open(path, encoding="utf-8") as f:
                raw = json.load(f)
        except FileNotFoundError:
            return cls()
        except (OSError, ValueError) as exc:
            return cls(skipped=["%s cannot be read: %s" % (path, exc)])
        return cls.from_data(raw)

    @classmethod
    def from_data(cls, raw: Any) -> "Shelf":
        entries = raw.get("videos") if isinstance(raw, dict) else None
        if not isinstance(entries, list):
            return cls(skipped=['the file needs a list under "videos"'])
        videos, skipped, seen = [], [], set()
        for n, entry in enumerate(entries, 1):
            if not isinstance(entry, dict):
                skipped.append("video %d is not an object" % n)
                continue
            link = clean_link(entry.get("link"))
            if not link:
                skipped.append("video %d: %r is not a link to a public Instagram post or reel" % (n, entry.get("link")))
                continue
            if link in seen:
                skipped.append("video %d: %s is listed twice" % (n, link))
                continue
            crops, unknown = [], []
            for crop in entry.get("crops") or []:
                (crops if crop in cat.CROPS else unknown).append(crop)
            if unknown:
                skipped.append("video %d: crop %s is not in the catalogue, so it is left out (use: %s)"
                               % (n, ", ".join(map(str, unknown)), ", ".join(list(cat.CROPS)[:6]) + ", ..."))
            words = [unicodedata.normalize("NFC", w).strip() for w in entry.get("words") or []
                     if isinstance(w, str) and w.strip()]
            if not crops and not words:
                skipped.append("video %d: %s has no crop and no words, so nothing would find it" % (n, link))
                continue
            source = str(entry.get("source") or "").strip().lower()
            if source not in SOURCES:
                skipped.append('video %d: %s needs "source": "official" or "farmer"' % (n, link))
                continue
            comments = str(entry.get("comments") or "").strip().lower()
            checked = str(entry.get("checked") or "").strip()
            if comments not in COMMENTS or not _DAY.match(checked):
                skipped.append('video %d: %s needs "comments" (%s) and "checked" (the day, as 2026-12-11): read '
                               "its comments first" % (n, link, ", ".join(COMMENTS)))
                continue
            if comments == "mostly negative":
                skipped.append("video %d: %s has mostly negative comments, so it is not shown" % (n, link))
                continue
            title = entry.get("title")
            title = {"en": title} if isinstance(title, str) else title if isinstance(title, dict) else {}
            title = {k: str(v) for k, v in title.items() if k in CODES and str(v).strip()}
            by = entry.get("by") if isinstance(entry.get("by"), str) else ""
            seen.add(link)
            videos.append(Video(link=link, crops=crops, words=words, source=source, comments=comments,
                                checked=checked, title=title, by=by.strip()[:60]))
        return cls(videos, skipped)

    def __bool__(self) -> bool:
        return bool(self.videos)

    def find(self, text: str, remembered_crop: Optional[str] = None) -> Tuple[List[Video], Optional[str], str]:
        """The videos for a sentence that asks for videos, best first, at most MAX_SHOWN.

        Returns (videos, crop, how): crop is the crop they are about, when the sentence (or, failing that, the
        conversation) names one; how says how they were picked, for the judge panel. An empty list with a crop
        means the farmer named a crop the shelf has no video for.
        """
        s = _sentence(text)
        named = find_crops(s)
        if named:
            fits = [v for v in self.videos if any(c in v.crops for c in named)]
            return fits[:MAX_SHOWN], named[0], "the crop named: " + ", ".join(cat.CROPS[c]["en"] for c in named)
        by_words = [v for v in self.videos if any(said(w, s) for w in v.words)]
        if by_words:
            return by_words[:MAX_SHOWN], None, "words listed with the videos"
        if remembered_crop:
            fits = [v for v in self.videos if remembered_crop in v.crops]
            if fits:
                return fits[:MAX_SHOWN], remembered_crop, ("the crop the conversation remembers: "
                                                           + cat.CROPS[remembered_crop]["en"])
        return self.videos[:MAX_SHOWN], None, "no crop or topic named: the first videos on the list"


def main(argv: List[str]) -> int:
    """Check data/videos.json: python -m krishi_voice.videos [path]"""
    import os
    path = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                      "data", "videos.json")
    shelf = Shelf.from_file(path)
    print("%s: %d video(s) ready" % (path, len(shelf.videos)))
    for v in shelf.videos:
        print("  %s  crops: %s  words: %s" % (v.link, ", ".join(v.crops) or "-", ", ".join(v.words) or "-"))
    for line in shelf.skipped:
        print("  skipped: " + line)
    return 1 if shelf.skipped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
