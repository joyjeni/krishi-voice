"""Puts the videos found on YouTube in the order that best fits the farmer's question.

YouTube's own order is about the crop, not the question: for "how do I put fertilizer on my paddy field?" a short
clip about a black rice variety can come first and the fertilizer video second. This module reranks the found
videos with the scoring of Jenisha's SessionRerank+ (github.com/joyjeni/session-aware-toolbench-rerank,
agri_extension/sessionrerank_plus.py), rebuilt with the Python standard library:

    total = (1 - lam) * (s_sem + s_profile) + lam * s_session

  - s_sem, how close the question is to the video: the cosine of the two texts' letter trigrams (in place of the
    Gemma embedding, so Tamil, Kannada and the other scripts match across word endings), the title weighing
    TITLE_SHARE and the title, description and tags together the rest, plus TOPIC_WEIGHT when the
    video names the topic the question asks about (fertilizer, water, seeds), plus CROP_WEIGHT when it names the crop.
  - s_profile, the farmer's profile mask: a bonus when the title is in the language the question was asked in.
  - s_session, the session term: how close the video is to the questions asked earlier in the same conversation,
    the latest weighing most (GAMMA ** steps back), as the co-activation cache weighs recent tools.
  - lam is SESSION_WEIGHT when the conversation has earlier questions, and 0 on its first question.

Only the order changes: no video is added or dropped here.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import catalogue as cat
from .plants import find_plants
from .router import names_topic
from .videos import asked_in

TOPIC_WEIGHT = 0.5
CROP_WEIGHT = 0.2
LANGUAGE_WEIGHT = 0.1
SESSION_WEIGHT = 0.3
TITLE_SHARE = 0.7
GAMMA = 0.7

_NOT_LETTERS = re.compile(r"[\W_]+", re.UNICODE)


def _grams(text: str) -> Counter:
    """Letter trigrams of each word, with a space on each side so word starts and ends count."""
    words = _NOT_LETTERS.sub(" ", unicodedata.normalize("NFC", str(text or "")).lower()).split()
    out: Counter = Counter()
    for w in words:
        w = " " + w + " "
        for i in range(len(w) - 2):
            out[w[i:i + 3]] += 1
    return out


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    dot = sum(n * b[g] for g, n in a.items() if g in b)
    return dot / (math.sqrt(sum(n * n for n in a.values())) * math.sqrt(sum(n * n for n in b.values())))


def _text(video: Any) -> str:
    title = " ".join(v for v in (getattr(video, "title", None) or {}).values() if v)
    return " ".join([title, getattr(video, "about", "") or "", " ".join(getattr(video, "words", None) or [])])


def _names_crop(crop: Optional[str], text: str) -> bool:
    return bool(crop) and crop in find_plants(text)


def score(video: Any, question: str, topic: Optional[str] = None, crop: Optional[str] = None,
          earlier: Sequence[str] = ()) -> Dict[str, float]:
    """The parts of the score and their total, each rounded for the judge's view."""
    text = _text(video)
    grams = _grams(text)
    asked = _grams(question)
    title = " ".join(v for v in (getattr(video, "title", None) or {}).values() if v)
    # The title says what the video is about; a description also carries links, hashtags and other videos' names.
    words = TITLE_SHARE * _cosine(asked, _grams(title)) + (1 - TITLE_SHARE) * _cosine(asked, grams)
    on_topic = 1.0 if topic and names_topic(text, topic) else 0.0
    on_crop = 1.0 if _names_crop(crop, text) else 0.0
    sem = words + TOPIC_WEIGHT * on_topic + CROP_WEIGHT * on_crop
    lang = asked_in(question)
    profile = LANGUAGE_WEIGHT if lang and asked_in(title) == lang else 0.0
    session = 0.0
    if earlier:
        weights = [GAMMA ** i for i in range(len(earlier))]
        session = sum(w * _cosine(_grams(q), grams) for w, q in zip(weights, reversed(list(earlier)))) / sum(weights)
    lam = SESSION_WEIGHT if earlier else 0.0
    total = (1 - lam) * (sem + profile) + lam * session
    return {"total": round(total, 3), "words": round(words, 3), "topic": on_topic, "crop": on_crop,
            "language": round(profile, 3), "session": round(session, 3)}


def rerank(videos: Sequence[Any], question: str, topic: Optional[str] = None, crop: Optional[str] = None,
           earlier: Sequence[str] = ()) -> List[Tuple[Any, Dict[str, float]]]:
    """The videos, best fit first, each with its score. Ties keep YouTube's order."""
    scored = [(v, score(v, question, topic, crop, earlier)) for v in videos]
    order = sorted(range(len(scored)), key=lambda i: (-scored[i][1]["total"], i))
    return [scored[i] for i in order]


def explain(ranked: Sequence[Tuple[Any, Dict[str, float]]], lang: str = "en") -> str:
    """One line for the judge's view: each video's place, title and score parts."""
    parts = []
    for n, (v, s) in enumerate(ranked, start=1):
        title = ((getattr(v, "title", None) or {}).get(lang) or (getattr(v, "title", None) or {}).get("en") or "")[:60]
        parts.append("%d. %s (%.2f: words %.2f, topic %d, crop %d, language %.2f, session %.2f)"
                     % (n, title, s["total"], s["words"], s["topic"], s["crop"], s["language"], s["session"]))
    return "; ".join(parts)
