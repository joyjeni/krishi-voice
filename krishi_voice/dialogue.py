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
from .router import Reading, understand
from .languages import CODES, Line
from .strings import date_words, join, phrase
from .weather import IST, Forecasts, WeatherUnavailable, millimetres

LOW_CONFIDENCE = 0.5      # below this: ask to say it again slowly (once)
SURE_CONFIDENCE = 0.8     # below this: repeat the sentence back and ask yes or no
MISSES_BEFORE_BUTTONS = 2
MAX_LOG_TURNS = 200
MAX_SESSIONS = 200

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
    started: float = field(default_factory=time.time)
    current: Dict[str, Any] = field(default_factory=dict)        # how this turn arrived and what was decided
    lock: Any = field(default_factory=threading.Lock, repr=False)  # one turn at a time per session

    def forget(self) -> None:
        """Start over: forget the district, the crop and the last question. The test log is kept."""
        self.district = self.crop = self.last_service = self.last_question = self.pending = None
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
                         "words": [{"word": w, "weight": weights[w]} for w in reading.matched.get(key, [])]})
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
             forecast_down: bool = False, new_question: bool = False) -> Dict[str, Any]:
        """kind: "start", "utterance", "silence" or "button". source: "mic" or "typed".

        The last three are test switches for judge mode. Each one is written into the steps of the turn:
        simulated      this turn was sent in place of the microphone; the log says so
        forecast_down  treat the forecast service as unreachable for this turn
        new_question   drop a question the app is waiting on, so the sentence is read as a new question
        """
        with s.lock:
            arrived = source if kind == "utterance" else kind
            raw = (text or "").strip()[:500] if kind == "utterance" else (choice or "") if kind == "button" else ""
            s.current = {"input": arrived + (" (simulated)" if simulated else ""), "confidence": confidence,
                         "raw": raw, "trail": [], "reading": None, "source": None,
                         "forecast_down": bool(forecast_down), "started": time.perf_counter()}
            if simulated:
                self._note(s, "Sent from judge mode in place of the microphone.")
            if new_question and s.pending:
                s.pending = None
                self._note(s, "Sent from the judge-mode list: the question the app was waiting on is dropped, so "
                              "this sentence is read as a new question.")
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
                s.pending = {"type": "confirm", "text": text}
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
        """Pick the service for a sentence the farmer has confirmed, or ask when it is not clear."""
        if reading.crop:
            s.crop = reading.crop
        if reading.district:
            s.district = reading.district
        ranked = reading.ranked()
        if not ranked:
            if reading.unsafe:                     # "which medicine, what dose" with no other word
                self._note(s, "No service word matched, but the sentence asks for a chemical or a dose: the pest "
                              "safety line answers.")
                return self._answer(s, "pest", text, reading)
            leans = (reading.follow_up or reading.tomorrow or reading.district or reading.district_choices
                     or reading.crop)
            if leans and s.last_service in ("weather", "price"):
                self._note(s, "No service word matched. The sentence leans on the last question, so %s answers "
                              "again." % _service_name(s.last_service)["en"])
                return self._answer(s, s.last_service, text, reading)
            if leans:
                self._note(s, "No service word matched. It reads like a follow-up, and there is no earlier weather "
                              "or price question to reuse: ask for the full question.")
                return self._miss(s, phrase("need_full_question"), heard=text, outcome="follow-up with no topic")
            if reading.words < 3 and not s.slow_asked:
                s.slow_asked = True
                self._note(s, "No service word matched and the sentence has fewer than three words: ask once to "
                              "say it again.")
                return self._out(s, "LISTEN", [phrase("say_again_slowly")], heard=text, outcome="too short")
            self._note(s, "No word in the lists points to a service. The app does not guess: it says so and gives "
                          "the helpline.")
            return self._miss(s, phrase("not_sure", number=cat.HELPLINE_NUMBER), heard=text, helpline=True,
                              outcome="no service fits")
        service, score = ranked[0]
        if len(ranked) > 1 and ranked[1][1] == score:
            a, b = service, ranked[1][0]
            s.pending = {"type": "service", "choices": [a, b], "text": text}
            self._note(s, "%s and %s both score %d: ask which one, do not pick."
                       % (_service_name(a)["en"], _service_name(b)["en"], score))
            return self._out(s, "ASK", [phrase("which_service", a=_service_name(a), b=_service_name(b))], heard=text,
                             options=_service_options([a, b]), outcome="two services fit: %s, %s" % (a, b))
        backed = s.last_service == service or (service == "insurance" and s.last_service == "pest")
        if score < 2 and not backed:
            s.pending = {"type": "service_yes_no", "service": service, "text": text}
            self._note(s, "%s is the best match with a score of only %d (a clear match needs 2): ask before "
                          "answering." % (_service_name(service)["en"], score))
            return self._out(s, "CONFIRM", [phrase("is_it_service", a=_service_name(service))], heard=text,
                             options=YES_NO, outcome="weak hint of %s" % service)
        if len(ranked) > 1:
            self._note(s, "%s fits with a score of %d, ahead of %s with %d."
                       % (_service_name(service)["en"], score, _service_name(ranked[1][0])["en"], ranked[1][1]))
        else:
            self._note(s, "%s fits with a score of %d. No other service matched."
                       % (_service_name(service)["en"], score))
        if score < 2:
            self._note(s, "The score is below 2, but the question before this one was about %s, so it is "
                          "accepted without asking." % _service_name(s.last_service)["en"])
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
                p["text"] = text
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
                return self._answer(s, p["service"], p["text"], self._read(s, p["text"]))
            if yes_no == "no":
                s.pending = None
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
                return self._answer(s, picked, p["text"], self._read(s, p["text"]))
            self._note(s, "The reply did not pick one of the two: ask again.")
            return self._miss(s, phrase("which_service", a=_service_name(a), b=_service_name(b)), heard=text,
                              options=_service_options([a, b]), state="ASK", outcome="choice not heard")

        if kind in ("district", "crop"):
            found = reading.district if kind == "district" else reading.crop
            if found:
                s.pending = None
                again = self._read(s, p["text"])    # the first sentence, now with the missing piece filled in
                if kind == "district":
                    s.district = again.district = found
                    again.district_choices = []
                    s.current["district_noted"] = True
                    self._note(s, "District given: %s. The earlier sentence is answered with it."
                               % cat.DISTRICTS[found]["en"])
                else:
                    s.crop = again.crop = found
                    self._note(s, "Crop given: %s. The earlier sentence is answered with it." % cat.CROPS[found]["en"])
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
            table = cat.DISTRICTS if kind == "district" else cat.CROPS
            self._note(s, "No %s from the list was heard: the app names the ones it knows and offers them as "
                          "buttons." % kind)
            return self._miss(s, phrase(kind + "_not_known", names=_names(table)), heard=text,
                              options=_options(kind, table), state="ASK", outcome="%s not heard" % kind)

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
            text = s.pending["text"] if s.pending and s.pending["type"] == "service" else label
            s.pending = None
            self._note(s, "Tapped: %s. A tap is a clear choice, so that service answers." % label)
            return self._answer(s, key, text, self._read(s, text))
        self._note(s, "A button that does not fit the current question was tapped: ask for the problem again.")
        return self._out(s, "LISTEN", [phrase("ask_problem")], outcome="unknown button")

    # ------------------------------------------------------------------ answers
    def _answer(self, s: Session, service: str, text: str, reading: Reading) -> Dict[str, Any]:
        if reading.crop:
            s.crop = reading.crop
        if reading.district:
            s.district = reading.district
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
            s.pending = {"type": "district", "service": service, "text": text}
            self._note(s, "Two districts are possible (%s, %s): ask which."
                       % (cat.DISTRICTS[a]["en"], cat.DISTRICTS[b]["en"]))
            return self._out(s, "ASK", [phrase("which_district", a=_name(cat.DISTRICTS, a), b=_name(cat.DISTRICTS, b))],
                             heard=text, options=_options("district", cat.DISTRICTS, [a, b]), service=service,
                             outcome="two districts fit")
        if not (reading.district or s.district):
            s.pending = {"type": "district", "service": service, "text": text}
            self._note(s, "%s needs a district, and none is in the sentence or remembered: ask for it."
                       % _service_name(service)["en"])
            return self._out(s, "ASK", [phrase("ask_district")], heard=text, options=_options("district", cat.DISTRICTS),
                             service=service, outcome="district needed")
        district = reading.district or s.district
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
            s.pending = {"type": "crop", "service": "price", "text": text}
            self._note(s, "A price needs a crop, and none is in the sentence or remembered: ask for it.")
            return self._out(s, "ASK", [phrase("ask_crop")], heard=text, options=_options("crop", cat.CROPS),
                             service="price", outcome="crop needed")
        self._note(s, "Crop: %s, %s." % (cat.CROPS[crop]["en"], "from the sentence" if reading.crop
                                         else "remembered from earlier in this conversation"))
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
        s.last_service, s.last_question = service, text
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
        return {
            "turn": len(s.log) + 1,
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
        s.log.append({"n": len(s.log) + 1, "time": self._clock().astimezone(IST).strftime("%Y-%m-%d %H:%M:%S"),
                      "input": s.current.get("input", ""), "heard": heard or "",
                      "confidence": s.current.get("confidence"),
                      "state": state, "service": service or "", "outcome": outcome, "said": say["en"],
                      "steps": explain["steps"]})
        del s.log[:-MAX_LOG_TURNS]
        return reply
