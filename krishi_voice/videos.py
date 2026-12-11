"""Farm videos on YouTube (and Instagram), chosen by the app's owner, found by voice.

A farmer says (through Wispr Flow, or typed) that they want to see a video: "Show me tomato videos",
"ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ", "टमाटर की खेती का वीडियो", "தக்காளி வீடியோ". The app picks the posts that fit from
data/videos.json and the page shows each one in YouTube's own player (or Instagram's), so the video keeps its creator's
name and link. When the owner's list has too few for a crop and YOUTUBE_API_KEY is set, krishi_voice/youtube.py
searches YouTube for more, in the farmer's language.

What is in data/videos.json is the owner's choice. The app never searches Instagram and never copies a video: it
only holds the links. Each entry:

    {"link": "https://www.youtube.com/watch?v=VIDEO_ID",       a public YouTube video, or an Instagram post or reel
                                                              (https://www.instagram.com/reel/SHORTCODE/) (required)
     "crops": ["tomato"],                                     crops of krishi_voice/catalogue.py it is about
     "words": ["drip irrigation", "ಹನಿ ನೀರಾವರಿ"],              other words, in any of the four languages
     "source": "official",                                    who posted it: "official" or "farmer" (required)
     "comments": "mostly positive",                           the owner's read of its comments (required):
                                                              "mostly positive", "mixed" or "mostly negative"
     "checked": "2026-12-11",                                 the day the owner read them (required)
     "title": {"en": "...", "kn": "..."},                     optional: a few words shown if the embed cannot load
     "by": "@creator",                                        optional: the creator, as Instagram shows it
     "language": "ta",                                        optional: the language spoken in the video
     "summary": {"kn": "...", "hi": "...", "en": "..."},      optional: what the video says, in other languages
     "voiceover": {"kn": ["0:00 ...", "0:07 ..."], ...},      optional: what is said, line by line, translated,
                                                              each line with the time in the video it starts
     "parts": [{"from": "1:55", "to": "2:43",                 optional: the parts of a YouTube video worth playing,
                "about": ["spacing", "நடவு", ...]}, ...]}     each with words for what it answers (see below)

The voiceover is read aloud by the page, line by line at those times, while the video plays, and each line is shown
above the video as it is read. YouTube's player tells the page where the video is, so the lines follow the video when
the farmer pauses, seeks or plays it again, and the video's own sound is turned down under them.

Parts: the farmer hears only the answer. A video often opens with a greeting and stops for a request to
subscribe. When the owner lists its parts, the page plays only those and skips the rest. When the question names
what a part is about ("red banana fertiliser", "செவ்வாழை உரம்"), only the parts about that are played; when it names
none of them ("how do I grow red banana?"), all the parts are played, in order, with the greeting and the
requests left out. A part's "about" words are matched like the video's own words, in any language.

A farmer may also ask how to grow a crop ("ಟೊಮೆಟೊ ಹೇಗೆ ಬೆಳೆಯುವುದು?", "how do I grow tomato?") without saying
"video". When the shelf has a video for that crop, the app shows it. When the video is in another language than
the farmer's (a Tamil farmer's video for a question asked in Kannada), the app reads out and shows the owner's
summary of the video in the farmer's language. The summary is the owner's: the app does not translate the video.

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
from .languages import CODES, devanagari_language
from .router import _hindi_hit, _kannada_hit, _norm, _scripts, _sentence, _south_hit, _tamil_hit, find_crops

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
    "వీడియో", "విడియో", "రీల్", "ఇన్‌స్టా", "വീഡിയോ", "വിഡിയോ", "റീൽ", "ഇൻസ്റ്റ",
    "व्हिडिओ", "व्हिडीओ", "विडिओ", "व्हिडियो"
]

# Words that ask how to grow a crop. A question needs one of each: a "how" word and a growing word. Kannada and
# Tamil are stems matched at the start of a word; the bare ಬೆಳೆ is left out, because it also means "crop".
HOW_WORDS = ["how", "ಹೇಗೆ", "ಹೇಗ", "कैसे", "कैसी", "எப்படி", "kaise", "hege", "eppadi", "ఎలా", "ఎట్లా", "ఏవిధంగా", "എങ്ങനെ", "എങ്ങിനെ",
             "कसे", "कशी", "कसा"]
GROW_WORDS = [
    "grow", "growing", "cultivate", "cultivation", "cultivating", "farming", "planting", "sow", "sowing",
    "ಬೆಳೆಯು", "ಬೆಳೆಯೋ", "ಬೆಳೆಯಲು", "ಬೆಳೆಯಬೇ", "ಬೆಳೆಸು", "ಬೆಳೆಸೋ", "ಬೆಳೆಸಬೇ", "ಕೃಷಿ", "ಬೇಸಾಯ", "ನಾಟಿ",
    "उगाएं", "उगाएँ", "उगाये", "उगाना", "उगाते", "उगाऊं", "खेती", "बुवाई", "बोएं", "ugana", "ugaye", "kheti",
    "வளர்ப்ப", "வளர்க்க", "சாகுபடி", "பயிரிட", "நடவு", "விவசாயம்",
    "పండించ", "సాగు", "పెంచాల", "పెంచడ", "పెంపక", "వ్యవసాయం", "నాటడ", "విత్తడ", "കൃഷി", "വളർത്ത",
    "നടുന്ന", "നടേണ്ട", "നടാൻ",
    "लागवड", "शेती", "पिकवायचे", "पिकवायची", "पिकवायचा", "पिकवावे", "लावायची", "लावायचे", "लावावी"
]

# The language a sentence is written in, by its letters: the videos in the farmer's own language come first.
_SCRIPT_LANG = {"kannada": "kn", "hindi": "hi", "tamil": "ta", "telugu": "te", "malayalam": "ml"}

_AT = re.compile(r"^\s*(\d{1,2}):([0-5]\d)\s+(\S.*)$")


def voiceover_lines(lines: Any) -> Optional[List[Dict[str, Any]]]:
    """["0:05 Plant them two metres apart", ...] -> [{"at": 5, "text": "Plant them two metres apart"}, ...],
    in time order. None when a line has no time in front, so a mistake is named instead of read at the wrong time."""
    if not isinstance(lines, list) or not lines:
        return None
    out = []
    for line in lines:
        found = _AT.match(line) if isinstance(line, str) else None
        if not found:
            return None
        out.append({"at": int(found.group(1)) * 60 + int(found.group(2)),
                    "text": unicodedata.normalize("NFC", found.group(3)).strip()})
    return sorted(out, key=lambda x: x["at"])


_CLOCK = re.compile(r"^\s*(\d{1,2}):([0-5]\d)\s*$")


def clock(value: Any) -> Optional[int]:
    """"3:41" -> 221 seconds; a number of seconds stays as it is. None when it is neither."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)) and value >= 0:
        return int(value)
    found = _CLOCK.match(value) if isinstance(value, str) else None
    return int(found.group(1)) * 60 + int(found.group(2)) if found else None


def video_parts(raw: Any) -> Tuple[List[Dict[str, Any]], List[str]]:
    """The owner's parts of a video: [{"from": 115, "to": 163, "about": [...]}, ...] in time order, and a note for
    each part that cannot be used (no times, an end before its start, or overlapping the part before)."""
    parts, wrong = [], []
    for n, part in enumerate(raw if isinstance(raw, list) else [], 1):
        start = clock(part.get("from")) if isinstance(part, dict) else None
        end = clock(part.get("to")) if isinstance(part, dict) else None
        if start is None or end is None or end <= start:
            wrong.append("part %d needs \"from\" and \"to\" as 1:55, with \"to\" after \"from\"" % n)
            continue
        about = [unicodedata.normalize("NFC", w).strip() for w in part.get("about") or []
                 if isinstance(w, str) and w.strip()]
        parts.append({"from": start, "to": end, "about": about})
    parts.sort(key=lambda p: p["from"])
    kept = []
    for p in parts:
        if kept and p["from"] < kept[-1]["to"]:
            wrong.append("the part from %d:%02d overlaps the one before it" % divmod(p["from"], 60))
            continue
        kept.append(p)
    return kept, wrong


_LINK = re.compile(r"^https?://(?:www\.)?instagram\.com/(p|reel|reels|tv)/([A-Za-z0-9_-]{5,40})/?(?:[?#].*)?$")
_YOUTUBE = [re.compile(r"^https?://(?:www\.|m\.)?youtube\.com/watch\?(?:[^#]*&)?v=([A-Za-z0-9_-]{11})(?:[&#].*)?$"),
            re.compile(r"^https?://youtu\.be/([A-Za-z0-9_-]{11})/?(?:[?#].*)?$"),
            re.compile(r"^https?://(?:www\.|m\.)?youtube\.com/(?:shorts|embed|live)/([A-Za-z0-9_-]{11})/?(?:[?#].*)?$")]


def youtube_id(link: Any) -> Optional[str]:
    """The video's id in a YouTube link, or None."""
    if not isinstance(link, str):
        return None
    for pattern in _YOUTUBE:
        found = pattern.match(link.strip())
        if found:
            return found.group(1)
    return None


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
    if "telugu" in scripts:
        return _south_hit(word, s.telugu, "telugu", word_start=True)
    if "malayalam" in scripts:
        return _south_hit(word, s.malayalam, "malayalam", word_start=True)
    return (" " + _norm(word) + " ") in s.latin


def asks_for_videos(text: Any) -> bool:
    return any(said(w, text) for w in VIDEO_WORDS)


def asks_how_to_grow(text: Any) -> bool:
    """A question about how to grow something: "ಟೊಮೆಟೊ ಹೇಗೆ ಬೆಳೆಯುವುದು?", "टमाटर की खेती कैसे करें?"."""
    return any(said(w, text) for w in HOW_WORDS) and any(said(w, text) for w in GROW_WORDS)


def _plant_name(key: str) -> str:
    """The English name of a crop of catalogue.CROPS or of plants.PLANTS (found videos can be about either)."""
    from .plants import PLANTS     # here, not at the top: plants.py reads nearby.py
    return (cat.CROPS.get(key) or PLANTS.get(key) or {"en": key})["en"]


def asked_in(text: Any) -> Optional[str]:
    """The language of the sentence's letters (kn, hi, mr, ta, te or ml), or None for Latin letters or a mix.
    Devanagari is Hindi or Marathi, told apart by the small words around the names."""
    found = {_SCRIPT_LANG[k] for k in _scripts(str(text or "")) if k in _SCRIPT_LANG}
    lang = found.pop() if len(found) == 1 else None
    return devanagari_language(str(text)) if lang == "hi" else lang


def clean_link(link: Any) -> Optional[str]:
    """A public YouTube video, written one way: https://www.youtube.com/watch?v=VIDEO_ID, or an Instagram post or
    reel, written one way: https://www.instagram.com/reel/SHORTCODE/. None for anything else, so nothing but a
    YouTube video or an Instagram post is ever put on the page."""
    found_id = youtube_id(link)
    if found_id:
        return "https://www.youtube.com/watch?v=" + found_id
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
    language: str = ""
    summary: Dict[str, str] = field(default_factory=dict)
    voiceover: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    parts: List[Dict[str, Any]] = field(default_factory=list)
    about: str = ""        # a found video's title, description and tags, kept only to rank it against the question

    def answer(self, question: Any = "") -> Optional[List[Dict[str, int]]]:
        """The parts to play for this question: the parts whose words it says, or all the parts when it says none
        of them. None when the owner listed no parts (the whole video plays)."""
        if not self.parts:
            return None
        asked = [p for p in self.parts if question and any(said(w, question) for w in p["about"])]
        return [{"from": p["from"], "to": p["to"]} for p in (asked or self.parts)]

    def view(self, question: Any = "") -> Dict[str, Any]:
        """What the page needs to show it. summary has only the languages the owner wrote it in. play: the parts
        to play for the question that asked for it, or None for the whole video."""
        title = {lang: self.title.get(lang) or self.title.get("en") or "" for lang in CODES} if self.title else None
        found_id = youtube_id(self.link)
        return {"link": self.link, "kind": "youtube" if found_id else "instagram", "youtube_id": found_id,
                "by": self.by, "title": title, "source": self.source,
                "comments": self.comments, "checked": self.checked,
                "crops": [_plant_name(c) for c in self.crops],
                "spoken": self.language or None, "summary": dict(self.summary) or None,
                "voiceover": {k: list(v) for k, v in self.voiceover.items()} or None,
                "play": self.answer(question) if found_id else None}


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
                skipped.append("video %d: %r is not a link to a YouTube video or a public Instagram post or reel"
                               % (n, entry.get("link")))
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
            language = str(entry.get("language") or "").strip().lower()
            if language and language not in CODES:
                skipped.append('video %d: language %r is not one of %s, so it is left out'
                               % (n, language, ", ".join(CODES)))
                language = ""
            summary = entry.get("summary") if isinstance(entry.get("summary"), dict) else {}
            summary = {k: unicodedata.normalize("NFC", str(v)).strip() for k, v in summary.items()
                       if k in CODES and k != language and str(v).strip()}
            voiceover = {}
            raw_voice = entry.get("voiceover") if isinstance(entry.get("voiceover"), dict) else {}
            for lang, lines in raw_voice.items():
                parsed = voiceover_lines(lines)
                if lang in CODES and lang != language and parsed:
                    voiceover[lang] = parsed
                else:
                    skipped.append('video %d: the %r voiceover is left out: each line needs its time in front, as '
                                   '"0:05 ...", in kn, hi, ta or en, and not in the video\'s own language' % (n, lang))
            parts, wrong = video_parts(entry.get("parts"))
            skipped.extend("video %d: %s, so it is left out" % (n, w) for w in wrong)
            seen.add(link)
            videos.append(Video(link=link, crops=crops, words=words, source=source, comments=comments,
                                checked=checked, title=title, by=by.strip()[:60], language=language,
                                summary=summary, voiceover=voiceover, parts=parts))
        return cls(videos, skipped)

    def __bool__(self) -> bool:
        return bool(self.videos)

    def covers(self, text: str) -> bool:
        """Does the sentence name a crop the shelf has a video for?"""
        named = find_crops(_sentence(text))
        return any(c in v.crops for v in self.videos for c in named)

    def find(self, text: str, remembered_crop: Optional[str] = None) -> Tuple[List[Video], Optional[str], str]:
        """The videos for a sentence that asks for videos, best first, at most MAX_SHOWN.

        Returns (videos, crop, how): crop is the crop they are about, when the sentence (or, failing that, the
        conversation) names one; how says how they were picked, for the judge panel. An empty list with a crop
        means the farmer named a crop the shelf has no video for. Videos in the language the sentence is written
        in come first; the others keep the owner's order.
        """
        s = _sentence(text)
        lang = asked_in(text)
        first = lambda found: sorted(found, key=lambda v: 0 if lang and v.language == lang else 1)[:MAX_SHOWN]
        from .plants import PLANTS, find_plants     # here, not at the top: plants.py reads nearby.py, which is larger
        named = find_plants(s)
        if named:
            fits = [v for v in self.videos if any(c in v.crops for c in named)]
            return first(fits), named[0], "the crop named: " + ", ".join(PLANTS[c]["en"] for c in named)
        by_words = [v for v in self.videos if any(said(w, s) for w in v.words)]
        if by_words:
            return first(by_words), None, "words listed with the videos"
        if remembered_crop:
            fits = [v for v in self.videos if remembered_crop in v.crops]
            if fits:
                return first(fits), remembered_crop, ("the crop the conversation remembers: "
                                                      + cat.CROPS[remembered_crop]["en"])
        return first(self.videos), None, "no crop or topic named: the first videos on the list"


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
