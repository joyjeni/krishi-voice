"""The conversation: what the app does with each thing the farmer says.

One call to Dialogue.turn() is one turn. The reply says what to speak, what to show, and
which buttons to offer. The rules, in order:

  nothing heard                 -> "I could not hear you"; after two misses show the four buttons
  a script the app cannot read  -> "I work in Kannada, Hindi, Tamil and English for now" and the helpline
  speech recogniser not sure    -> ask once to say it again slowly, then repeat it back: yes or no
  two services fit equally      -> ask which of the two
  only a weak hint of a service -> ask "Is this about X?"
  a follow-up with no topic     -> reuse the last service if it can take one, else ask for the full question
  nothing fits                  -> "I am not sure, I will not guess" and the helpline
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
from typing import Any, Callable, Dict, List, Optional

from . import catalogue as cat
from .prices import PriceBook
from .router import Reading, spare_words, understand
from .languages import CODES, Line
from .strings import date_words, join, phrase
from .weather import IST, Forecasts, WeatherUnavailable, millimetres

LOW_CONFIDENCE = 0.5      # below this: ask to say it again slowly (once)
SURE_CONFIDENCE = 0.8     # below this: repeat the sentence back and ask yes or no
MISSES_BEFORE_BUTTONS = 2
MAX_LOG_TURNS = 200
MAX_SESSIONS = 200
CLEAR_SCORE = 2           # the points a service needs before the app answers without asking first
CARRY_SERVICES = ("weather", "price")     # a follow-up with no service word can lean on these two

# How a fact came into the conversation record, in the words of the judge panel.
SAID, REPLIED, TAPPED = "said in the sentence", "given in reply to the app's question", "tapped on a button"

# The routing rules, in the words of the judge panel. The code names the one it used at the line that uses it.
ROUTES = {
    "clear": "Clear match: the words of this sentence point to one service.",
    "carried": "Carried over: no service word in this sentence, and it leans on the last question answered.",
    "backed": "Backed by the conversation: a weak match that the question before this one supports.",
    "safety": "Safety rule: a request for a chemical or a dose always gets the pest safety line.",
    "tap": "Chosen by a tap on a service button.",
    "yes": "Chosen by the farmer's yes to the app's question \"Is this about ...?\"",
    "picked": "Chosen by the farmer between the two services the app offered.",
    "tie": "Not routed: two services fit equally, so the app asks which one.",
    "weak": "Not routed: only a weak hint of a service, so the app asks before answering.",
    "no_topic": "Not routed: it reads like a follow-up, and there is no earlier question that it can be carried "
                "over to, so the app asks for the full question.",
    "no_source": "Not routed: a full question about a crop that none of the six services covers. The app has no "
                 "checked source for it, so it says so and gives the helpline. It does not guess.",
    "short": "Not routed: too little was said, so the app asks to say it again.",
    "none": "Not routed: no word points to a service. The app gives the helpline and does not guess.",
}

# What the app is waiting for after it has asked something, in the words of the judge panel.
WAITING = {
    "confirm": "a yes or a no (was the sentence heard right)",
    "service_yes_no": "a yes or a no (is it about this service)",
    "service": "a choice between two services",
    "district": "the district",
    "crop": "the crop",
}

# Where the text of an answer comes from, in the words of the judge panel.
SOURCE_KINDS = {
    "live": "fetched from the live service for this question",
    "copy": "the kept copy of a live fetch (each district is kept for 30 minutes)",
    "file": "a row of the owner's price file",
    "fixed": "a fixed line written into the app",
    "none": "no source could be used, so no answer is given",
}


@dataclass
class Session:
    id: str
    district: Optional[str] = None
    crop: Optional[str] = None
    last_service: Optional[str] = None
    last_question: Optional[str] = None
    pending: Optional[Dict[str, Any]] = None      # a question the app has asked and is waiting on
    misses: int = 0                               # turns in a row that were not heard or not understood
    noes: int = 0                                 # "no" answers in a row at the repeat-back
    slow_asked: bool = False                      # "say it again, slowly" is asked only once per question
    buttons: bool = False                         # the four large buttons are showing
    log: List[Dict[str, Any]] = field(default_factory=list)
    turns: int = 0                                # turns taken so far; the first turn is number 1
    # Where each fact of the record came from: {"district": {"turn": 2, "how": "said in the sentence"}, ...}
    origins: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    started: float = field(default_factory=time.time)
    current: Dict[str, Any] = field(default_factory=dict)        # how this turn arrived and what was decided
    lock: Any = field(default_factory=threading.Lock, repr=False)  # one turn at a time per session

    def forget(self) -> None:
        """Start over: forget the district, the crop and the last question. The test log is kept."""
        self.district = self.crop = self.last_service = self.last_question = self.pending = None
        self.origins = {}
        self.misses = self.noes = 0
        self.slow_asked = self.buttons = False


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


def _name(table: Dict[str, Dict[str, Any]], key: str) -> Line:
    return {lang: table[key][lang] for lang in CODES}


def _service_name(key: str) -> Line:
    return dict(cat.SERVICES[key]["name"])


def _names(table: Dict[str, Dict[str, Any]]) -> Line:
    return {lang: ", ".join(v[lang] for v in table.values()) for lang in CODES}


def _options(prefix: str, table: Dict[str, Dict[str, Any]], keys: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    return [{"id": "%s:%s" % (prefix, k), "label": _name(table, k)} for k in (keys or list(table))]


def _service_options(keys: List[str]) -> List[Dict[str, Any]]:
    return [{"id": "service:%s" % k, "label": _service_name(k)} for k in keys]


def _district_options() -> List[Dict[str, Any]]:
    """Every district as a button, in the order of the English names."""
    return _options("district", cat.DISTRICTS, sorted(cat.DISTRICTS, key=lambda k: cat.DISTRICTS[k]["en"]))


YES_NO = [{"id": "yes", "label": phrase("yes")}, {"id": "no", "label": phrase("no")}]


def _repeat_back(text: str) -> Line:
    """ "You said: ... Is that right?" The sentence's own closing mark is dropped, so it does not meet the full stop."""
    return phrase("confirm", text=text.rstrip(" ?.!\u0964"))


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
    return {"text": reading.text, "words": reading.words, "services": services,
            "district": cat.DISTRICTS[reading.district]["en"] if reading.district else None,
            "district_choices": [cat.DISTRICTS[d]["en"] for d in reading.district_choices],
            "crop": cat.CROPS[reading.crop]["en"] if reading.crop else None,
            "yes_no": reading.yes_no, "flags": flags}


class Dialogue:
    def __init__(self, forecasts: Forecasts, prices: PriceBook,
                 clock: Optional[Callable[[], dt.datetime]] = None) -> None:
        self.forecasts = forecasts
        self.prices = prices
        self._clock = clock or (lambda: dt.datetime.now(IST))

    # ------------------------------------------------------------------ one turn
    def turn(self, s: Session, kind: str, text: str = "", confidence: Optional[float] = None,
             source: str = "mic", choice: Optional[str] = None, simulated: bool = False,
             forecast_down: bool = False, new_question: bool = False, alone: bool = False) -> Dict[str, Any]:
        """kind: "start", "utterance", "silence" or "button". source: "mic" or "typed".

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
                         "evidence": [], "alone": bool(alone),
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
        if turn == s.turns:
            self._fact(s, label, table[key]["en"], "this turn: %s" % how)
        elif turn == s.current.get("sentence_turn"):
            self._fact(s, label, table[key]["en"], "the sentence of turn %s, which this turn completes" % turn)
        else:
            self._fact(s, label, table[key]["en"], "the conversation record: %s in turn %s" % (how, turn),
                       handed_on=True)

    @staticmethod
    def _routed(s: Session, rule: str, service: Optional[str] = None) -> None:
        """Name the routing rule this turn used (one of ROUTES)."""
        s.current["route"] = {"rule": rule, "label": ROUTES[rule], "turn": s.turns,
                              "service": cat.SERVICES[service]["name"]["en"] if service else None}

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
        if kind == "button":
            return self._button(s, choice or "")
        text = (text or "").strip()[:500]
        if not text:
            self._note(s, "The sentence was empty.")
            return self._miss(s, phrase("not_heard"), heard="", outcome="nothing heard")
        reading = self._read(s, text)
        if reading.other_script:
            self._note(s, "Most letters are in %s script. The app serves Kannada, Hindi, Tamil and English for "
                          "now, so it says so and gives the helpline." % reading.other_script)
            return self._out(s, "LISTEN", [phrase("other_language", number=cat.HELPLINE_NUMBER)], heard=text,
                             helpline=True, outcome="other language (%s script)" % reading.other_script)
        if s.pending:
            self._note(s, "The app had asked a question and was waiting for %s." % WAITING[s.pending["type"]])
            return self._waiting(s, text, reading)
        return self._question(s, text, reading, confidence, source)

    # ------------------------------------------------------------------ a new question
    def _question(self, s: Session, text: str, reading: Reading, confidence: Optional[float], source: str
                  ) -> Dict[str, Any]:
        if source == "mic":
            known = confidence is not None and confidence > 0
            if known and confidence < LOW_CONFIDENCE and not s.slow_asked:
                s.slow_asked = True
                self._note(s, "The browser's confidence is %.2f, below %.2f: ask once to say it again slowly."
                           % (confidence, LOW_CONFIDENCE))
                return self._out(s, "LISTEN", [phrase("say_again_slowly")], heard=text, outcome="low confidence")
            if not known or confidence < SURE_CONFIDENCE:
                self._wait(s, "confirm", text=text)
                if known:
                    self._note(s, "The browser's confidence is %.2f, below %.2f: repeat the sentence back and wait "
                                  "for a yes or a no before doing anything with it." % (confidence, SURE_CONFIDENCE))
                else:
                    self._note(s, "The browser gave no confidence: repeat the sentence back and wait for a yes or "
                                  "a no before doing anything with it.")
                return self._out(s, "CONFIRM", [_repeat_back(text)], heard=text, options=YES_NO,
                                 outcome="repeat back")
            self._note(s, "The browser's confidence is %.2f, which is %.2f or more: no repeat-back."
                       % (confidence, SURE_CONFIDENCE))
        else:
            self._note(s, "Typed or dictated into the box, so the farmer has already seen the words: no repeat-back.")
        return self._route(s, text, reading)

    def _route(self, s: Session, text: str, reading: Reading) -> Dict[str, Any]:
        """Pick the service for a sentence the farmer has confirmed, or ask when it is not clear.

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

        if top["total"] == 0:                      # nothing points to a service
            if self._leans(reading):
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
            if reading.crop:
                self._note(s, "It asks something about %s that none of the six services covers. The app has no "
                              "checked source for it: it says so and gives the helpline. It does not guess."
                           % cat.CROPS[reading.crop]["en"])
                self._routed(s, "no_source")
                return self._out(s, "LISTEN", [phrase("cannot_answer_crop", crop=_name(cat.CROPS, reading.crop),
                                                      number=cat.HELPLINE_NUMBER)],
                                 heard=text, helpline=True, outcome="no checked source for this crop question")
            if reading.words < 3 and not s.slow_asked:
                s.slow_asked = True
                self._note(s, "No service word matched and the sentence has fewer than three words: ask once to "
                              "say it again.")
                self._routed(s, "short")
                return self._out(s, "LISTEN", [phrase("say_again_slowly")], heard=text, outcome="too short")
            self._note(s, "No word in the lists points to a service. The app does not guess: it says so and gives "
                          "the helpline.")
            self._routed(s, "none")
            return self._miss(s, phrase("not_sure", number=cat.HELPLINE_NUMBER), heard=text, helpline=True,
                              outcome="no service fits")

        if second["total"] == top["total"]:        # a tie; the conversation never breaks one
            a, b = top["id"], second["id"]
            self._note(s, "%s and %s both score %d: ask which one, do not pick."
                       % (_service_name(a)["en"], _service_name(b)["en"], top["total"]))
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

        if kind == "confirm":
            if yes_no == "yes":
                s.pending, s.noes = None, 0
                self._note(s, "The farmer said yes, so the sentence that was repeated back is now used.")
                self._resume(s, p)
                return self._route(s, p["text"], self._read(s, p["text"]))
            if yes_no == "no":
                s.pending, s.noes = None, s.noes + 1
                if s.noes >= MISSES_BEFORE_BUTTONS:
                    self._note(s, "The farmer said no for the second time in a row: show the four buttons and the "
                                  "helpline.")
                    return self._show_buttons(s, heard=text, outcome="two no's")
                self._note(s, "The farmer said no: apologise and listen again.")
                return self._out(s, "LISTEN", [phrase("sorry_again")], heard=text, outcome="said no")
            if reading.scores:                     # the farmer asked again instead of saying yes or no
                p["text"], p["turn"] = text, s.turns
                self._note(s, "Instead of yes or no, a new question was heard: it is repeated back in place of the "
                              "old one.")
                return self._out(s, "CONFIRM", [_repeat_back(text)], heard=text, options=YES_NO,
                                 outcome="repeat back")
            self._note(s, "Neither yes nor no was heard: ask again.")
            return self._miss(s, _repeat_back(p["text"]), heard=text, options=YES_NO, state="CONFIRM",
                              outcome="yes or no not heard")

        if kind == "service_yes_no":
            if yes_no == "yes":
                s.pending = None
                self._note(s, "The farmer said yes: %s answers." % _service_name(p["service"])["en"])
                self._resume(s, p)
                self._routed(s, "yes", p["service"])
                self._fact(s, "Service", _service_name(p["service"])["en"],
                           "this turn: the farmer's yes to the app's question about the sentence of turn %d"
                           % p["turn"])
                return self._answer(s, p["service"], p["text"], self._read(s, p["text"]))
            if yes_no == "no":
                s.pending = None
                self._resume(s, p)
                self._routed(s, "none")
                self._note(s, "The farmer said no. The app does not try a second guess: it gives the helpline.")
                return self._miss(s, phrase("not_sure", number=cat.HELPLINE_NUMBER), heard=text, helpline=True,
                                  outcome="no service fits")
            if reading.scores:
                s.pending = None
                self._note(s, "Instead of yes or no, a new question was heard: it is taken as a new question.")
                return self._route(s, text, reading)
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
                return self._answer(s, picked, p["text"], self._read(s, p["text"]))
            self._note(s, "The reply did not pick one of the two: ask again.")
            return self._miss(s, phrase("which_service", a=_service_name(a), b=_service_name(b)), heard=text,
                              options=_service_options([a, b]), state="ASK", outcome="choice not heard")

        if kind in ("district", "crop"):
            found = reading.district if kind == "district" else reading.crop
            if found:
                s.pending = None
                again = self._read(s, p["text"])    # the first sentence, now with the missing piece filled in
                how = TAPPED if s.current["input"].startswith("button") else REPLIED
                self._remember(s, kind, found, how)
                if kind == "district":
                    again.district = found
                    again.district_choices = []
                    s.current["district_noted"] = True
                    self._note(s, "District given: %s. The earlier sentence is answered with it."
                               % cat.DISTRICTS[found]["en"])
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
            if ranked and ranked[0][1] >= 2:       # a new question instead of an answer
                s.pending = None
                self._note(s, "Instead of a %s, a new question was heard: it is taken as a new question." % kind)
                return self._route(s, text, reading)
            if kind == "district":             # 31 names are too many to read aloud: they are offered as buttons
                self._note(s, "No district from the list was heard: the app asks again and offers the districts "
                              "as buttons.")
                return self._miss(s, phrase("district_not_known"), heard=text, options=_district_options(),
                                  state="ASK", outcome="district not heard")
            self._note(s, "No crop from the list was heard: the app names the ones it knows and offers them as "
                          "buttons.")
            return self._miss(s, phrase("crop_not_known", names=_names(cat.CROPS)), heard=text,
                              options=_options("crop", cat.CROPS), state="ASK", outcome="crop not heard")

        s.pending = None
        return self._route(s, text, reading)

    # ------------------------------------------------------------------ a tap on a button
    def _button(self, s: Session, choice: str) -> Dict[str, Any]:
        group, _, key = choice.partition(":")
        if choice in ("yes", "no") and s.pending and s.pending["type"] in ("confirm", "service_yes_no"):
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
            else:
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
        if service == "pest":
            self._note(s, "Pest and disease questions get one fixed safety line. The app does not diagnose, and "
                          "never names a chemical or a dose.")
            refuse = reading.unsafe or reading.amount
            if reading.unsafe:
                self._note(s, "The sentence asks for a chemical or a dose: the refusal line is added.")
            elif reading.amount:
                self._note(s, "The sentence has a word for an amount: the refusal line is added.")
            parts = [phrase("pest_advice")] + ([phrase("pest_no_dose")] if refuse else [])
            return self._card(s, service, text, parts, phrase("pest_source"), now)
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
            self._note(s, "District: %s, %s." % (cat.DISTRICTS[district]["en"], "from the sentence"
                                                 if reading.district else "remembered from earlier in this "
                                                                          "conversation"))
        return None

    def _weather(self, s: Session, text: str, reading: Reading) -> Dict[str, Any]:
        ask = self._need_district(s, "weather", text, reading)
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
        if not self.prices.has_rows():
            self._note(s, "The price file (data/prices.csv) has no rows. The app has no other place to take a price "
                          "from, so it gives none.")
            return self._card(s, "price", text, [phrase("price_no_file", number=cat.HELPLINE_NUMBER)],
                              phrase("no_source"), now, helpline=True, outcome="no price file", kind="none")
        crop = reading.crop or s.crop
        if not crop:
            self._wait(s, "crop", service="price", text=text)
            self._note(s, "A price needs a crop, and none is in the sentence or remembered: ask for it.")
            return self._out(s, "ASK", [phrase("ask_crop")], heard=text, options=_options("crop", cat.CROPS),
                             service="price", outcome="crop needed")
        self._note(s, "Crop: %s, %s." % (cat.CROPS[crop]["en"], "from the sentence" if reading.crop
                                         else "remembered from earlier in this conversation"))
        self._known(s, "crop", crop)
        ask = self._need_district(s, "price", text, reading)
        if ask:
            return ask
        district = reading.district or s.district
        row = self.prices.latest(district, crop)
        if not row:
            self._note(s, "The price file has no row for %s in %s, so no price is given."
                       % (cat.CROPS[crop]["en"], cat.DISTRICTS[district]["en"]))
            return self._card(s, "price", text, [phrase("price_none", number=cat.HELPLINE_NUMBER)], phrase("no_source"),
                              now, helpline=True, outcome="no price for %s in %s" % (crop, district), kind="none")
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

    # ------------------------------------------------------------------ building replies
    def _card(self, s: Session, service: str, text: str, parts: List[Line], source: Line, when: dt.datetime,
              helpline: bool = False, outcome: str = "", kind: str = "fixed") -> Dict[str, Any]:
        """An answer card. kind says where its text came from: one of SOURCE_KINDS."""
        answer = join(*parts)
        card = {"service": _service_name(service), "answer": answer,
                "source": phrase("source_line", source=source, time=time_words(when))}
        s.current["source"] = {"kind": kind, "how": SOURCE_KINDS[kind], "name": source["en"],
                               "time": time_words(when)["en"]}
        self._fact(s, "Answer text", source["en"] if kind != "none" else "none",
                   "%s; time on the card: %s" % (SOURCE_KINDS[kind], time_words(when)["en"]))
        s.last_service, s.last_question = service, text
        s.origins["last_service"] = {"turn": s.turns, "how": "answered"}
        s.pending, s.misses, s.noes, s.slow_asked, s.buttons = None, 0, 0, False, False
        return self._out(s, "ANSWER", [answer, phrase("source_spoken", source=source), phrase("another_question")],
                         heard=text, card=card, message=phrase("another_question"), helpline=helpline,
                         service=service, outcome=outcome or service)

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
            record.append({"fact": "Last service answered", "value": cat.SERVICES[s.last_service]["name"]["en"],
                           "turn": s.origins.get("last_service", {}).get("turn"), "how": "answered"})
        return {
            "turn": s.turns,
            "input": now.get("input", ""),                       # mic, typed, button, silence or start
            "confidence": now.get("confidence"),                 # as the browser gave it, or None
            "limits": {"say_again_below": LOW_CONFIDENCE, "repeat_back_below": SURE_CONFIDENCE},
            "arrived": now.get("raw", ""),                       # the words (or the button) of this turn
            "sentence": heard or "",                             # the sentence the reply is about
            "reading": reading_view(reading) if reading else None,
            "steps": list(now.get("trail", [])),
            "state": state,
            "service": cat.SERVICES[service]["name"]["en"] if service else None,
            "outcome": outcome,
            "source": now.get("source"),
            "ranking": now.get("ranking"),                       # all six services for the sentence, best first
            "route": now.get("route"),                           # the routing rule used, or why it was not routed
            "evidence": list(now.get("evidence", [])),           # each fact the answer rests on, and its origin
            "record": record,                                    # the conversation record after this turn
            "alone": bool(now.get("alone")),                     # judge-mode switch: read with an empty record
            "memory": {"district": cat.DISTRICTS[s.district]["en"] if s.district else None,
                       "crop": cat.CROPS[s.crop]["en"] if s.crop else None,
                       "last_service": cat.SERVICES[s.last_service]["name"]["en"] if s.last_service else None},
            "waiting_for": WAITING[s.pending["type"]] if s.pending else None,
            "model": "none",                                     # no language model is in the answer path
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
        return reply
