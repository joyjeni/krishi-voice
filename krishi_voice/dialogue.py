"""The conversation: what the app does with each thing the farmer says.

One call to Dialogue.turn() is one turn. The reply says what to speak, what to show, and
which buttons to offer. The rules, in order:

  nothing heard                 -> "I could not hear you"; after two misses show the four buttons
  a script the app cannot read  -> "I work in Kannada, Hindi, Tamil and English for now" and the helpline
  speech recogniser not sure    -> ask once to say it again slowly
  a topic no service covers     -> "I cannot answer questions about X" and the helpline
  two services fit              -> ask which of the two (equal scores, or each a clear match on its own)
  only a weak hint of a service -> ask "Is this about X?"
  the sentence is one word      -> ask "Is this about X?": one word is never answered straight away
  a follow-up with no topic     -> reuse the last service if it can take one, else ask for the full question
  nothing fits                  -> "I am not sure, I will not guess" and the helpline
  a service fits, by voice      -> say back what the app understood ("I understood this: you want the rain
                                   forecast for Kolar district for the coming days. Is that right?") and
                                   answer only after a yes. A no drops what was taken from that question.
  a service fits                -> answer from its source, name the source, ask for another question

Every answer is a fixed line from strings.py, or is computed from a live forecast or from
the owner's price file. Nothing is generated, so the app cannot make up an answer.

Every reply also carries "explain": what arrived, the words that counted, each step of the
decision in plain English, and where the answer came from. The page shows it in judge mode
("How it decided") and the test log keeps it. The steps are written at the same lines of
code that make the decision, so they cannot drift from what the app did.

Three more parts of "explain" show how a conversation of several turns is handled:

  ranking   all six services for the sentence, best first. Each has points from the words of
            the sentence and points from the conversation (see _rank). _route() decides from
            this table and from nothing else.
  route     the rule that sent the sentence to a service, or the reason it was not sent.
  evidence  every fact the answer rests on, and where each came from: this sentence, an
            earlier turn of the conversation (with its number), a tap, or the named source.

The conversation record is small: the district, the crop and the last service answered. Each
is kept with the number of the turn it came from, so an answer that uses one can say so.
"""
from __future__ import annotations

import datetime as dt
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import catalogue as cat
from .prices import PriceBook
from .router import Reading, _sentence, find_crops, find_topic, find_video_topic, guess_district, spare_words, understand
from . import nearby
from .languages import CODES, Line
from .farm import LANGUAGE_NAMES, AdvisorError, language_of
from .mandi import DAYS_BACK, FRESH_DAYS, NAMED_FORMS
from .strings import date_words, join, phrase
from .videos import MAX_SHOWN, asked_in, asks_for_videos, asks_how_to_grow
from .youtube import CANDIDATES, INDIA_ONLY_TOPICS, TOPIC_SEARCH
from .plants import PLANTS, find_plants
from .rerank import explain as explain_rank, rerank
from .weather import IST, Forecasts, WeatherUnavailable, millimetres

LOW_CONFIDENCE = 0.5      # below this: ask to say it again slowly (once)
# A question that came by voice is never answered until the farmer has said yes to what the app understood.
# The browser's confidence does not decide this. In the Kannada voice test of 4 December 2026
# (docs/kannada_voice_test.md) sentences with a hearing error scored up to 0.79, and a wrong word at a high
# score was answered without a check. The check is now made every time.
# These four answers use nothing but the service, so a yes to "Is this about X?" is already that check.
FIXED_LINE_SERVICES = ("pest", "insurance", "pmkisan", "helpline")
MISSES_BEFORE_BUTTONS = 2
MAX_LOG_TURNS = 200
MAX_SESSIONS = 200
CLEAR_SCORE = 2           # the points a service needs before the app answers without asking first
CARRY_SERVICES = ("weather", "price")     # a follow-up with no service word can lean on these two

# How a fact came into the conversation record, in the words of the judge panel.
SAID, REPLIED, TAPPED = "said in the sentence", "given in reply to the app's question", "tapped on a button"
PLACED = "worked out by the farm model from the place the farmer named in reply to the app's question"
FARM_SERVICES = ("farm", "pest")          # a follow-up can lean on an answer of the farm model

# The routing rules, in the words of the judge panel. The code names the one it used at the line that uses it.
ROUTES = {
    "clear": "Clear match: the words of this sentence point to one service.",
    "carried": "Carried over: no service word in this sentence, and it leans on the last question answered.",
    "backed": "Backed by the conversation: a weak match that the question before this one supports.",
    "safety": "Safety rule: a request for a chemical or a dose always gets the pest safety line.",
    "farm": "Farm model: no checked source covers this question, so the language model the owner set up writes "
            "the answer. It is marked as AI and given with the helpline.",
    "tap": "Chosen by a tap on a service button.",
    "yes": "Chosen by the farmer's yes to the app's question \"Is this about ...?\"",
    "picked": "Chosen by the farmer between the two services the app offered.",
    "tie": "Not routed: two services fit, equally or each with a clear match, so the app asks which one.",
    "weak": "Not routed: only a weak hint of a service, so the app asks before answering.",
    "one_word": "Not routed: the sentence is a single word. One word is never answered straight away, so the "
                "app asks before answering.",
    "not_covered": "Not routed: the question is about a topic none of the six services covers. The app has no "
                   "checked source for it, so it says so and gives the helpline. It does not guess.",
    "no_topic": "Not routed: it reads like a follow-up, and there is no earlier question that it can be carried "
                "over to, so the app asks for the full question.",
    "no_source": "Not routed: a full question about a crop that none of the six services covers. The app has no "
                 "checked source for it, so it says so and gives the helpline. It does not guess.",
    "short": "Not routed: too little was said, so the app asks to say it again.",
    "none": "Not routed: no word points to a service. The app gives the helpline and does not guess.",
    "offer": "A seller's offer: the sentence says, in the first person, that the speaker is selling something. "
             "It goes to none of the six services. It is said back, and shown to buyers nearby only after a yes.",
    "more": "The reply to \"Do you have another question?\": a yes or a no on its own.",
    "after_video": "Asked together with farm videos: the sentence that asked for the videos also asked for a "
                   "price or the weather. The videos come first; once one has played, this answer follows.",
    "videos": "A request for farm videos: the sentence asks to see a video. It goes to none of the six services. "
              "The app shows Instagram posts its owner chose, found by the crop or the words named.",
    "ask": "A seller's answer to a buyer: a buyer's page had asked this seller to keep an item, the request was "
           "read out, and the seller says yes or no. With a yes the code is given to both; with a no, to nobody.",
}

# What the app is waiting for after it has asked something, in the words of the judge panel.
WAITING = {
    "understood": "a yes or a no (did the app understand the question)",
    "service_yes_no": "a yes or a no (is it about this service)",
    "service": "a choice between two services",
    "district": "the district",
    "crop": "the crop",
    "offer": "a yes or a no (shall the app show this offer to buyers nearby)",
    "ask": "a yes or a no (can the seller keep the item for a buyer who has asked)",
}

# Where the text of an answer comes from, in the words of the judge panel.
SOURCE_KINDS = {
    "live": "fetched from the live service for this question",
    "copy": "the kept copy of a live fetch (each district is kept for 30 minutes)",
    "file": "a row of the owner's price file",
    "report": "dated rows of the official mandi price reports, kept in data/mandi",
    "fixed": "a fixed line written into the app",
    "seller": "the seller's own words, said back and confirmed by the seller; not checked by the app",
    "model": "written for this question by the farm model the owner set up; not checked by the app or a person",
    "none": "no source could be used, so no answer is given",
    # The voice service router (platform.py): every customer other than Krishi Voice.
    "kb": "the customer's own answer, from its config: written by the customer, not checked by this app",
    "request": "a request filled in by voice, said back and confirmed by the caller; in this demo it is kept in the "
               "conversation and sent nowhere",
}


# How many earlier video questions the reranker weighs.
ASKED_KEPT = 4
# Services whose answers belong to India alone: a found video for them must name no other country (youtube.abroad).
INDIA_ONLY = ("price", "insurance", "pmkisan")


@dataclass
class Session:
    id: str
    district: Optional[str] = None
    crop: Optional[str] = None
    last_service: Optional[str] = None
    last_question: Optional[str] = None
    pending: Optional[Dict[str, Any]] = None      # a question the app has asked and is waiting on
    offer: Optional[Dict[str, Any]] = None        # a seller's offer said back, waiting for a yes (nearby.py)
    misses: int = 0                               # turns in a row that were not heard or not understood
    noes: int = 0                                 # "no" answers in a row to "I understood this: ..."
    spoken: bool = False                          # the question in hand came by microphone
    checked: bool = False                         # the farmer has said yes to what the app understood of it
    before: Optional[Dict[str, Any]] = None       # the district and the crop as they were before that question
    slow_asked: bool = False                      # "say it again, slowly" is asked only once per question
    buttons: bool = False                         # the four large buttons are showing
    more_asked: bool = False                      # the last answer ended with "Do you have another question?"
    after_video: Optional[Dict[str, Any]] = None  # a price or weather question asked with videos, answered after them
    asked: List[str] = field(default_factory=list)  # the last few video questions, for rerank.py's session term
    log: List[Dict[str, Any]] = field(default_factory=list)
    trace: List[Dict[str, Any]] = field(default_factory=list)    # each turn in full, for the page at /analysis
    turns: int = 0                                # turns taken so far; the first turn is number 1
    # Where each fact of the record came from: {"district": {"turn": 2, "how": "said in the sentence"}, ...}
    origins: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    started: float = field(default_factory=time.time)
    current: Dict[str, Any] = field(default_factory=dict)        # how this turn arrived and what was decided
    lock: Any = field(default_factory=threading.Lock, repr=False)  # one turn at a time per session

    def forget(self) -> None:
        """Start over: forget the district, the crop and the last question. The test log is kept."""
        self.district = self.crop = self.last_service = self.last_question = self.pending = self.offer = None
        self.after_video = None
        self.asked = []
        self.origins = {}
        self.misses = self.noes = 0
        self.slow_asked = self.buttons = self.spoken = self.checked = self.more_asked = False
        self.before = None


class Sessions:
    """Sessions held in memory only. Nothing is written to disk."""

    def __init__(self) -> None:
        self._all: Dict[str, Session] = {}
        self._lock = threading.Lock()

    def get(self, session_id: Optional[str]) -> Session:
        with self._lock:
            if session_id and session_id in self._all:
                return self._all[session_id]
            if len(self._all) >= MAX_SESSIONS:                    # drop the oldest
                oldest = min(self._all.values(), key=lambda s: s.started)
                del self._all[oldest.id]
            session = Session(id=uuid.uuid4().hex[:12])
            self._all[session.id] = session
            return session

    def find(self, session_id: str) -> Optional[Session]:
        with self._lock:
            return self._all.get(session_id)

    def all(self) -> List[Session]:
        with self._lock:
            return sorted(self._all.values(), key=lambda s: -s.started)



def _with(found: List[Any]) -> str:
    """The end of a turn's outcome when farm videos were shown in place of an answer."""
    return ", %d video%s shown instead" % (len(found), "" if len(found) == 1 else "s") if found else ""

def _name(table: Dict[str, Dict[str, Any]], key: str) -> Line:
    return {lang: table[key][lang] for lang in CODES}


def _km(a: Dict[str, Any], b: Dict[str, Any]) -> int:
    """Kilometres between two places with lat and lon, along the earth, to the nearest 5."""
    import math
    la1, lo1, la2, lo2 = (math.radians(x) for x in (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    km = 2 * 6371 * math.asin(math.sqrt(h))
    return max(5, int(round(km / 5.0)) * 5)


def _service_name(key: str) -> Line:
    return phrase("farm_name") if key == "farm" else dict(cat.SERVICES[key]["name"])


def _names(table: Dict[str, Dict[str, Any]], keys: Optional[List[str]] = None) -> Line:
    return {lang: ", ".join(table[k][lang] for k in (keys or list(table))) for lang in CODES}


def _options(prefix: str, table: Dict[str, Dict[str, Any]], keys: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    return [{"id": "%s:%s" % (prefix, k), "label": _name(table, k)} for k in (keys or list(table))]


def _service_options(keys: List[str]) -> List[Dict[str, Any]]:
    return [{"id": "service:%s" % k, "label": _service_name(k)} for k in keys]


def _district_options() -> List[Dict[str, Any]]:
    """Every district as a button, in the order of the English names."""
    return _options("district", cat.DISTRICTS, sorted(cat.DISTRICTS, key=lambda k: cat.DISTRICTS[k]["en"]))


YES_NO = [{"id": "yes", "label": phrase("yes")}, {"id": "no", "label": phrase("no")}]


def time_words(when: dt.datetime) -> Line:
    """27 November 2026, 14:05 IST (Indian time, 24-hour clock)."""
    when = when.astimezone(IST)
    day = date_words(when.date().isoformat())
    clock = when.strftime("%H:%M")
    return {lang: "%s, %s%s" % (day[lang], clock, " IST" if lang == "en" else "") for lang in CODES}


def reading_view(reading: Reading) -> Dict[str, Any]:
    """What the router took from one sentence, laid out for the judge panel and the listening check."""
    services = []
    for key, score in reading.ranked():
        weights = dict(cat.SERVICES[key]["keywords"])
        services.append({"id": key, "name": cat.SERVICES[key]["name"]["en"], "score": score,
                         "words": [{"word": w, "weight": weights.get(w, cat.HOW_MUCH_WEIGHT)}
                                   for w in reading.matched.get(key, [])]})
    flags = []
    if reading.unsafe:
        flags.append("asks for a chemical or a dose")
    elif reading.amount:
        flags.append("has a word for an amount")
    if reading.tomorrow:
        flags.append("says tomorrow")
    if reading.follow_up:
        flags.append("has a follow-up word")
    if reading.other_script:
        flags.append("is written in %s script" % reading.other_script)
    for key, words in reading.held.items():
        flags.append("%s: weak words only (%s), held to 1" % (cat.SERVICES[key]["name"]["en"], ", ".join(words)))
    for key, words in reading.set_aside.items():
        flags.append("%s words set aside (%s): asks what a crop needs" % (cat.SERVICES[key]["name"]["en"],
                                                                          ", ".join(words)))
    if reading.topic:
        flags.append("names a topic no service covers: %s" % cat.NOT_COVERED[reading.topic]["name"]["en"])
    return {"text": reading.text, "words": reading.words, "services": services,
            "district": cat.DISTRICTS[reading.district]["en"] if reading.district else None,
            "district_choices": [cat.DISTRICTS[d]["en"] for d in reading.district_choices],
            "crop": cat.CROPS[reading.crop]["en"] if reading.crop else None,
            "yes_no": reading.yes_no, "flags": flags}


class Dialogue:
    def __init__(self, forecasts: Forecasts, prices: PriceBook,
                 clock: Optional[Callable[[], dt.datetime]] = None, mandi: Optional[Any] = None,
                 stall: Optional[Any] = None, advisor: Optional[Any] = None,
                 videos: Optional[Any] = None, finder: Optional[Any] = None) -> None:
        self.forecasts = forecasts
        self.prices = prices
        self.mandi = mandi          # a mandi.MandiBook: the official price reports. None: only the owner's file.
        self.stall = stall          # a nearby.Stall: sellers' listings. None: offers are not taken.
        self.advisor = advisor      # a farm.Advisor: the owner's farm model. None: no model is asked.
        self.videos = videos        # a videos.Shelf: the owner's farm videos. None or empty: none of hers shown.
        self.finder = finder        # a youtube.Finder: more videos from YouTube. None or without a key: none.
        self._clock = clock or (lambda: dt.datetime.now(IST))

    # ------------------------------------------------------------------ one turn
    def turn(self, s: Session, kind: str, text: str = "", confidence: Optional[float] = None,
             source: str = "mic", choice: Optional[str] = None, simulated: bool = False,
             forecast_down: bool = False, new_question: bool = False, alone: bool = False,
             place: Any = None) -> Dict[str, Any]:
        """kind: "start", "utterance", "silence" or "button". source: "mic" or "typed".

        place: where the phone is, {"lat", "lon", "accuracy"}, sent only with the reply to a seller's offer.

        The last four are test switches for judge mode. Each one is written into the steps of the turn:
        simulated      this turn was sent in place of the microphone; the log says so
        forecast_down  treat the forecast service as unreachable for this turn
        new_question   drop a question the app is waiting on, so the sentence is read as a new question
        alone          read this sentence on its own: the conversation record is emptied first, so nothing
                       is handed on from earlier turns. A reply to a question the app has just asked is
                       still taken as that reply.
        """
        with s.lock:
            s.turns += 1
            arrived = source if kind == "utterance" else kind
            raw = (text or "").strip()[:500] if kind == "utterance" else (choice or "") if kind == "button" else ""
            s.current = {"input": arrived + (" (simulated)" if simulated else ""), "confidence": confidence,
                         "raw": raw, "trail": [], "reading": None, "source": None, "ranking": None, "route": None,
                         "evidence": [], "alone": bool(alone), "place": place,
                         "forecast_down": bool(forecast_down), "started": time.perf_counter()}
            if simulated:
                self._note(s, "Sent from judge mode in place of the microphone.")
            if new_question and s.pending:
                s.pending = None
                self._note(s, "Sent from the judge-mode list: the question the app was waiting on is dropped, so "
                              "this sentence is read as a new question.")
            if alone and not s.pending and kind in ("utterance", "button"):
                s.district = s.crop = s.last_service = s.last_question = None
                s.origins = {}
                self._note(s, "Judge-mode switch: this sentence is read on its own. The conversation record "
                              "(district, crop, last service) was emptied first, so nothing is handed on.")
            return self._take(s, kind, text, confidence, source, choice)

    @staticmethod
    def _note(s: Session, step: str) -> None:
        """Add one plain-English step to this turn's decision trail."""
        s.current.setdefault("trail", []).append(step)

    def _read(self, s: Session, text: str) -> Reading:
        """Read a sentence and keep the reading as the one this turn is decided on."""
        reading = understand(text)
        s.current["reading"] = reading
        return reading

    # ------------------------------------------------------------------ the conversation record and the evidence
    @staticmethod
    def _remember(s: Session, what: str, key: str, how: str) -> None:
        """Put the district or the crop into the conversation record, with the turn it came from.

        A fact said in a sentence belongs to the turn that sentence was said in. That is this turn, unless
        this turn is a reply that completes an earlier sentence (see _resume).
        """
        turn = s.current.get("sentence_turn", s.turns) if how == SAID else s.turns
        if getattr(s, what) == key and s.origins.get(what, {}).get("turn") in (turn, s.turns):
            return                                 # already noted for this sentence; keep how it was given
        setattr(s, what, key)
        s.origins[what] = {"turn": turn, "how": how}

    @staticmethod
    def _fact(s: Session, fact: str, value: str, origin: str, handed_on: bool = False) -> None:
        """Note one fact the answer rests on and where it came from. handed_on: it came from an earlier turn."""
        s.current["evidence"] = [e for e in s.current.get("evidence", []) if e["fact"] != fact]
        s.current["evidence"].append({"fact": fact, "value": value, "origin": origin, "handed_on": handed_on})

    def _known(self, s: Session, what: str, key: str) -> None:
        """Note the district or the crop an answer uses: from this turn, from the sentence this turn
        completes, or handed on from the record of an earlier question."""
        table, label = (cat.DISTRICTS, "District") if what == "district" else (cat.CROPS, "Crop")
        origin = s.origins.get(what, {})
        turn, how = origin.get("turn"), origin.get("how", SAID)
        asked = s.current.get("sentence_turn")
        if turn == s.turns:
            self._fact(s, label, table[key]["en"], "this turn: %s" % how)
        elif turn == asked:
            self._fact(s, label, table[key]["en"], "the sentence of turn %s, which this turn completes" % turn)
        elif asked is not None and turn is not None and turn > asked:
            self._fact(s, label, table[key]["en"], "turn %s, part of the question of turn %s: %s" % (turn, asked, how))
        else:
            self._fact(s, label, table[key]["en"], "the conversation record: %s in turn %s" % (how, turn),
                       handed_on=True)

    @staticmethod
    def _routed(s: Session, rule: str, service: Optional[str] = None) -> None:
        """Name the routing rule this turn used (one of ROUTES)."""
        s.current["route"] = {"rule": rule, "label": ROUTES[rule], "turn": s.turns,
                              "service": _service_name(service)["en"] if service else None}

    @staticmethod
    def _wait(s: Session, kind: str, **more: Any) -> None:
        """Ask the farmer something and wait. The ranking and the route of the sentence are kept with the
        question, so the turn that completes it can show them again."""
        s.pending = dict(more, type=kind, turn=s.turns, ranking=s.current.get("ranking"),
                         route=s.current.get("route"))

    @staticmethod
    def _resume(s: Session, p: Dict[str, Any]) -> None:
        """A reply completes a question the app had asked: bring back that question's ranking and route,
        and note which turn its sentence was said in."""
        s.current["sentence_turn"] = p["turn"]
        if p.get("ranking"):
            s.current["ranking"] = p["ranking"]
        if p.get("route"):
            s.current["route"] = p["route"]

    @staticmethod
    def _spare(reading: Reading) -> List[str]:
        """The words of the sentence that say more than a follow-up does (router.spare_words), worked out once."""
        if getattr(reading, "spare", None) is None:
            reading.spare = spare_words(reading.text)
        return reading.spare

    def _leans(self, reading: Reading) -> str:
        """Why a sentence with no service word reads like a follow-up, in a few words. "" when it does not.

        A follow-up holds nothing but a place, a crop, a day, a follow-up phrase and small joining words.
        "And in Mandya?" is one. "How to cultivate ragi?" names a crop but says more, so it is a full question
        and nothing is carried over to it.
        """
        if not (reading.follow_up or reading.tomorrow or reading.district or reading.district_choices
                or reading.crop):
            return ""
        if self._spare(reading):
            return ""
        if reading.follow_up:
            return "it has a follow-up word"
        if reading.tomorrow:
            return "it says tomorrow"
        if reading.district or reading.district_choices:
            return "it names a district"
        if reading.crop:
            return "it names a crop"
        return ""

    @staticmethod
    def _misfit(reading: Reading, service: Optional[str]) -> str:
        """Why a follow-up cannot be carried over to this service, in a few words. "" when it can.

        A follow-up is carried over only to a service that can use what it adds. A forecast has a place and
        a day, and no crop. A price has a crop and a place, and no later day.
        """
        if service == "weather" and reading.crop:
            return "it names a crop, and a forecast has no crop"
        if service == "price" and reading.later:
            return "it names a later day, and the app has no price for a later day"
        return ""

    def _rank(self, s: Session, reading: Reading) -> List[Dict[str, Any]]:
        """All six services for one sentence, best first.

        Each service has two kinds of points:
          words         the weights of its words found in this sentence (catalogue.py)
          conversation  points this sentence gets from outside its own words, in three cases only:
            carried  no service word at all, the sentence is a follow-up (a district, a crop, a day,
                     "and ..." and nothing more), the last question was about weather or price, and that
                     service can use what the follow-up adds: that service gets CLEAR_SCORE points
            backed   one service leads with a single weak word, and the question before this one was about
                     the same service (or this is insurance straight after crop damage): it gets the point
                     it lacks
            safety   no service word, and the sentence asks for a chemical or a dose: the pest safety line
                     gets CLEAR_SCORE points (a rule, not the conversation, but it is counted the same way)
        Equal totals keep the catalogue order. Two services with equal words are never separated by the
        conversation: the app asks which one.
        """
        words = reading.scores
        last_turn = s.origins.get("last_service", {}).get("turn", "?")
        extra: Dict[str, Any] = {}
        if not words:
            leans = self._leans(reading)
            if reading.unsafe:
                extra["pest"] = (CLEAR_SCORE, "safety", "safety rule: the sentence asks for a chemical or a dose")
            elif leans and s.last_service in CARRY_SERVICES and not self._misfit(reading, s.last_service):
                extra[s.last_service] = (CLEAR_SCORE, "carried", "carried over from turn %s: no service word "
                                                                 "here, and %s" % (last_turn, leans))
        else:
            ranked = reading.ranked()
            service, score = ranked[0]
            leads = len(ranked) == 1 or ranked[1][1] < score
            if leads and score < CLEAR_SCORE:
                if s.last_service == service:
                    extra[service] = (CLEAR_SCORE - score, "backed", "backed by turn %s, which was about the "
                                                                      "same service" % last_turn)
                elif service == "insurance" and s.last_service == "pest":
                    extra[service] = (CLEAR_SCORE - score, "backed", "backed by turn %s, which was about crop "
                                                                      "damage" % last_turn)
        rows = []
        for key, service in cat.SERVICES.items():
            weights = dict(service["keywords"])
            points, rule, why = extra.get(key, (0, "", ""))
            rows.append({"id": key, "name": service["name"]["en"], "words": words.get(key, 0),
                         "matched": [{"word": w, "weight": weights.get(w, cat.HOW_MUCH_WEIGHT)}
                                     for w in reading.matched.get(key, [])],
                         "conversation": points, "rule": rule, "why": why, "total": words.get(key, 0) + points})
        rows.sort(key=lambda row: -row["total"])           # a stable sort: equal totals keep the catalogue order
        return rows

    def _take(self, s: Session, kind: str, text: str, confidence: Optional[float], source: str,
              choice: Optional[str]) -> Dict[str, Any]:
        if kind == "start":
            s.forget()
            self._note(s, "Start: the app greets, and forgets the district, the crop and the last question.")
            return self._out(s, "GREET", [phrase("greeting"), phrase("ask_problem")], outcome="start")
        if kind == "silence":
            self._note(s, "The microphone heard nothing.")
            return self._miss(s, phrase("not_heard"), heard="", outcome="nothing heard")
        more, s.more_asked = s.more_asked, False
        if kind == "after_video":
            return self._after_video(s)
        s.after_video = None                    # anything the farmer says or taps next takes its place
        if kind == "button":
            if self.stall is not None and (choice or "").startswith("ask:"):
                return self._ask_button(s, choice or "")
            if self.stall is not None and (choice == "stall:stop" or (choice in ("yes", "no") and s.offer)):
                return self._stall_button(s, choice or "")
            s.offer = None                      # a tap on anything else leaves an offer that was waiting
            return self._button(s, choice or "")
        text = (text or "").strip()[:500]
        if not text:
            self._note(s, "The sentence was empty.")
            return self._miss(s, phrase("not_heard"), heard="", outcome="nothing heard")
        reading = self._read(s, text)
        if reading.other_script:
            self._note(s, "Most letters are in %s script. The app serves Kannada, Hindi, Tamil, Telugu, Malayalam, "
                          "Marathi and English for now, so it says so and gives the helpline." % reading.other_script)
            return self._out(s, "LISTEN", [phrase("other_language", number=cat.HELPLINE_NUMBER)], heard=text,
                             helpline=True, outcome="other language (%s script)" % reading.other_script)
        if self.stall is not None:
            sold = self._selling(s, text, reading)
            if sold is not None:
                return sold
            kept = self._keeping(s, text, reading)
            if kept is not None:
                return kept
        if more and not s.pending:
            replied = self._more_reply(s, text, reading)
            if replied is not None:
                return replied
        if (self.videos or self.finder) and not self._price_first(s, text, reading) and (
                asks_for_videos(text) or (asks_how_to_grow(text) and self._has_videos(text))
                or self._other_plant(s, text, reading)):
            shown = self._videos(s, text, reading)
            if shown is not None:
                return shown
        if s.pending:
            self._note(s, "The app had asked a question and was waiting for %s." % WAITING[s.pending["type"]])
            return self._waiting(s, text, reading)
        return self._question(s, text, reading, confidence, source)

    # ------------------------------------------------------------------ "Do you have another question?"
    def _more_reply(self, s: Session, text: str, reading: Reading) -> Optional[Dict[str, Any]]:
        """The reply to "Do you have another question?" at the end of an answer. A bare yes: the app asks for the
        question and listens again. A bare no: it thanks the farmer and stops. None: the sentence is the next
        question itself ("yes, and the weather in Kolar"), and is read as any other."""
        bare = (reading.yes_no and reading.words <= 4 and not reading.scores and not reading.crop
                and not reading.district and not find_plants(_sentence(text)))
        if not bare:
            return None
        self._routed(s, "more")
        if reading.yes_no == "yes":
            self._note(s, "The answer had ended with \"Do you have another question?\" and the farmer said yes. The "
                          "app asks for the question and listens again.")
            reply = self._out(s, "LISTEN", [phrase("more_yes")], heard=text, outcome="another question: yes")
            reply["waits"] = reply["more"] = True
            return reply
        self._note(s, "The answer had ended with \"Do you have another question?\" and the farmer said no. The app "
                      "thanks the farmer and stops listening.")
        return self._out(s, "LISTEN", [phrase("more_no")], heard=text, outcome="another question: no")

    # ------------------------------------------------------------------ farm videos (krishi_voice/videos.py)
    def _other_plant(self, s: Session, text: str, reading: Reading) -> bool:
        """The sentence names a crop, fruit, vegetable or flower outside the 55 of the services (plants.py) and asks
        nothing a service answers: no service can, so YouTube's videos about it are the answer."""
        if not self.finder or s.pending or reading.crop or reading.scores or reading.yes_no:
            return False
        return any(p not in cat.CROPS for p in find_plants(_sentence(text)))

    def _price_first(self, s: Session, text: str, reading: Reading) -> bool:
        """The sentence asks for a mandi price that data.gov.in can answer, even if it also asks for videos ("show
        me tomato videos and the price in Kolar"): the price is answered first, from data.gov.in, and YouTube's
        videos are shown only when data.gov.in has no price for it (the owner's choice, 11 Dec)."""
        asked = [(service, score) for service, score in reading.ranked() if service in self.AFTER_VIDEO]
        if not asked or asked[0][0] != "price" or asked[0][1] < 2:
            return False
        named = find_plants(_sentence(text))
        crop = reading.crop or (None if named else s.crop)
        if named and crop not in cat.CROPS:                 # the mandi prices cover the 55 crops only
            return False
        self._note(s, "The sentence asks for %s price (%s). data.gov.in can answer that, so the price is answered "
                      "first, and videos are shown only if data.gov.in has no price."
                   % ("the %s" % cat.CROPS[crop]["en"] if crop else "a", ", ".join(reading.matched.get("price", []))))
        return True

    def _has_videos(self, text: str) -> bool:
        """A question about how to grow a crop shows videos when the owner has one for it, or YouTube can be asked."""
        if self.videos and self.videos.covers(text):
            return True
        return bool(self.finder) and bool(find_plants(_sentence(text)))

    def _videos(self, s: Session, text: str, reading: Reading) -> Optional[Dict[str, Any]]:
        """The sentence asks to see a video: show the owner's videos that fit it, then any found on YouTube.
        None: it asked how to grow a crop and no video was found, so it is answered as a question instead and the
        farmer still hears an answer."""
        self._routed(s, "videos")
        if s.pending:
            s.pending = None
            self._note(s, "The app was waiting on an earlier question. A request for videos is a new matter, so "
                          "that question is dropped.")
        self._note(s, ("The sentence asks to see a video. " if asks_for_videos(text) else
                       "The sentence asks how to grow a crop, so videos about it are shown. ") +
                   "The app shows videos its owner chose (data/videos.json), in YouTube's or Instagram's own player, "
                   "then videos found on YouTube in the farmer's language when there are too few. "
                   "It states no fact of its own, so the request is not said back first.")
        found, crop = self._video_list(s, text, s.crop)
        s.misses, s.noes, s.slow_asked = 0, 0, False
        if crop and crop == reading.crop:
            self._remember(s, "crop", crop, SAID)
        if reading.district:
            self._remember(s, "district", reading.district, SAID)
        then = self._then(s, text, reading, crop) if found else None
        if not found:
            if not crop:
                return self._out(s, "LISTEN", [phrase("videos_which")], heard=text, outcome="videos: which crop")
            if not asks_for_videos(text):
                self._note(s, "No video was found for %s, so the sentence is answered as a question instead: the "
                              "farmer still hears an answer." % PLANTS[crop]["en"])
                return None
            return self._out(s, "LISTEN", [phrase("videos_none", topic=_name(PLANTS, crop))], heard=text,
                             helpline=True, outcome="videos: none for %s" % PLANTS[crop]["en"])
        line = phrase("videos_found", topic=_name(PLANTS, crop)) if crop else phrase("videos_found_any")
        top = found[0]
        if top.language and top.summary:
            # The first video is in another language than some farmers': in those languages the app also says
            # what it is about, in the owner's words. Where the owner wrote no summary, nothing is added.
            spoken = phrase("videos_spoken", language=phrase("lang_" + top.language))
            line = {lang: line[lang] + " " + spoken[lang] + " " + top.summary[lang]
                    if lang in top.summary else line[lang] for lang in line}
            self._note(s, "The first video is in %s; the owner's summary of it is read out in %s."
                       % (top.language, ", ".join(sorted(top.summary))))
        if then:
            line = {lang: line[lang] + " " + then[lang] for lang in line}
        reply = self._out(s, "LISTEN", [line], heard=text, outcome="videos: %d shown" % len(found))
        reply["videos"] = [v.view(text) for v in found]
        if then:
            reply["after_video"] = s.after_video["service"]
        return reply

    def _video_list(self, s: Session, text: str, crop_hint: Optional[str]) -> Tuple[List[Any], Optional[str]]:
        """The owner's videos that fit the sentence, then videos found on YouTube when there are too few."""
        found, crop, how = self.videos.find(text, crop_hint) if self.videos else ([], None, "")
        if not self.videos:
            named = find_plants(_sentence(text))
            crop = named[0] if named else crop_hint
        self._note(s, "Videos picked by %s: %d of the owner's." % (how or "nothing (the owner has none)", len(found)))
        if self.finder and crop and len(found) < MAX_SHOWN:
            found = list(found) + self._found(s, text, crop, asked_in(text) or "en", found)
        self._remember_question(s, text)
        return found, crop

    def _found(self, s: Session, text: str, crop: str, lang: str, have: List[Any]) -> List[Any]:
        """Videos found on YouTube to fill the list up to MAX_SHOWN, best fit to the question first (rerank.py)."""
        topic = find_video_topic(text)
        reading = s.current.get("reading")
        ranked = reading.ranked() if reading else []
        india = topic in INDIA_ONLY_TOPICS or bool(ranked and ranked[0][1] >= 2 and ranked[0][0] in INDIA_ONLY)
        more = self.finder.find(crop, lang, skip=[v.link for v in have], want=CANDIDATES, topic=topic,
                                india_only=india)
        if india:
            self._note(s, "The question is about %s, which differ from country to country, so found videos that "
                          "name another country are left out." % ("costs, prices or schemes"))
        query = self.finder.query(crop, lang, topic if topic in TOPIC_SEARCH else None)
        self._note(s, "YouTube searched for %r: %d found%s." % (
            query, len(more), " (it could not be reached: %s)" % self.finder.last_error if self.finder.last_error else ""))
        if len(more) > 1:
            # The search words are added to the question, so "ಸಾಸಿವೆ ಕೃಷಿ" (mustard farming) ranks a video on growing
            # mustard above one on using mustard cake as manure.
            ranked = rerank(more, text + " " + query, topic=topic, crop=crop, earlier=s.asked)
            self._note(s, "Found videos reranked by how well each fits the question (SessionRerank+ scoring: "
                          "words, topic, crop, language%s): %s." % (
                              ", and the session's earlier questions" if s.asked else "", explain_rank(ranked, lang)))
            more = [v for v, _ in ranked]
        return more[:MAX_SHOWN - len(have)]

    @staticmethod
    def _remember_question(s: Session, text: str) -> None:
        """Keep the last few video questions of the conversation, for the reranker's session term."""
        s.asked = (s.asked + [text])[-ASKED_KEPT:]

    def _fallback_videos(self, s: Session, text: str, crop: Optional[str]) -> Tuple[List[Any], Optional[Line]]:
        """No checked answer for a question about a crop: show farm videos about that crop instead, if there are
        any, with one line that says so. The helpline line stays. ([], None): no videos to show."""
        if not crop and self.finder:
            named = find_plants(_sentence(text))
            crop = named[0] if named else None
        if not crop or not (self.videos or self.finder):
            return [], None
        self._note(s, "There is no checked answer, so farm videos about %s are looked for instead."
                   % PLANTS[crop]["en"])
        lang = asked_in(text) or "en"
        owned = [v for v in (self.videos.videos if self.videos else []) if crop in v.crops]
        found = sorted(owned, key=lambda v: 0 if v.language == lang else 1)[:MAX_SHOWN]
        self._note(s, "%d of the owner's videos are about %s." % (len(found), PLANTS[crop]["en"]))
        if self.finder and len(found) < MAX_SHOWN:
            found = list(found) + self._found(s, text, crop, lang, found)
        self._remember_question(s, text)
        if not found:
            return [], None
        return found, phrase("videos_fallback", topic=_name(PLANTS, crop))

    @staticmethod
    def _show(reply: Dict[str, Any], found: List[Any], question: str = "") -> Dict[str, Any]:
        if found:
            reply["videos"] = [v.view(question) for v in found]
        return reply

    # Questions that the app answers from a public source and that can wait until a video has played.
    AFTER_VIDEO = ("price", "weather")

    def _then(self, s: Session, text: str, reading: Reading, crop: Optional[str]) -> Optional[Line]:
        """The sentence that asked for videos may also ask for a price or the weather ("show me red banana
        videos, and what is its price in Kolar?"). That question is kept, and answered once a video has played,
        so the farmer does not have to ask again. None: the sentence asks for nothing more."""
        asked = [(service, score) for service, score in reading.ranked() if service in self.AFTER_VIDEO]
        if not asked or asked[0][1] < 2:
            return None
        service = asked[0][0]
        if service == "price" and (not crop or crop not in cat.CROPS):    # the mandi prices cover the 55 crops only
            return None
        s.after_video = {"service": service, "text": text, "turn": s.turns,
                         "spoken": s.current.get("input", "").startswith("mic")}
        self._note(s, "The sentence also asks for %s (%s). That is answered after the video, from %s, without "
                      "the farmer asking again." % (_service_name(service)["en"].lower(),
                                                    ", ".join(reading.matched.get(service, [])),
                                                    "the mandi price reports of data.gov.in" if service == "price"
                                                    else "the Open-Meteo forecast"))
        if service == "price":
            return phrase("videos_then_price", crop=_name(cat.CROPS, crop))
        return phrase("videos_then_weather")

    def _after_video(self, s: Session) -> Dict[str, Any]:
        """A video has played. Answer the price or weather question asked with the videos, if there was one."""
        kept, s.after_video = s.after_video, None
        if not kept:
            self._note(s, "A video has played. Nothing else was asked with it, so the app says nothing.")
            return self._out(s, "LISTEN", [], outcome="after video: nothing asked")
        text, service = kept["text"], kept["service"]
        s.current["raw"] = text
        s.current["sentence_turn"] = kept["turn"]
        reading = self._read(s, text)
        self._routed(s, "after_video", service)
        self._note(s, "A video has played. The sentence of turn %s also asked for %s, so it is answered now. When "
                      "the videos were shown, the app said what it would answer after them, so it does not say the "
                      "question back again." % (kept["turn"], _service_name(service)["en"].lower()))
        s.spoken, s.checked = kept["spoken"], True
        s.before = {"district": s.district, "crop": s.crop,
                    "origins": {k: dict(v) for k, v in s.origins.items() if k in ("district", "crop")}}
        return self._answer(s, service, text, reading)

    # ------------------------------------------------------------------ sellers nearby (krishi_voice/nearby.py)
    def _selling(self, s: Session, text: str, reading: Reading) -> Optional[Dict[str, Any]]:
        """A seller's offer, or the reply to one. None: this sentence is neither, and is read as any other."""
        waiting = s.offer
        if waiting and s.pending:               # another question has taken over since: the offer is dropped
            s.offer = waiting = None
        if waiting:
            yes_no = reading.yes_no if reading.words <= 8 else None
            if yes_no:
                self._note(s, "The app had asked whether to show the offer to buyers nearby. The reply is a %s."
                           % yes_no)
                return self._offer_reply(s, text, yes_no)
        offer = nearby.read_offer(text)
        if offer is None:
            if not waiting:
                return None
            if waiting["asked_again"]:
                s.offer = None
                self._note(s, "The app had asked twice whether to show the offer and heard neither a yes nor a "
                              "no. The offer is dropped, nothing was shown to anyone, and this sentence is read "
                              "as a new one.")
                return None
            self._note(s, "The app had asked whether to show the offer to buyers nearby. This reply is neither a "
                          "yes nor a no, so it asks once more.")
            return self._offer_check(s, text, waiting["offer"], waiting["text"], again=True)
        if s.pending:
            s.pending = None
            self._note(s, "The app was waiting on an earlier question. A seller's offer is a new matter, so that "
                          "question is dropped.")
        s.offer = None
        self._routed(s, "offer")
        self._note(s, "The sentence says, in the first person, that the speaker is selling something, and it is "
                      "not a question. It is read as a seller's offer (krishi_voice/nearby.py), not as a question "
                      "for one of the six services.")
        if len(offer.items) != 1:
            self._note(s, "%s. Nothing is listed; the app asks for one item in one sentence."
                       % ("No item it knows is named" if not offer.items else "More than one item is named: "
                          + ", ".join(nearby.ITEMS[key]["en"] for key in offer.items)))
            return self._out(s, "LISTEN", [phrase("sell_what" if not offer.items else "sell_one_item")], heard=text,
                             outcome="offer without one known item: nothing shown")
        return self._offer_check(s, text, offer, text)

    def _offer_facts(self, s: Session, offer: Any, origin: str) -> Tuple[Line, Line]:
        name = nearby.item_name(offer.item)
        price = nearby.offer_words(offer.price, offer.unit, offer.stock, offer.stock_unit)
        self._fact(s, "Item for sale", name["en"], origin)
        self._fact(s, "Price", nearby.price_words(offer.price, offer.unit)["en"], origin if offer.price is not None
                   else origin + "; no single number in it could be read as a price")
        if offer.stock:
            self._fact(s, "How much there is", nearby.amount_words(offer.stock, offer.stock_unit)["en"],
                       origin + "; shown to buyers as said, and not counted down by the app")
        return name, price

    # ---- a buyer has asked: the seller's yes or no
    def _keeping(self, s: Session, text: str, reading: Reading) -> Optional[Dict[str, Any]]:
        """A yes or a no to a buyer who has asked this seller to keep an item. None: no buyer is waiting, the
        app is waiting on a question of its own, or the sentence is neither a yes nor a no."""
        if s.pending or not self.stall.waiting_of(s.id, self._clock()):
            return None
        yes_no = reading.yes_no if reading.words <= 8 else None
        if not yes_no:
            return None
        self._note(s, "A buyer had asked this seller to keep an item, and the page had read the request out. "
                      "The reply is a %s." % yes_no)
        return self._ask_reply(s, text, yes_no)

    def _ask_button(self, s: Session, choice: str) -> Dict[str, Any]:
        parts = choice.split(":")
        yes_no = parts[1] if len(parts) > 1 and parts[1] in ("yes", "no") else "no"
        code = parts[2] if len(parts) > 2 and parts[2].isdigit() else None
        label = s.current["raw"] = phrase(yes_no)["en"]
        self._note(s, "Tapped: %s, beside a buyer's request on the seller's own page." % label)
        return self._ask_reply(s, label, yes_no, code)

    def _ask_reply(self, s: Session, heard: str, yes_no: str, code: Optional[str] = None) -> Dict[str, Any]:
        """The seller's answer goes to the buyer. A yes gives the code to both; a no gives it to nobody."""
        stop = [{"id": "stall:stop", "label": phrase("sell_stop")}]
        answered = self.stall.answer(s.id, yes_no == "yes", self._clock(), code)
        if answered is None:
            self._note(s, "No request of a buyer is waiting for this seller's answer.")
            return self._out(s, "LISTEN", [phrase("sell_ask_none")], heard=heard, outcome="no buyer is waiting",
                             options=stop if self.stall.listings_of(s.id, self._clock()) else None)
        ask, listing = answered
        self._routed(s, "ask")
        name = nearby.item_name(listing.item)
        wants = nearby.amount_words(ask.amount, ask.unit) if ask.amount else None
        self._fact(s, "Buyer's request", name["en"] + (", " + wants["en"] if wants else ""),
                   "sent by the buyer's page. The app holds no name, no number and no place of the buyer")
        spoken = nearby.spoken_code(ask.code)
        if yes_no == "yes":
            line = phrase("sell_keep_yes", item=name, amount=wants, code=spoken) if wants \
                else phrase("sell_keep_yes_plain", item=name, code=spoken)
            self._note(s, "The seller said yes. Only now is the four-digit code given to the buyer's page, and "
                          "the same code is read to the seller. Whoever says it is handed the item.")
        else:
            line = phrase("sell_keep_no", item=name)
            self._note(s, "The seller said no. The buyer's page is told, and no code is given to anyone.")
        s.misses, s.noes = 0, 0
        reply = self._out(s, "LISTEN", [line], heard=heard, options=stop,
                          outcome="buyer's request agreed: code given" if yes_no == "yes"
                          else "buyer's request declined: no code given")
        reply["ask_answered"] = {"code": ask.code, "state": ask.state}
        return reply

    def _offer_check(self, s: Session, heard: str, offer: Any, text: str, again: bool = False) -> Dict[str, Any]:
        """Say the offer back, with what will be shown and until when, and wait for a yes or a no."""
        asked = s.offer["turn"] if again and s.offer else s.turns
        s.offer = {"offer": offer, "text": text, "turn": asked, "asked_again": again}
        name, price = self._offer_facts(s, offer, "this turn: said in the sentence" if not again
                                        else "turn %d: said in the sentence" % asked)
        until = self._clock() + dt.timedelta(hours=nearby.LISTING_HOURS)
        self._note(s, "Nothing is shown to buyers yet. A listing shows where the seller is, so the offer is said "
                      "back, with what will be shown and until when, and the app waits for a yes. This is done "
                      "for typed words too.")
        lines = ([phrase("sell_yes_or_no")] if again else []) + \
                [phrase("sell_check", item=name, price=price, time=nearby.clock_words(until))]
        reply = self._out(s, "CONFIRM", lines, heard=heard, options=YES_NO, outcome="offer said back")
        reply["wants_place"] = True             # the page asks the phone where it is, for the turn that says yes
        return reply

    def _offer_reply(self, s: Session, text: str, yes_no: str) -> Dict[str, Any]:
        waiting = s.offer
        offer = waiting["offer"]
        s.current["sentence_turn"] = waiting["turn"]
        self._routed(s, "offer")
        if yes_no == "no":
            s.offer = None
            self._note(s, "The seller said no: the offer is dropped and nothing was shown to anyone.")
            return self._out(s, "LISTEN", [phrase("sell_dropped")], heard=text, outcome="offer dropped: nothing shown")
        place = nearby.read_place(s.current.get("place"))
        if place is None:
            self._note(s, "The seller said yes, but the phone sent no place with it. Without a place nothing is "
                          "listed. The app asks for location to be allowed and keeps the offer.")
            reply = self._out(s, "CONFIRM", [phrase("sell_no_place")], heard=text, options=YES_NO,
                              outcome="yes, but no place: nothing shown")
            reply["wants_place"] = True
            return reply
        now = self._clock()
        listing = self.stall.add(s.id, offer, place, now)
        s.offer = None
        name, price = self._offer_facts(s, offer, "turn %d: said in the sentence, and confirmed by the yes of "
                                                  "this turn" % waiting["turn"])
        self._fact(s, "Place", "the phone's location at the yes%s" % (
            ", good to about %d m" % round(place.accuracy) if place.accuracy is not None else ""),
            "this turn: sent by the phone with the yes")
        until = nearby.clock_words(listing.until)
        answer = phrase("sell_listed", km="%g" % nearby.NEAR_KM, item=name, price=price, time=until)
        source = phrase("sell_source")
        card = {"service": phrase("sell_name"), "answer": answer,
                "source": phrase("source_line", source=source, time=time_words(now)),
                "share": phrase("sell_share", item=name, price=price, time=until, link=nearby.map_link(place))}
        s.current["source"] = {"kind": "seller", "how": SOURCE_KINDS["seller"], "name": "The seller's own words",
                               "time": time_words(now)["en"]}
        self._note(s, "The seller said yes and the phone sent its place: the offer is listed until %s. It is "
                      "shown to buyers as the seller's own words. The app has not checked the produce or the "
                      "price." % until["en"])
        s.misses, s.noes, s.slow_asked, s.buttons = 0, 0, False, False
        return self._out(s, "ANSWER", [answer, phrase("sell_after")], heard=waiting["text"], card=card,
                         message=phrase("sell_after"),
                         options=[{"id": "stall:stop", "label": phrase("sell_stop")}],
                         outcome="listed for buyers nearby")

    def _stall_button(self, s: Session, choice: str) -> Dict[str, Any]:
        if choice == "stall:stop":
            s.current["raw"] = phrase("sell_stop")["en"]
            ended = self.stall.stop(s.id)
            s.offer = None
            self._note(s, "Tapped: Stop showing me. %d listing(s) of this seller ended; buyers no longer see them."
                       % ended)
            return self._out(s, "LISTEN", [phrase("sell_stopped" if ended else "sell_nothing_to_stop")],
                             outcome="listing ended by the seller" if ended else "nothing to end")
        label = s.current["raw"] = phrase(choice)["en"]
        self._note(s, "Tapped: %s. The app had asked whether to show the offer to buyers nearby." % label)
        return self._offer_reply(s, label, choice)

    # ------------------------------------------------------------------ a new question
    @staticmethod
    def _begin(s: Session, spoken: bool) -> None:
        """A new question starts. Note whether it came by voice, and keep the district and the crop as they
        are now, so that a no to "I understood this: ..." can put them back."""
        s.spoken, s.checked = spoken, False
        s.before = {"district": s.district, "crop": s.crop,
                    "origins": {k: dict(v) for k, v in s.origins.items() if k in ("district", "crop")}}

    @staticmethod
    def _put_back(s: Session) -> None:
        """Drop the district and the crop taken from a question the farmer said no to."""
        before = s.before or {"district": None, "crop": None, "origins": {}}
        s.district, s.crop = before["district"], before["crop"]
        for what in ("district", "crop"):
            if what in before["origins"]:
                s.origins[what] = dict(before["origins"][what])
            else:
                s.origins.pop(what, None)

    def _new_question(self, s: Session, text: str, reading: Reading) -> Dict[str, Any]:
        """A full question heard in place of the reply the app was waiting for."""
        self._begin(s, s.current.get("input", "").startswith("mic"))
        return self._route(s, text, reading)

    def _question(self, s: Session, text: str, reading: Reading, confidence: Optional[float], source: str
                  ) -> Dict[str, Any]:
        self._begin(s, source == "mic")
        if source == "mic":
            known = confidence is not None and confidence > 0
            if known and confidence < LOW_CONFIDENCE and not s.slow_asked:
                s.slow_asked = True
                self._note(s, "The browser's confidence is %.2f, below %.2f: ask once to say it again slowly."
                           % (confidence, LOW_CONFIDENCE))
                return self._out(s, "LISTEN", [phrase("say_again_slowly")], heard=text, outcome="low confidence")
            self._note(s, "Heard by the microphone%s. Nothing is answered from speech until the farmer has said "
                          "yes to what the app understood." % (", confidence %.2f" % confidence if known
                                                               else ", and the browser gave no confidence"))
        else:
            self._note(s, "Typed into the box, so the farmer has already seen the words: the app does "
                          "not say the question back.")
        return self._route(s, text, reading)

    def _restated(self, s: Session, service: str, reading: Reading) -> Line:
        """The question as the app understood it, in the four languages. Only what the answer will use."""
        if service == "weather":
            place = _name(cat.DISTRICTS, reading.district or s.district)
            return phrase("q_weather_tomorrow" if reading.tomorrow else "q_weather_week", district=place)
        if service == "price":
            return phrase("q_price", crop=_name(cat.CROPS, reading.crop or s.crop),
                          district=_name(cat.DISTRICTS, reading.district or s.district))
        if service == "pest" and reading.crop:
            return phrase("q_pest_crop", crop=_name(cat.CROPS, reading.crop))
        if service == "farm":
            words = " ".join((reading.text or "").split())
            return phrase("q_farm", words=words if len(words) <= 160 else words[:157] + "...")
        return phrase("q_" + service)

    def _check(self, s: Session, service: str, text: str, reading: Reading) -> Optional[Dict[str, Any]]:
        """Before a spoken question is answered: say back what the app understood and wait for a yes or a no.
        None when no check is due: the question was typed or tapped, or the farmer has already said yes."""
        if not s.spoken or s.checked:
            return None
        question = self._restated(s, service, reading)
        self._wait(s, "understood", service=service, text=text, question=question, asked=s.turns,
                   district=reading.district or s.district, crop=reading.crop or s.crop,
                   evidence=list(s.current.get("evidence", [])))
        s.pending["turn"] = s.current.get("sentence_turn", s.turns)      # the turn the question was said in
        self._note(s, "The question came by voice, so before answering the app says back what it understood (%s) "
                      "and waits for a yes or a no." % question["en"])
        return self._out(s, "CONFIRM", [phrase("check", question=question)], heard=text, options=YES_NO,
                         service=service, outcome="said back what it understood")

    def _route(self, s: Session, text: str, reading: Reading) -> Dict[str, Any]:
        """Pick the service for a sentence, or ask when it is not clear.

        The decision is read off the ranking of _rank(): the top total, and whether a second service ties it.
        """
        if reading.crop:
            self._remember(s, "crop", reading.crop, SAID)
        if reading.district:
            self._remember(s, "district", reading.district, SAID)
        rows = self._rank(s, reading)
        s.current["ranking"] = {"turn": s.current.get("sentence_turn", s.turns), "sentence": text,
                                "needs": CLEAR_SCORE, "rows": rows}
        top, second = rows[0], rows[1]
        service, name = top["id"], top["name"]
        last_turn = s.origins.get("last_service", {}).get("turn", "?")
        for key, words in reading.set_aside.items():
            self._note(s, "The %s words (%s) are set aside: the sentence asks how much of it a crop needs, which "
                          "is a question about the crop, not a forecast." % (_service_name(key)["en"].lower(),
                                                                              ", ".join(words)))
        for key, words in reading.held.items():
            self._note(s, "%s matched only weak words (%s). Without a strong word such as insurance, it scores 1 "
                          "at most, so the app asks before answering." % (_service_name(key)["en"],
                                                                           ", ".join(words)))

        topic = reading.topic
        if topic and (top["words"] < CLEAR_SCORE or top["id"] in cat.TOPIC_BEATS.get(topic, ())):
            about = cat.NOT_COVERED[topic]["name"]
            if top["words"] >= CLEAR_SCORE:
                self._note(s, "%s fits by its words, but the sentence is about %s. That is not what the %s line "
                              "is for, so it is not used." % (name, about["en"], name.lower()))
            if self.advisor:
                self._note(s, "The sentence is about %s. None of the six services covers it, so the farm model "
                              "answers." % about["en"])
                self._routed(s, "farm")
                return self._answer(s, "farm", text, reading)
            self._note(s, "The sentence is about %s. None of the six services covers it and the app has no "
                          "checked source for it: it says so and gives the helpline. It does not guess."
                       % about["en"])
            self._routed(s, "not_covered")
            found, also = self._fallback_videos(s, text, reading.crop or s.crop)
            lines = [phrase("cannot_answer_topic", topic=about, number=cat.HELPLINE_NUMBER)] + ([also] if also else [])
            return self._show(self._out(s, "LISTEN", lines, heard=text, helpline=True,
                                        outcome="no checked source for %s%s" % (about["en"], _with(found))), found, text)

        if top["total"] == 0:                      # nothing points to a service
            if self._leans(reading):
                if self.advisor and s.last_service in FARM_SERVICES and s.last_question:
                    self._note(s, "No service word matched. It reads like a follow-up to the question answered in "
                                  "turn %s, so the farm model answers it with that question in mind." % last_turn)
                    self._routed(s, "farm")
                    return self._answer(s, "farm", text, reading)
                misfit = self._misfit(reading, s.last_service) if s.last_service in CARRY_SERVICES else ""
                if misfit:
                    self._note(s, "No service word matched. It reads like a follow-up, but the last question was "
                                  "about %s: %s. Nothing is carried over: ask for the full question."
                               % (_service_name(s.last_service)["en"], misfit))
                else:
                    self._note(s, "No service word matched. It reads like a follow-up, and there is no earlier "
                                  "weather or price question to reuse: ask for the full question.")
                self._routed(s, "no_topic")
                return self._miss(s, phrase("need_full_question"), heard=text, outcome="follow-up with no topic")
            spare = self._spare(reading)
            if spare and (reading.crop or reading.district or reading.tomorrow or reading.follow_up):
                self._note(s, "No service word matched. The sentence says more than a follow-up does (%s), so it "
                              "is a full question and nothing is carried over from the last one."
                           % ", ".join(spare[:6]))
            if reading.crop and self.advisor:
                self._note(s, "It asks something about %s that none of the six services covers, so the farm model "
                              "answers." % cat.CROPS[reading.crop]["en"])
                self._routed(s, "farm")
                return self._answer(s, "farm", text, reading)
            if reading.crop:
                self._note(s, "It asks something about %s that none of the six services covers. The app has no "
                              "checked source for it: it says so and gives the helpline. It does not guess."
                           % cat.CROPS[reading.crop]["en"])
                self._routed(s, "no_source")
                found, also = self._fallback_videos(s, text, reading.crop)
                lines = [phrase("cannot_answer_crop", crop=_name(cat.CROPS, reading.crop),
                                number=cat.HELPLINE_NUMBER)] + ([also] if also else [])
                return self._show(self._out(s, "LISTEN", lines, heard=text, helpline=True,
                                            outcome="no checked source for this crop question" + _with(found)), found, text)
            if reading.words < 3 and not s.slow_asked:
                s.slow_asked = True
                self._note(s, "No service word matched and the sentence has fewer than three words: ask once to "
                              "say it again.")
                self._routed(s, "short")
                return self._out(s, "LISTEN", [phrase("say_again_slowly")], heard=text, outcome="too short")
            if self.advisor and reading.words >= 2:
                self._note(s, "No word in the lists points to a service, so the farm model answers. It says so when "
                              "the question is not about farming.")
                self._routed(s, "farm")
                return self._answer(s, "farm", text, reading)
            self._note(s, "No word in the lists points to a service. The app does not guess: it says so and gives "
                          "the helpline.")
            self._routed(s, "none")
            return self._miss(s, phrase("not_sure", number=cat.HELPLINE_NUMBER), heard=text, helpline=True,
                              outcome="no service fits")

        both_clear = top["words"] >= CLEAR_SCORE and second["words"] >= CLEAR_SCORE
        if second["total"] == top["total"] or both_clear:   # a tie, or two clear matches; never broken by guessing
            a, b = top["id"], second["id"]
            if second["total"] == top["total"]:
                self._note(s, "%s and %s both score %d: ask which one, do not pick."
                           % (_service_name(a)["en"], _service_name(b)["en"], top["total"]))
            else:
                self._note(s, "%s scores %d and %s scores %d. Each is a clear match on its own (%d or more), so "
                              "the sentence may be about either: ask which one, do not pick."
                           % (_service_name(a)["en"], top["words"], _service_name(b)["en"], second["words"],
                              CLEAR_SCORE))
            self._routed(s, "tie")
            self._wait(s, "service", choices=[a, b], text=text)
            return self._out(s, "ASK", [phrase("which_service", a=_service_name(a), b=_service_name(b))], heard=text,
                             options=_service_options([a, b]), outcome="two services fit: %s, %s" % (a, b))

        if top["total"] < CLEAR_SCORE:             # one weak word, and the conversation does not back it
            self._note(s, "%s is the best match with a score of only %d (a clear match needs %d): ask before "
                          "answering." % (name, top["total"], CLEAR_SCORE))
            self._routed(s, "weak")
            self._wait(s, "service_yes_no", service=service, text=text)
            return self._out(s, "CONFIRM", [phrase("is_it_service", a=_service_name(service))], heard=text,
                             options=YES_NO, outcome="weak hint of %s" % service)

        if reading.words == 1 and top["rule"] != "carried":      # one word is never answered straight away
            self._note(s, "The sentence is one word. One word is never answered straight away: the app asks "
                          "whether it is about %s." % name)
            self._routed(s, "one_word")
            self._wait(s, "service_yes_no", service=service, text=text)
            return self._out(s, "CONFIRM", [phrase("is_it_service", a=_service_name(service))], heard=text,
                             options=YES_NO, outcome="one word: asked before answering")

        counted = ", ".join("%s (%d)" % (m["word"], m["weight"]) for m in top["matched"])
        if top["rule"] == "safety":                # "which medicine, what dose" with no other word
            self._note(s, "No service word matched, but the sentence asks for a chemical or a dose: the pest "
                          "safety line answers.")
            self._fact(s, "Service", name, "this sentence asks for a chemical or a dose (the safety rule)")
        elif top["rule"] == "carried":
            self._note(s, "No service word matched. The sentence leans on the last question, so %s answers "
                          "again." % name)
            self._fact(s, "Service", name, "the conversation record: the question answered in turn %s was about "
                                           "it" % last_turn, handed_on=True)
        else:
            if second["words"]:
                self._note(s, "%s fits with a score of %d, ahead of %s with %d."
                           % (name, top["words"], second["name"], second["words"]))
            else:
                self._note(s, "%s fits with a score of %d. No other service matched." % (name, top["words"]))
            if top["rule"] == "backed":
                self._note(s, "The score is below %d, but the question before this one was about %s, so it is "
                              "accepted without asking." % (CLEAR_SCORE, _service_name(s.last_service)["en"]))
                self._fact(s, "Service", name, "this sentence: %s; and the conversation record: the question "
                                               "answered in turn %s" % (counted, last_turn), handed_on=True)
            else:
                self._fact(s, "Service", name, "this sentence: %s" % counted)
        self._routed(s, top["rule"] or "clear", service)
        return self._answer(s, service, text, reading)

    # ------------------------------------------------------------------ the app is waiting on a question it asked
    def _waiting(self, s: Session, text: str, reading: Reading) -> Dict[str, Any]:
        p = s.pending
        kind = p["type"]
        yes_no = reading.yes_no if reading.words <= 3 else None

        if kind == "understood":
            said = p["question"]["en"]
            # A yes counts only when nothing in the reply disagrees with what the app said back. "Yes, tell me
            # about the rain" is a yes. "Yes, Mandya", after the app said Kolar, is not: the app asks again.
            differs = (not set(reading.scores) <= {p["service"]} or bool(reading.topic)
                       or reading.district not in (None, p["district"]) or bool(reading.district_choices)
                       or reading.crop not in (None, p["crop"]))
            if reading.yes_no == "yes" and reading.words <= 8 and not differs:
                s.pending, s.noes, s.checked = None, 0, True
                self._note(s, "The farmer said yes to what the app understood (%s), so it answers now." % said)
                self._resume(s, p)
                again = self._read(s, p["text"])
                again.district_choices = []             # if two were possible, the farmer has picked one since
                for e in p["evidence"]:                 # what the question rested on when it was said back
                    origin = e["origin"]
                    if origin.startswith("this turn:"):
                        origin = "turn %d:%s" % (p["asked"], origin[len("this turn:"):])
                    elif origin.startswith("this sentence"):
                        origin = "the sentence of turn %d%s" % (p["turn"], origin[len("this sentence"):])
                    self._fact(s, e["fact"], e["value"], origin, handed_on=e["handed_on"])
                self._fact(s, "The farmer's yes", said, "this turn: the reply to the app's check in turn %d"
                           % p["asked"])
                return self._answer(s, p["service"], p["text"], again)
            if yes_no == "no":
                s.pending, s.noes = None, s.noes + 1
                self._put_back(s)
                if s.noes >= MISSES_BEFORE_BUTTONS:
                    self._note(s, "The farmer said no for the second time in a row: show the four buttons and the "
                                  "helpline.")
                    return self._show_buttons(s, heard=text, outcome="two no's")
                self._note(s, "The farmer said no. What the app took from that question (the district, the crop) "
                              "is dropped. It apologises and listens again.")
                return self._out(s, "LISTEN", [phrase("check_no")], heard=text, outcome="said no")
            if reading.scores or reading.topic:    # the farmer asked again instead of saying yes or no
                s.pending = None
                self._put_back(s)
                self._note(s, "Instead of yes or no, a question was heard. What the app took from the earlier one "
                              "is dropped, and this one is read as a new question.")
                return self._new_question(s, text, reading)
            self._note(s, "Neither yes nor no was heard: ask again.")
            return self._miss(s, phrase("check", question=p["question"]), heard=text, options=YES_NO,
                              state="CONFIRM", outcome="yes or no not heard")

        if kind == "service_yes_no":
            if yes_no == "yes":
                s.pending = None
                self._note(s, "The farmer said yes: %s answers." % _service_name(p["service"])["en"])
                self._resume(s, p)
                self._routed(s, "yes", p["service"])
                self._fact(s, "Service", _service_name(p["service"])["en"],
                           "this turn: the farmer's yes to the app's question about the sentence of turn %d"
                           % p["turn"])
                self._settled(s, p["service"])
                return self._answer(s, p["service"], p["text"], self._read(s, p["text"]))
            if yes_no == "no":
                s.pending = None
                self._resume(s, p)
                self._routed(s, "none")
                self._note(s, "The farmer said no. The app does not try a second guess: it gives the helpline.")
                return self._miss(s, phrase("not_sure", number=cat.HELPLINE_NUMBER), heard=text, helpline=True,
                                  outcome="no service fits")
            if reading.scores or reading.topic:
                s.pending = None
                self._note(s, "Instead of yes or no, a new question was heard: it is taken as a new question.")
                return self._new_question(s, text, reading)
            self._note(s, "Neither yes nor no was heard: ask again.")
            return self._miss(s, phrase("is_it_service", a=_service_name(p["service"])), heard=text, options=YES_NO,
                              state="CONFIRM", outcome="yes or no not heard")

        if kind == "service":
            a, b = p["choices"]
            sa, sb = reading.scores.get(a, 0), reading.scores.get(b, 0)
            if sa != sb:
                s.pending = None
                picked = a if sa > sb else b
                self._note(s, "The reply points to %s, so the earlier sentence is answered there."
                           % _service_name(picked)["en"])
                self._resume(s, p)
                self._routed(s, "picked", picked)
                self._fact(s, "Service", _service_name(picked)["en"],
                           "this turn: the farmer's choice between the two services the app offered in turn %d"
                           % p["turn"])
                self._settled(s, picked)
                return self._answer(s, picked, p["text"], self._read(s, p["text"]))
            self._note(s, "The reply did not pick one of the two: ask again.")
            return self._miss(s, phrase("which_service", a=_service_name(a), b=_service_name(b)), heard=text,
                              options=_service_options([a, b]), state="ASK", outcome="choice not heard")

        if kind in ("district", "crop"):
            found = reading.district if kind == "district" else reading.crop
            guessed = False
            if (kind == "district" and not found and not reading.district_choices and not reading.scores
                    and s.spoken and not s.checked and s.current["input"].startswith("mic")):
                # A spoken name that is not in the list as written: take the nearest name, if one is clearly
                # nearest. This is safe only because the app says the district back before it answers.
                found, close = guess_district(text)
                if found:
                    guessed = True
                    self._note(s, "No district name was found as written. The nearest name is %s. The app takes "
                                  "it, because it says the district back and waits for a yes before answering."
                               % cat.DISTRICTS[found]["en"])
                elif close:
                    reading.district_choices = close
            elif kind == "district" and found and s.spoken and not s.checked and s.current["input"].startswith("mic"):
                # "Bengaluru" was found, but more was said: ಬೆಂಗಳೂರು ದಕ್ಷೆ for ಬೆಂಗಳೂರು ದಕ್ಷಿಣ (Bengaluru South).
                # If the whole reply is nearest to a longer name that holds the name found, take the longer one.
                nearest, _ = guess_district(text)
                if nearest and nearest != found and cat.DISTRICTS[found]["kn_stem"] in cat.DISTRICTS[nearest]["kn"]:
                    self._note(s, "%s is in the reply, but the whole reply is nearest to %s. The app takes that, "
                                  "and says it back before answering."
                               % (cat.DISTRICTS[found]["en"], cat.DISTRICTS[nearest]["en"]))
                    found, guessed = nearest, True
            placed = False
            if (kind == "district" and not found and not reading.district_choices and not reading.scores
                    and not reading.topic and self.advisor and 0 < reading.words <= 12):
                found = self._place(s, text)
                placed = bool(found)
            if found:
                s.pending = None
                again = self._read(s, p["text"])    # the first sentence, now with the missing piece filled in
                how = PLACED if placed else TAPPED if s.current["input"].startswith("button") else REPLIED
                self._remember(s, kind, found, how)
                if kind == "district":
                    again.district = found
                    again.district_choices = []
                    s.current["district_noted"] = True
                    self._note(s, "District %s: %s. The earlier sentence is answered with it."
                               % ("worked out by the farm model" if placed else "given", cat.DISTRICTS[found]["en"]))
                else:
                    again.crop = found
                    self._note(s, "Crop given: %s. The earlier sentence is answered with it." % cat.CROPS[found]["en"])
                self._resume(s, p)                  # the ranking and the route of the sentence that was asked about
                self._fact(s, "Service", _service_name(p["service"])["en"],
                           "the question of turn %d, which this reply completes" % p["turn"])
                return self._answer(s, p["service"], p["text"], again)
            if kind == "district" and reading.district_choices:
                a, b = reading.district_choices
                self._note(s, "Two districts are possible (%s, %s): ask which."
                           % (cat.DISTRICTS[a]["en"], cat.DISTRICTS[b]["en"]))
                return self._out(s, "ASK", [phrase("which_district", a=_name(cat.DISTRICTS, a),
                                                 b=_name(cat.DISTRICTS, b))], heard=text,
                                 options=_options("district", cat.DISTRICTS, [a, b]), outcome="two districts fit")
            ranked = reading.ranked()
            if (ranked and ranked[0][1] >= 2) or reading.topic:      # a new question instead of an answer
                s.pending = None
                self._note(s, "Instead of a %s, a new question was heard: it is taken as a new question." % kind)
                return self._new_question(s, text, reading)
            if kind == "district":             # 31 names are too many to read aloud: they are offered as buttons
                self._note(s, "No district from the list was heard: the app asks again and offers the districts "
                              "as buttons.")
                return self._miss(s, phrase("district_not_known"), heard=text, options=_district_options(),
                                  state="ASK", outcome="district not heard")
            self._note(s, "No crop from the list was heard: the app asks again, names a few common crops and "
                          "offers them as buttons. Any crop of the list is understood when it is said.")
            return self._miss(s, phrase("crop_not_known", names=_names(cat.CROPS, cat.COMMON_CROPS)), heard=text,
                              options=_options("crop", cat.CROPS, cat.COMMON_CROPS), state="ASK",
                              outcome="crop not heard")

        s.pending = None
        return self._new_question(s, text, reading)

    def _settled(self, s: Session, service: str) -> None:
        """The farmer has just said or tapped which service it is. When the answer uses nothing but the
        service, that was the check of the app's understanding, and it is not asked a second time."""
        if s.spoken and not s.checked and service in FIXED_LINE_SERVICES:
            s.checked = True
            self._note(s, "The farmer has just confirmed the service, and this answer uses nothing else: the app "
                          "does not ask a second time.")

    # ------------------------------------------------------------------ a tap on a button
    def _button(self, s: Session, choice: str) -> Dict[str, Any]:
        group, _, key = choice.partition(":")
        if choice in ("yes", "no") and s.pending and s.pending["type"] in ("understood", "service_yes_no"):
            label = s.current["raw"] = phrase(choice)["en"]
            self._note(s, "Tapped: %s. The app was waiting for %s." % (label, WAITING[s.pending["type"]]))
            return self._waiting(s, label, Reading(text=label, words=1, yes_no=choice))
        if group == "district" and key in cat.DISTRICTS and s.pending and s.pending["type"] == "district":
            label = s.current["raw"] = cat.DISTRICTS[key]["en"]
            self._note(s, "Tapped: %s." % label)
            return self._waiting(s, label, Reading(text=label, words=1, district=key))
        if group == "crop" and key in cat.CROPS and s.pending and s.pending["type"] == "crop":
            label = s.current["raw"] = cat.CROPS[key]["en"]
            self._note(s, "Tapped: %s." % label)
            return self._waiting(s, label, Reading(text=label, words=1, crop=key))
        if group == "service" and key in cat.SERVICES:
            label = s.current["raw"] = cat.SERVICES[key]["name"]["en"]
            offered = s.pending if s.pending and s.pending["type"] == "service" else None
            text = offered["text"] if offered else label
            s.pending = None
            self._note(s, "Tapped: %s. A tap is a clear choice, so that service answers." % label)
            if offered:
                self._resume(s, offered)
                self._routed(s, "picked", key)
                self._fact(s, "Service", label, "this turn: a tap on one of the two services the app offered in "
                                                "turn %d" % offered["turn"])
                self._settled(s, key)
            else:
                self._begin(s, spoken=False)       # a question asked by a tap: nothing was heard, nothing to check
                self._routed(s, "tap", key)
                self._fact(s, "Service", label, "this turn: a tap on its button")
            return self._answer(s, key, text, self._read(s, text))
        self._note(s, "A button that does not fit the current question was tapped: ask for the problem again.")
        return self._out(s, "LISTEN", [phrase("ask_problem")], outcome="unknown button")

    # ------------------------------------------------------------------ answers
    def _answer(self, s: Session, service: str, text: str, reading: Reading) -> Dict[str, Any]:
        if reading.crop:
            self._remember(s, "crop", reading.crop, SAID)
        if reading.district:
            self._remember(s, "district", reading.district, SAID)
        now = self._clock()
        if service == "weather":
            return self._weather(s, text, reading)
        if service == "price":
            return self._price(s, text, reading, now)
        ask = self._check(s, service, text, reading)
        if ask:
            return ask
        if service == "farm" or (service == "pest" and self.advisor):
            return self._farm(s, service, text, reading, now)
        if service == "pest":
            return self._pest_line(s, text, reading, now)
        if service == "insurance":
            after_damage = s.last_service == "pest"
            if after_damage:
                self._note(s, "The question before this one was about crop damage, so this is taken as a claim for "
                              "that damage.")
                self._fact(s, "What the claim is for", "the crop damage just described",
                           "the conversation record: the question answered in turn %s was about a pest or a disease"
                           % s.origins.get("last_service", {}).get("turn", "?"), handed_on=True)
            self._note(s, "Crop insurance gets a fixed line: who handles it and where to go. The app cannot see a "
                          "policy.")
            parts = ([phrase("insurance_context")] if after_damage else []) + [phrase("insurance_advice")]
            return self._card(s, service, text, parts, phrase("directory_source"), now,
                              outcome="insurance" + (" (taken as a claim for the damage just described)"
                                                      if after_damage else ""))
        if service == "pmkisan":
            self._note(s, "PM-KISAN gets a fixed line: where to check. The app has no login to the portal.")
            return self._card(s, service, text, [phrase("pmkisan_advice")], phrase("directory_source"), now)
        self._note(s, "The helpline answer is a fixed line with the published toll-free number.")
        return self._card(s, "helpline", text, [phrase("helpline_advice", number=cat.HELPLINE_NUMBER)],
                          phrase("directory_source"), now, helpline=True)

    def _pest_line(self, s: Session, text: str, reading: Reading, now: dt.datetime) -> Dict[str, Any]:
        self._note(s, "Pest and disease questions get one fixed safety line. The app does not diagnose, and "
                      "never names a chemical or a dose.")
        refuse = reading.unsafe or reading.amount
        if reading.unsafe:
            self._note(s, "The sentence asks for a chemical or a dose: the refusal line is added.")
        elif reading.amount:
            self._note(s, "The sentence has a word for an amount: the refusal line is added.")
        parts = [phrase("pest_advice")] + ([phrase("pest_no_dose")] if refuse else [])
        return self._card(s, "pest", text, parts, phrase("pest_source"), now)

    def _farm(self, s: Session, service: str, text: str, reading: Reading, now: dt.datetime) -> Dict[str, Any]:
        """An answer written by the owner's farm model: for a question no checked source covers, or for a pest
        question. It is marked as AI, names the model, and comes with the helpline."""
        lang = language_of(text)
        previous = (s.last_question if s.last_service in FARM_SERVICES and s.last_question
                    and s.last_question != text else None)
        district = reading.district or s.district
        crop = reading.crop or (s.crop if previous else None)
        label = self.advisor.label
        started = time.perf_counter()
        try:
            words = self.advisor.answer(text, lang, district=cat.DISTRICTS[district]["en"] if district else None,
                                        crop=cat.CROPS[crop]["en"] if crop else None, previous=previous,
                                        pest=service == "pest")
        except AdvisorError as why:
            self._note(s, "The farm model (%s) could not answer: %s." % (label, why))
            if service == "pest":
                self._note(s, "So the fixed pest line answers instead.")
                return self._pest_line(s, text, reading, now)
            self._routed(s, "none")
            return self._miss(s, phrase("farm_down", number=cat.HELPLINE_NUMBER), heard=text, helpline=True,
                              outcome="the farm model could not answer")
        self._note(s, "The farm model (%s) wrote the answer in %s, in %.1f seconds%s. It is marked as AI and given "
                      "with the helpline. The app does not check it." % (
                          label, LANGUAGE_NAMES[lang], time.perf_counter() - started,
                          ", with the question of turn %s as context" % s.origins.get("last_service", {}).get("turn", "?")
                          if previous else ""))
        if district:
            self._fact(s, "District given to the farm model", cat.DISTRICTS[district]["en"],
                       "this sentence" if reading.district else "the conversation record", handed_on=not reading.district)
        s.current["model"] = label
        answer = {code: words for code in CODES}
        return self._card(s, service, text, [answer, phrase("farm_check", number=cat.HELPLINE_NUMBER)],
                          phrase("farm_source", model=label), now, helpline=True, kind="model",
                          outcome="answered by the farm model (%s)" % label)

    def _place(self, s: Session, text: str) -> Optional[str]:
        """The district of a place the farmer named where the app asked for a district, from the farm model."""
        try:
            key = self.advisor.district(text)
        except AdvisorError as why:
            self._note(s, "No district name was heard, and the farm model could not be asked where the place is: "
                          "%s." % why)
            return None
        if not key:
            self._note(s, "No district name was heard, and the farm model does not know the place either.")
            return None
        self._note(s, "No district name was heard. The farm model (%s) puts the place the farmer named in %s "
                      "district. %s" % (self.advisor.label, cat.DISTRICTS[key]["en"],
                                       "The app says the district back and waits for a yes before it answers."
                                       if s.spoken and not s.checked else
                                       "The answer names the district, so the farmer can correct it."))
        return key

    def _nearest(self, s: Session, crop: str, district: str, now: dt.datetime, days: Optional[int] = None
                 ) -> Optional[Tuple[str, Dict[str, Any], int]]:
        """The nearest other district with a mandi report for this crop: (district, report, km), or None. With
        days, only reports from the live service of that many days, today included, count."""
        here, today = cat.DISTRICTS[district], now.astimezone(IST).date()
        for other in sorted((d for d in cat.DISTRICTS if d != district), key=lambda d: _km(here, cat.DISTRICTS[d])):
            found = self.mandi.latest(other, crop, today, days=days)
            if found:
                km = _km(here, cat.DISTRICTS[other])
                self._note(s, "%s has no report for %s%s. The nearest district that has one is %s, about %d km away "
                              "(between district centres): its report is given, and the answer says whose it is."
                           % (cat.DISTRICTS[district]["en"], cat.CROPS[crop]["en"],
                              " in the last %d days" % days if days else "", cat.DISTRICTS[other]["en"], km))
                self._fact(s, "District of the report", cat.DISTRICTS[other]["en"],
                           "the nearest district to %s with a report for %s" % (cat.DISTRICTS[district]["en"],
                                                                                 cat.CROPS[crop]["en"]))
                return other, found, km
        return None

    def _need_district(self, s: Session, service: str, text: str, reading: Reading) -> Optional[Dict[str, Any]]:
        """Ask for the district if the sentence and the session do not give one. None when it is known."""
        if reading.district_choices:
            a, b = reading.district_choices
            self._wait(s, "district", service=service, text=text)
            self._note(s, "Two districts are possible (%s, %s): ask which."
                       % (cat.DISTRICTS[a]["en"], cat.DISTRICTS[b]["en"]))
            return self._out(s, "ASK", [phrase("which_district", a=_name(cat.DISTRICTS, a), b=_name(cat.DISTRICTS, b))],
                             heard=text, options=_options("district", cat.DISTRICTS, [a, b]), service=service,
                             outcome="two districts fit")
        if not (reading.district or s.district):
            self._wait(s, "district", service=service, text=text)
            self._note(s, "%s needs a district, and none is in the sentence or remembered: ask for it."
                       % _service_name(service)["en"])
            return self._out(s, "ASK", [phrase("ask_district")], heard=text, options=_district_options(),
                             service=service, outcome="district needed")
        district = reading.district or s.district
        self._known(s, "district", district)
        if not s.current.get("district_noted"):
            origin, asked = s.origins.get("district", {}), s.current.get("sentence_turn")
            if reading.district:
                where = "from the sentence"
            elif asked is not None and origin.get("turn", 0) > asked:
                where = "%s in turn %s" % (origin.get("how", REPLIED), origin["turn"])
            else:
                where = "remembered from earlier in this conversation"
            self._note(s, "District: %s, %s." % (cat.DISTRICTS[district]["en"], where))
        return None

    def _weather(self, s: Session, text: str, reading: Reading) -> Dict[str, Any]:
        ask = self._need_district(s, "weather", text, reading)
        if ask:
            return ask
        ask = self._check(s, "weather", text, reading)
        if ask:
            return ask
        district = reading.district or s.district
        place = _name(cat.DISTRICTS, district)
        try:
            if s.current.get("forecast_down"):
                self._note(s, "Judge mode asked to treat the forecast service as unreachable for this turn.")
                raise WeatherUnavailable("")
            w, fetched, kept = self.forecasts.traced(district)
        except WeatherUnavailable as why:
            reason = " ".join(str(why).split())[:160]      # one plain line; the full error stays in the terminal
            self._note(s, "The forecast could not be fetched or read%s, so the app says so and gives no numbers."
                       % (" (%s)" % reason if reason else ""))
            return self._card(s, "weather", text, [phrase("weather_unavailable")], phrase("no_source"), self._clock(),
                              outcome="weather service not reachable", kind="none")
        if kept:
            self._note(s, "Forecast for %s: the copy fetched from Open-Meteo at %s is used (kept for 30 minutes)."
                       % (place["en"], fetched.astimezone(IST).strftime("%H:%M")))
        else:
            self._note(s, "Forecast for %s fetched from Open-Meteo for this question. No key is sent." % place["en"])
        tomorrow = w["tomorrow"] if reading.tomorrow else None
        if reading.tomorrow:
            self._fact(s, "Day", "tomorrow", "this sentence")
        if reading.tomorrow and not tomorrow:
            self._note(s, "The forecast has no value for tomorrow, so the week is summarised instead.")
        if tomorrow:
            key = "weather_tomorrow" if tomorrow["chance"] is not None else "weather_tomorrow_no_chance"
            chance = int(round(tomorrow["chance"])) if tomorrow["chance"] is not None else ""
            line = phrase(key, district=place, date=date_words(tomorrow["date"]), mm=millimetres(tomorrow["mm"]),
                        chance=chance)
            self._note(s, "Read from the forecast for tomorrow (%s): %s mm of rain%s."
                       % (date_words(tomorrow["date"])["en"], millimetres(tomorrow["mm"]),
                          ", chance %s percent" % chance if chance != "" else ""))
        elif w["rain_days"] == 0:
            line = phrase("weather_dry", district=place, days=w["days"])
            self._note(s, "Read from the forecast: %d days, none of them with 1 mm of rain or more." % w["days"])
        else:
            line = phrase("weather_week", district=place, days=w["days"], rain_days=w["rain_days"],
                        mm=millimetres(w["total_mm"]), wet_day=date_words(w["wettest_date"]))
            self._note(s, "Read from the forecast: %d days, %d of them with 1 mm of rain or more, %s mm in total, "
                          "most on %s." % (w["days"], w["rain_days"], millimetres(w["total_mm"]),
                                           date_words(w["wettest_date"])["en"]))
        return self._card(s, "weather", text, [line], phrase("weather_source"), fetched,
                          outcome="weather for %s%s" % (district, ", tomorrow" if tomorrow else ""),
                          kind="copy" if kept else "live")

    def _price(self, s: Session, text: str, reading: Reading, now: dt.datetime) -> Dict[str, Any]:
        if not self.prices.has_rows() and not (self.mandi and self.mandi.has_rows()):
            self._note(s, "The price file (data/prices.csv) has no rows. The app has no other place to take a price "
                          "from, so it gives none.")
            found, also = self._fallback_videos(s, text, reading.crop or s.crop)
            return self._show(self._card(s, "price", text, [phrase("price_no_file", number=cat.HELPLINE_NUMBER)]
                                         + ([also] if also else []), phrase("no_source"), now, helpline=True,
                                         outcome="no price file" + _with(found), kind="none"), found, text)
        crop = reading.crop or s.crop
        if not crop:
            self._wait(s, "crop", service="price", text=text)
            self._note(s, "A price needs a crop, and none is in the sentence or remembered: ask for it.")
            return self._out(s, "ASK", [phrase("ask_crop")], heard=text,
                             options=_options("crop", cat.CROPS, cat.COMMON_CROPS), service="price",
                             outcome="crop needed")
        self._note(s, "Crop: %s, %s." % (cat.CROPS[crop]["en"], "from the sentence" if reading.crop
                                         else "remembered from earlier in this conversation"))
        self._known(s, "crop", crop)
        ask = self._need_district(s, "price", text, reading)
        if ask:
            return ask
        check = self._check(s, "price", text, reading)
        if check:
            return check
        district = reading.district or s.district
        if self.mandi and self.mandi.key:                   # with a key, data.gov.in's live service is the only source
            return self._live_price(s, text, crop, district, now)
        if self.mandi:
            found = self.mandi.latest(district, crop, now.astimezone(IST).date())
            if found:
                return self._mandi(s, text, crop, district, found, now)
            self._note(s, "The mandi price reports have nothing for %s in %s on or before today."
                       % (cat.CROPS[crop]["en"], cat.DISTRICTS[district]["en"]))
        row = self.prices.latest(district, crop)
        if not row:
            near = self._nearest(s, crop, district, now) if self.mandi else None
            if near:
                other, found, km = near
                intro = [phrase("price_none_here", crop=_name(cat.CROPS, crop), district=_name(cat.DISTRICTS, district)),
                         phrase("price_nearest", near=_name(cat.DISTRICTS, other), km=str(km))]
                return self._mandi(s, text, crop, other, found, now, intro=intro, asked=district)
            self._note(s, "The price file has no row for %s in %s%s, so no price is given."
                       % (cat.CROPS[crop]["en"], cat.DISTRICTS[district]["en"],
                          ", and no other district has a report for it" if self.mandi else ""))
            found, also = self._fallback_videos(s, text, crop)
            return self._show(self._card(s, "price", text, [phrase("price_none_named", crop=_name(cat.CROPS, crop),
                                                                   district=_name(cat.DISTRICTS, district),
                                                                   number=cat.HELPLINE_NUMBER)]
                                         + ([also] if also else []),
                                         phrase("no_source"), now, helpline=True,
                                         outcome="no price for %s in %s%s" % (crop, district, _with(found)),
                                         kind="none"), found, text)
        date, price = row
        number = float(price)
        price = str(int(number)) if number == int(number) else price
        key = "price_found" if date == now.astimezone(IST).date().isoformat() else "price_old"
        self._note(s, "Row used from the price file: %s, %s, %s, %s rupees per quintal%s."
                   % (cat.DISTRICTS[district]["en"], cat.CROPS[crop]["en"], date_words(date)["en"], price,
                      "" if key == "price_found" else " (not today's, and the answer says so)"))
        line = phrase(key, crop=_name(cat.CROPS, crop), market=_name(cat.DISTRICTS, district), price=price,
                    date=date_words(date))
        return self._card(s, "price", text, [line], phrase("price_source", date=date_words(date)), now,
                          outcome="price for %s in %s, row of %s" % (crop, district, date), kind="file")

    def _live_price(self, s: Session, text: str, crop: str, district: str, now: dt.datetime) -> Dict[str, Any]:
        """A price with a data.gov.in key: from the live service only, never from a file. Reports of the last
        FRESH_DAYS days come first, the farmer's district and then the nearest district that has one; only if no
        district has one are older reports used, back to DAYS_BACK days before today, in the same order."""
        today = now.astimezone(IST).date()
        names = dict(crop=_name(cat.CROPS, crop), district=_name(cat.DISTRICTS, district))
        for days in (FRESH_DAYS, DAYS_BACK + 1):
            found = self.mandi.latest(district, crop, today, days=days)
            if self.mandi.live_down:
                self._note(s, "The live price service could not be read (%s). With a key, prices come only from "
                              "data.gov.in, so no price is given until it answers." % self.mandi.last_error)
                found, also = self._fallback_videos(s, text, crop)
                return self._show(self._card(s, "price", text, [phrase("price_service_down",
                                                                       number=cat.HELPLINE_NUMBER)]
                                             + ([also] if also else []), phrase("no_source"), now, helpline=True,
                                             outcome="price service not answering" + _with(found), kind="none"),
                                  found, text)
            if days > FRESH_DAYS:
                self._note(s, "No district has a report for %s in the last %d days, so older reports are looked for, "
                              "back to %d days." % (cat.CROPS[crop]["en"], FRESH_DAYS, days))
            if found:
                return self._mandi(s, text, crop, district, found, now)
            near = self._nearest(s, crop, district, now, days=days)
            if near:
                other, found, km = near
                intro = [phrase("price_none_here_live", days=str(days), **names),
                         phrase("price_nearest", near=_name(cat.DISTRICTS, other), km=str(km))]
                return self._mandi(s, text, crop, other, found, now, intro=intro, asked=district)
        self._note(s, "data.gov.in has no report for %s in any district the app knows, today or in the %d days "
                      "before, so no price is given." % (cat.CROPS[crop]["en"], DAYS_BACK))
        found, also = self._fallback_videos(s, text, crop)
        return self._show(self._card(s, "price", text, [phrase("price_none_live", days=str(DAYS_BACK + 1),
                                                               number=cat.HELPLINE_NUMBER, **names)]
                                     + ([also] if also else []),
                                     phrase("no_source"), now, helpline=True,
                                     outcome="no price for %s in %s%s" % (crop, district, _with(found)),
                                     kind="none"), found, text)

    def _mandi(self, s: Session, text: str, crop: str, district: str, found: Dict[str, Any],
               now: dt.datetime, intro: Optional[List[Line]] = None, asked: Optional[str] = None) -> Dict[str, Any]:
        """An answer built only from dated mandi reports: every number in it is a number of a report."""
        reports, date = found["reports"], found["date"]
        age = (now.astimezone(IST).date() - dt.date.fromisoformat(date)).days
        amount = lambda n: str(int(n)) if n == int(n) else "%.2f" % n
        names = dict(district=_name(cat.DISTRICTS, district), date=date_words(date))
        groups: Dict[str, List[Any]] = {}                    # one line for each commodity the source lists
        for r in reports:
            groups.setdefault(r.commodity, []).append(r)
        parts = list(intro or [])
        for commodity, group in groups.items():
            crop_name = _name(cat.CROPS, crop)
            if len(groups) > 1 or commodity.lower() in NAMED_FORMS:   # dry chilli is not green chilli: name it
                crop_name = {lang: "%s (%s)" % (crop_name[lang], commodity) for lang in CODES}
            if len(group) == 1:
                r = group[0]
                parts.append(phrase("mandi_one", crop=crop_name, market=r.market, modal=amount(r.modal),
                                    low=amount(r.low), high=amount(r.high), **names))
            else:
                first, last = group[0], group[-1]            # sorted by the usual price, lowest first
                parts.append(phrase("mandi_many", crop=crop_name, count=str(len(group)),
                                    from_price=amount(first.modal), from_market=first.market,
                                    to_price=amount(last.modal), to_market=last.market, **names))
        if age == 1:
            parts.append(phrase("mandi_yesterday"))
        elif age > 1:
            parts.append(phrase("mandi_days_old", days=str(age)))
        for r in reports:
            self._note(s, "Report used: %s, %s, commodity \"%s\", variety \"%s\", grade \"%s\", %s: lowest %s, "
                          "highest %s, usual (modal) %s rupees per quintal."
                       % (cat.DISTRICTS[district]["en"], r.market, r.commodity, r.variety, r.grade,
                          date_words(date)["en"], amount(r.low), amount(r.high), amount(r.modal)))
        if age:
            self._note(s, "The newest report is %d day%s old, and the answer says so." % (age, "" if age == 1 else "s"))
        rows = [{"market": r.market, "commodity": r.commodity, "variety": r.variety, "grade": r.grade,
                 "low": amount(r.low), "high": amount(r.high), "modal": amount(r.modal)} for r in reports]
        return self._card(s, "price", text, parts, phrase("mandi_source", date=date_words(date)), now,
                          outcome="price for %s in %s, %d report%s of %s%s"
                                  % (crop, district, len(reports), "" if len(reports) == 1 else "s", date,
                                     ", the nearest district to %s with one" % asked if asked else ""),
                          kind="live" if found["live"] else "report", rows=rows)

    # ------------------------------------------------------------------ building replies
    @staticmethod
    def _trace(s: Session, service: str, source: Line) -> Dict[str, Any]:
        """The route an answer took, for the page to draw under the question: what was found in the words
        (the district, the crop, and the farmer's own words that chose the service), the service chosen, and
        the source the answer came from. A district, crop or service handed on from an earlier turn says so."""
        reading = s.current.get("reading")
        words = list(reading.matched.get(service, []))[:4] if reading is not None else []
        said = (s.current.get("sentence_turn", s.turns), s.turns)
        found = []
        for what, table in (("district", cat.DISTRICTS), ("crop", cat.CROPS)):
            key = getattr(s, what)
            if key:
                found.append({"kind": what, "name": _name(table, key),
                              "earlier": s.origins.get(what, {}).get("turn") not in said})
        return {"found": found, "words": words, "service": _service_name(service),
                "service_earlier": not words, "source": source}

    def _card(self, s: Session, service: str, text: str, parts: List[Line], source: Line, when: dt.datetime,
              helpline: bool = False, outcome: str = "", kind: str = "fixed",
              rows: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """An answer card. kind says where its text came from: one of SOURCE_KINDS."""
        answer = join(*parts)
        card = {"service": _service_name(service), "answer": answer,
                "source": phrase("source_line", source=source, time=time_words(when)),
                "trace": self._trace(s, service, source)}
        if rows:
            card["rows"] = rows
        s.current["source"] = {"kind": kind, "how": SOURCE_KINDS[kind], "name": source["en"],
                               "time": time_words(when)["en"]}
        self._fact(s, "Answer text", source["en"] if kind != "none" else "none",
                   "%s; time on the card: %s" % (SOURCE_KINDS[kind], time_words(when)["en"]))
        s.last_service, s.last_question = service, text
        s.origins["last_service"] = {"turn": s.turns, "how": "answered"}
        s.pending, s.misses, s.noes, s.slow_asked, s.buttons = None, 0, 0, False, False
        reply = self._out(s, "ANSWER", [answer, phrase("source_spoken", source=source), phrase("another_question")],
                          heard=text, card=card, message=phrase("another_question"), helpline=helpline,
                          service=service, outcome=outcome or service)
        # The answer ends with a question ("Do you have another question?"), so the page listens for the reply,
        # as it does after any question of its own (Jeni, 12 Dec: it asked and did not wait).
        s.more_asked = True
        reply["waits"] = reply["more"] = True
        return reply

    def _miss(self, s: Session, line: Line, heard: str, outcome: str, helpline: bool = False,
              options: Optional[List[Dict[str, Any]]] = None, state: str = "LISTEN") -> Dict[str, Any]:
        """A turn that got the farmer nowhere. After two in a row the four buttons come up."""
        s.misses += 1
        if s.misses >= MISSES_BEFORE_BUTTONS and not options:
            self._note(s, "This is the second turn in a row that got the farmer nowhere: show the four buttons and "
                          "the helpline.")
            return self._show_buttons(s, heard=heard, outcome=outcome + "; buttons shown")
        return self._out(s, state, [line], heard=heard, helpline=helpline, options=options, outcome=outcome)

    def _show_buttons(self, s: Session, heard: str, outcome: str) -> Dict[str, Any]:
        s.buttons, s.pending, s.misses, s.noes = True, None, 0, 0
        return self._out(s, "BUTTONS", [phrase("use_buttons", number=cat.HELPLINE_NUMBER)], heard=heard,
                         helpline=True, outcome=outcome)

    def _explain(self, s: Session, state: str, heard: Optional[str], service: Optional[str], outcome: str
                 ) -> Dict[str, Any]:
        """How this turn was decided, for the judge panel. English only: it is a tool for testers."""
        now = s.current
        reading = now.get("reading")
        record = []
        for what, table, label in (("district", cat.DISTRICTS, "District"), ("crop", cat.CROPS, "Crop")):
            if getattr(s, what):
                origin = s.origins.get(what, {})
                record.append({"fact": label, "value": table[getattr(s, what)]["en"], "turn": origin.get("turn"),
                               "how": origin.get("how")})
        if s.last_service:
            record.append({"fact": "Last service answered", "value": _service_name(s.last_service)["en"],
                           "turn": s.origins.get("last_service", {}).get("turn"), "how": "answered"})
        return {
            "turn": s.turns,
            "input": now.get("input", ""),                       # mic, typed, button, silence or start
            "confidence": now.get("confidence"),                 # as the browser gave it, or None
            "limits": {"say_again_below": LOW_CONFIDENCE},
            "arrived": now.get("raw", ""),                       # the words (or the button) of this turn
            "sentence": heard or "",                             # the sentence the reply is about
            "reading": reading_view(reading) if reading else None,
            "steps": list(now.get("trail", [])),
            "state": state,
            "service": _service_name(service)["en"] if service else None,
            "outcome": outcome,
            "source": now.get("source"),
            "ranking": now.get("ranking"),                       # all six services for the sentence, best first
            "route": now.get("route"),                           # the routing rule used, or why it was not routed
            "evidence": list(now.get("evidence", [])),           # each fact the answer rests on, and its origin
            "record": record,                                    # the conversation record after this turn
            "alone": bool(now.get("alone")),                     # judge-mode switch: read with an empty record
            "memory": {"district": cat.DISTRICTS[s.district]["en"] if s.district else None,
                       "crop": cat.CROPS[s.crop]["en"] if s.crop else None,
                       "last_service": _service_name(s.last_service)["en"] if s.last_service else None},
            "waiting_for": WAITING[s.pending["type"]] if s.pending else WAITING["offer"] if s.offer else None,
            "model": now.get("model", "none"),                   # the farm model, when it wrote this answer
            "server_ms": round((time.perf_counter() - now.get("started", time.perf_counter())) * 1000, 1),
        }

    def _out(self, s: Session, state: str, lines: List[Line], heard: Optional[str] = None,
             card: Optional[Dict[str, Any]] = None, message: Optional[Line] = None,
             options: Optional[List[Dict[str, Any]]] = None, helpline: bool = False,
             service: Optional[str] = None, outcome: str = "") -> Dict[str, Any]:
        say = join(*lines)
        explain = self._explain(s, state, heard, service, outcome)
        remembered = ([_name(cat.DISTRICTS, s.district)] if s.district else []) + \
                     ([_name(cat.CROPS, s.crop)] if s.crop else [])
        reply = {
            "session_id": s.id, "state": state, "heard": heard,
            "say": say,                                           # everything the app speaks this turn
            "message": message if card else say,                  # the line shown outside the answer card
            "card": card,
            "options": options or [],
            "buttons": _service_options(cat.BUTTON_SERVICES) if s.buttons else [],
            "helpline": cat.HELPLINE_NUMBER if (helpline or s.buttons) else None,
            "memory": {"district": s.district, "crop": s.crop, "last_service": s.last_service},
            "remembered": remembered,                             # the same, as names the page can show
            "explain": explain,                                   # how this turn was decided (judge mode)
        }
        route = explain["route"]
        handed = ["%s: %s (%s)" % (e["fact"], e["value"], e["origin"]) for e in explain["evidence"] if e["handed_on"]]
        s.log.append({"n": s.turns, "time": self._clock().astimezone(IST).strftime("%Y-%m-%d %H:%M:%S"),
                      "input": s.current.get("input", ""), "heard": heard or "",
                      "confidence": s.current.get("confidence"),
                      "state": state, "service": service or "", "outcome": outcome, "said": say["en"],
                      "route": route["label"] if route else "", "handed_on": handed,
                      "steps": explain["steps"]})
        del s.log[:-MAX_LOG_TURNS]
        s.trace.append({"at": time.time(), "time": s.log[-1]["time"], "said": say["en"], "explain": explain,
                        "source_line": card["source"]["en"] if card else "",
                        "rows": list(card.get("rows") or []) if card else [], "heard_by": ""})
        del s.trace[:-MAX_LOG_TURNS]
        return reply
