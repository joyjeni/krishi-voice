"""The web server: the page, one endpoint for a turn of the conversation, and the test pages.

Standard library only, so the app starts with no installs and no keys.

    GET  /               the page (add ?judge=1 to open it in judge mode)
    GET  /check          the listening check: five sentences read aloud in any of the four languages
    GET  /static/<file>  page files
    GET  /manifest.webmanifest   so that a phone can put the page on its home screen (see docs/android_demo.md)

Every reply is sent with "Cache-Control: no-store", and there is no service worker: the app lives on the server,
and a browser that opens it keeps no copy of the page or of an answer.
    GET  /api/ui         page labels, the languages, the helpline number, the services and the test sentences
    POST /api/turn       one turn: {"session_id", "kind", "text", "confidence", "source", "choice"}; and
                         "place" with the yes to a seller's offer
                         (judge-mode switches: "simulated", "forecast_down", "new_question", "alone")
    POST /api/read       how one sentence is read, with no conversation: {"text"}
    POST /api/listen     one recorded sentence, sent to Wispr Flow to be written down: {"audio", "lang",
                         "session_id", "asked"}. Only when WISPR_FLOW_API_KEY is set (see krishi_voice/flow.py).
    GET  /api/health     {"ok": true}
    GET  /api/prices     where prices come from right now: is a data.gov.in key set, is the live service
                         answering, and which days it has. For the owner; the key is never shown
    GET  /log            the test log: the turns held in memory (see LOG_PAGE below)
    GET  /near           the buyer's page: sellers within 2 km, as each seller said it (krishi_voice/nearby.py)
    POST /api/near       sellers near a place: {"lat", "lon", "text"}. The place is used and not kept
    POST /api/ask        a buyer asks a seller to keep an item: {"listing", "how"}; the reply holds a code
    POST /api/ask/done   what happened: {"key", "outcome"} with taken, refused or cancelled
    POST /api/stall      for the seller's page: {"session_id"}; who has asked, by code
    GET  /analysis       what the backend did, turn by turn, on a page of its own (same LOG_PAGE rule)
    GET  /api/analysis   the same as JSON: ?session=<id>

The voice service router (krishi_voice/platform.py): one voice engine, many customers. Krishi Voice is the first;
every other customer is a config in customers/, or the one filled in on the setup page.
    GET  /setup          the setup page: a new customer's services, knowledge base and requests, then talk to it
    GET  /api/customer   one demo customer's config as written: ?id=<id> (the setup page's "start from")
    POST /api/route      one turn with a customer other than Krishi Voice: {"customer", "keep", "kind", "text",
                         "confidence", "source", "heard_by", "choice", "session_id"}, and "config" for the
                         customer of the setup page. "keep" is the conversation state the last reply gave
    POST /api/customer/check  a config from the setup page: can it be used, what to look at, where each test
                         sentence goes. Nothing is kept

Settings, all optional (see .env.example):
    LOG_PAGE  "own" (default): /log shows one conversation, the one whose id is in the link.
              "all": /log shows every conversation the server holds. For the owner's own machine.
    WISPR_FLOW_API_KEY   the owner's Wispr Flow API key: the microphone button then listens through Flow.
    DATA_GOV_IN_API_KEY  the owner's data.gov.in key: mandi prices are then read live, newest day first.
    FARM_MODEL_URL       the owner's farm model (see krishi_voice/farm.py): it then answers the farm questions no
                         checked source covers, pest questions, and the district of a place. Marked as AI.
"""
from __future__ import annotations

import base64
import binascii
import html
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlparse

from . import __version__
from . import catalogue as cat
from .dialogue import MAX_LOG_TURNS, SOURCE_KINDS, Dialogue, Sessions, reading_view
from .farm import Advisor
from .examples import FIVE, TRY
from .flow import VIDEO_COMMANDS, Ears, FlowError, languages_for
from . import nearby
from .languages import CODES, DEFAULT, LANGUAGES
from .mandi import MandiBook
from .prices import PriceBook
from .platform import CUSTOM, KRISHI, ConfigError, Router, check as check_config, customer_from_config, \
    load_customers
from .router import understand
from .strings import UI, phrase
from .weather import IST, Forecasts
from .videos import Shelf
from .youtube import Finder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
# Wispr Flow's own logo, when the owner has put the official file in static/. The app does not draw the
# logo itself: without the file, the page shows its own sound-wave mark wherever Wispr Flow is used.
FLOW_LOGO_FILES = ("wispr-flow-logo.svg", "wispr-flow-logo.png")


def flow_logo() -> Optional[str]:
    """The address of Wispr Flow's logo file in static/, or None when it has not been added."""
    for name in FLOW_LOGO_FILES:
        if os.path.isfile(os.path.join(STATIC, name)):
            return "/static/" + name
    return None
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
         ".ico": "image/x-icon", ".webmanifest": "application/manifest+json; charset=utf-8"}
MAX_BODY = 8 * 1024
MAX_CONFIG_BODY = 80 * 1024       # a turn or a check that carries a customer's config from the setup page
CONFIG_PATHS = ("/api/route", "/api/customer/check")
MAX_SOUND_BODY = 1400 * 1024      # one sentence of at most 30 seconds, as base64, with room for the other fields
KINDS = ("start", "utterance", "silence", "button", "after_video")
HEARD_BY = {"flow_api": "Wispr Flow (Voice Interface API), from the microphone button",
            "dictation": "a voice keyboard typing into the box (Wispr Flow or another), sent on its own",
            "browser": "the browser's own speech recognition"}


class App:
    """Everything the handlers share."""

    def __init__(self, dialogue: Optional[Dialogue] = None, log_page: Optional[str] = None,
                 ears: Optional[Ears] = None, mic: Optional[str] = None,
                 customers: Optional[Dict[str, Any]] = None) -> None:
        self.sessions = Sessions()
        self.ears = ears or Ears(os.environ.get("WISPR_FLOW_API_KEY"), os.environ.get("WISPR_FLOW_API_URL"))
        self.dialogue = dialogue or Dialogue(
            Forecasts(), PriceBook(os.path.join(ROOT, "data", "prices.csv")),
            mandi=MandiBook(os.path.join(ROOT, "data", "mandi"), key=os.environ.get("DATA_GOV_IN_API_KEY")),
            stall=nearby.Stall(), advisor=Advisor.from_env(),
            videos=Shelf.from_file(os.path.join(ROOT, "data", "videos.json")),
            finder=Finder(os.environ.get("YOUTUBE_API_KEY")))
        chosen = (log_page if log_page is not None else os.environ.get("LOG_PAGE", "own")).strip().lower()
        self.log_all = chosen == "all"
        # The voice input the page offers. "keyboard" (the default, the phone page for the Scaler x Wispr Flow
        # demo): no microphone buttons. The farmer speaks through Wispr Flow's keyboard on a phone, or its app on a
        # computer, which types into the box; a globe key in the box points to it. "flow": the big round Wispr Flow
        # button, which puts the cursor in the box for the Wispr Flow app, or records for Flow's API when
        # WISPR_FLOW_API_KEY is set, with the browser's own speech recognition as a small mic in the box, to compare
        # the two. "both": the older layout, the browser's speech recognition behind the round button when there is
        # no Flow key.
        # KRISHI_MIC sets it for the server; ?mic=keyboard, ?mic=flow or ?mic=both in the address sets it for one page.
        # With a Wispr Flow API key and no KRISHI_MIC, the big Wispr Flow button is on: Flow hears the farmer.
        default_mic = "flow" if self.ears.on else "keyboard"
        wanted = (mic if mic is not None else os.environ.get("KRISHI_MIC", default_mic)).strip().lower()
        self.mic = "both" if wanted in ("both", "browser") else "flow" if wanted == "flow" else "keyboard"
        # The voice service router: the demo customers in customers/, each one JSON file, read once at start.
        # A file that cannot be read stops the server with its name and what is wrong with it.
        self.customers = customers if customers is not None else load_customers(os.path.join(ROOT, "customers"))
        self.router = Router(clock=self.dialogue._clock)

    def farm_label(self) -> Optional[str]:
        """The name of the owner's farm model, or None when there is none."""
        advisor = getattr(self.dialogue, "advisor", None)
        return advisor.label if advisor else None

    def prices(self) -> Dict[str, Any]:
        """Where mandi prices come from right now (see MandiBook.check)."""
        mandi = getattr(self.dialogue, "mandi", None)
        if mandi is None:
            return {"key_set": False, "live": [], "error": "", "says": "This server has no mandi price reports."}
        return mandi.check(self.dialogue._clock().astimezone(IST).date())

    def turn(self, body: Dict[str, Any]) -> Dict[str, Any]:
        kind = body.get("kind")
        if kind not in KINDS:
            raise ValueError("kind must be one of: " + ", ".join(KINDS))
        confidence = body.get("confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
            confidence = None
        session = self.sessions.get(body.get("session_id") if isinstance(body.get("session_id"), str) else None)
        reply = self.dialogue.turn(session, kind, text=str(body.get("text") or ""), confidence=confidence,
                                   source="typed" if body.get("source") == "typed" else "mic",
                                   choice=str(body.get("choice") or ""),
                                   simulated=body.get("simulated") is True,
                                   forecast_down=body.get("forecast_down") is True,
                                   new_question=body.get("new_question") is True,
                                   alone=body.get("alone") is True,
                                   place=body.get("place") if isinstance(body.get("place"), dict) else None)
        heard_by = body.get("heard_by")
        came = {"start": "start", "silence": "silence", "button": "button"}.get(kind, "typed")
        if kind == "utterance" and body.get("source") != "typed" and isinstance(reply.get("explain"), dict):
            # Who wrote the spoken words down. Words from a voice keyboard are spoken words: they are said back.
            came = heard_by if isinstance(heard_by, str) and heard_by in HEARD_BY else "browser"
            if body.get("simulated") is True:
                came = "stand_in"
            reply["explain"]["heard_by"] = HEARD_BY.get(came, HEARD_BY["browser"])
        if session.trace:
            session.trace[-1]["heard_by"] = came
        return reply

    def _customer(self, cid: Any, config: Any):
        """A customer other than Krishi Voice: a demo customer by id, or the one the setup page sends."""
        if cid == CUSTOM:
            if not isinstance(config, dict):
                raise ValueError("the customer of the setup page needs its config")
            return customer_from_config(config, "the setup page, in this browser", custom=True)
        if cid not in self.customers:
            raise ValueError("customer must be one of: " + ", ".join([CUSTOM] + sorted(self.customers)))
        return self.customers[cid]

    def route(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """One turn with a customer of the voice service router. The same session, test log and analysis page as
        Krishi Voice; the conversation state of the router comes and goes with the page ("keep")."""
        kind = body.get("kind")
        if kind not in KINDS:
            raise ValueError("kind must be one of: " + ", ".join(KINDS))
        try:
            customer = self._customer(body.get("customer"), body.get("config"))
        except ConfigError as exc:
            raise ValueError(str(exc)) from None
        confidence = body.get("confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
            confidence = None
        session = self.sessions.get(body.get("session_id") if isinstance(body.get("session_id"), str) else None)
        with session.lock:
            session.turns += 1
            reply = self.router.turn(customer, body.get("keep"), kind, text=str(body.get("text") or ""),
                                     source="typed" if body.get("source") == "typed" else "mic",
                                     confidence=confidence, choice=str(body.get("choice") or ""),
                                     session_id=session.id, turn_no=session.turns,
                                     simulated=body.get("simulated") is True,
                                     new_question=body.get("new_question") is True)
            reply["session_id"] = session.id
            came = {"start": "start", "silence": "silence", "button": "button"}.get(kind, "typed")
            if kind == "utterance" and body.get("source") != "typed":
                heard_by = body.get("heard_by")
                came = heard_by if isinstance(heard_by, str) and heard_by in HEARD_BY else "browser"
                if body.get("simulated") is True:
                    came = "stand_in"
                reply["explain"]["heard_by"] = HEARD_BY.get(came, HEARD_BY["browser"])
            self._log(session, reply, came)
        return reply

    def _log(self, session, reply: Dict[str, Any], came: str) -> None:
        """A turn of the router in the test log and on the analysis page, the same as a Krishi Voice turn."""
        x, card = reply["explain"], reply.get("card")
        when = self.dialogue._clock().astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")
        session.log.append({"n": x["turn"], "time": when, "input": x["input"], "heard": reply.get("heard") or "",
                            "confidence": x["confidence"], "state": reply["state"], "service": x["service"] or "",
                            "outcome": "%s: %s" % (x["customer"]["name"], x["outcome"]), "said": reply["say"]["en"],
                            "route": x["route"]["label"] if x["route"] else "",
                            "handed_on": ["%s: %s (%s)" % (e["fact"], e["value"], e["origin"])
                                          for e in x["evidence"] if e["handed_on"]], "steps": x["steps"]})
        del session.log[:-MAX_LOG_TURNS]
        session.trace.append({"at": time.time(), "time": when, "said": reply["say"]["en"], "explain": x,
                              "source_line": card["source"]["en"] if card else "", "rows": [], "heard_by": came})
        del session.trace[:-MAX_LOG_TURNS]

    def customer_check(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """The setup page's check of a config. Nothing is kept."""
        return check_config(body.get("config"))

    def customer_config(self, cid: Optional[str]) -> Optional[Dict[str, Any]]:
        """A demo customer's config as written, for the setup page to start from."""
        customer = self.customers.get(cid or "")
        return customer.raw if customer is not None else None

    def analysis(self, only: Optional[str]) -> Dict[str, Any]:
        """What the backend did in one conversation, turn by turn, for the page at /analysis.

        The same rule as the test log: one conversation, the one whose id is in the link. With LOG_PAGE=all
        and no id, the conversation that had the newest turn, so a second screen can follow the first.
        """
        session = self.sessions.find(only) if only else None
        scope = "one" if only else "none"
        if not only and self.log_all:
            busy = [s for s in self.sessions.all() if len(s.trace) > 1]
            session = max(busy, key=lambda s: s.trace[-1]["at"]) if busy else None
            scope = "newest"
        turns = []
        for t in (session.trace if session else []):
            x = t["explain"]
            reading, source, route = x.get("reading") or {}, x.get("source") or {}, x.get("route") or {}
            ranking = [{"name": r["name"], "total": r["total"], "words": [m["word"] for m in r["matched"]]}
                       for r in (x.get("ranking") or {}).get("rows", [])]
            turns.append({
                "n": x["turn"], "time": t["time"], "came": t["heard_by"] or "typed",
                "confidence": x["confidence"], "arrived": x["arrived"], "sentence": x["sentence"],
                "read": {"service": x["service"], "district": reading.get("district"), "crop": reading.get("crop"),
                         "yes_no": reading.get("yes_no"), "flags": reading.get("flags", [])},
                "ranking": ranking, "rule": route.get("rule", ""), "rule_label": route.get("label", ""),
                "state": x["state"], "outcome": x["outcome"], "waiting_for": x["waiting_for"],
                "said": t["said"], "source_kind": source.get("kind", ""), "source_how": source.get("how", ""),
                "source_name": source.get("name", ""), "source_line": t["source_line"], "rows": t["rows"],
                "evidence": x["evidence"], "steps": x["steps"], "record": x["record"], "server_ms": x["server_ms"]})
        # The opening of the page is turn 1 on the server. It is listed, so the numbers run on, but not counted.
        count = lambda test: sum(1 for t in turns if t["came"] != "start" and test(t))
        answered = lambda t: t["state"] == "ANSWER" and t["source_kind"] not in ("", "none")
        # Understood, and not answered on purpose: nothing was reported, or no service covers the topic.
        refused = lambda t: ((t["state"] == "ANSWER" and not answered(t))
                             or (t["state"] == "LISTEN" and t["rule"] in ("not_covered", "no_source")))
        for t in turns:
            t["kind"] = ("opening" if t["came"] == "start" else "said_back" if t["state"] == "CONFIRM"
                         else "asked" if t["state"] == "ASK" else "answered" if answered(t)
                         else "refused" if refused(t) else "not_understood")
        summary = {
            "turns": count(lambda t: True),
            "came": {key: count(lambda t, key=key: t["came"] == key)
                     for key in ("flow_api", "dictation", "browser", "stand_in", "typed", "button", "silence")},
            "said_back": count(lambda t: t["state"] == "CONFIRM"),
            "asked": count(lambda t: t["state"] == "ASK"),
            "answered": count(answered),
            "answered_by_kind": {kind: count(lambda t, kind=kind: answered(t) and t["source_kind"] == kind)
                                 for kind in ("live", "copy", "report", "file", "fixed", "seller", "model", "kb",
                                              "request")},
            "refused": count(lambda t: t["kind"] == "refused"),
            "not_understood": count(lambda t: t["kind"] == "not_understood"),
        }
        mandi = getattr(self.dialogue, "mandi", None)
        days = sorted({day for by_day in mandi.by.values() for day in by_day}) if mandi else []
        setup = {
            "version": __version__, "language_model": self.farm_label() or "none",
            "flow_api_key": self.ears.on, "voice_input": self.mic, "data_gov_in_key": bool(mandi and mandi.key),
            "mandi_files": list(mandi.files) if mandi else [], "mandi_newest": days[-1] if days else None,
            "mandi_pairs": len(mandi.by) if mandi else 0,
            "districts": len(cat.DISTRICTS), "crops": len(cat.CROPS), "services": len(cat.SERVICES),
            "source_kinds": SOURCE_KINDS, "came_in": dict(HEARD_BY, typed="typed into the box",
                                                          button="a button on the page", silence="nothing was heard",
                                                          start="the page was opened: the app greets and waits",
                                                          stand_in="a stand-in for the microphone (judge mode)"),
        }
        return {"scope": scope, "follow_newest": self.log_all, "session": session.id if session else None,
                "turns": turns, "summary": summary, "setup": setup}

    def listen(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """One recorded sentence -> words, through Wispr Flow. {"ok": False, "reason"} when it cannot be done."""
        if not self.ears.on:
            return {"ok": False, "reason": "off"}
        lang = body.get("lang")
        if lang not in CODES:
            raise ValueError("lang must be one of: " + ", ".join(CODES))
        try:
            wav = base64.b64decode(str(body.get("audio") or ""), validate=True)
        except (binascii.Error, ValueError):
            raise ValueError("audio must be base64") from None
        sid = body.get("session_id") if isinstance(body.get("session_id"), str) else None
        session = self.sessions.find(sid) if sid else None
        waiting_for = session.pending["type"] if session and session.pending else None
        if session and session.offer and not waiting_for:      # a seller's offer waits for a yes or a no
            waiting_for = "understood"
        if not waiting_for and body.get("showing") == "videos":  # videos on the screen: listen for commands
            waiting_for = "videos"
        try:
            one = os.environ.get("WISPR_FLOW_ONE_LANGUAGE", "").strip().lower() in ("1", "true", "yes")
            heard = self.ears.hear(wav, lang, waiting_for, asked=str(body.get("asked") or ""),
                                   conversation_id=sid or "", languages=None if one else languages_for(lang))
        except FlowError as exc:
            return {"ok": False, "reason": exc.reason}
        return dict(heard, ok=True, waiting_for=waiting_for)

    def near(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Sellers near a buyer, nearest first. The buyer's place is used for the distances and is not kept:
        it is written to no log, no conversation and no listing."""
        stall = getattr(self.dialogue, "stall", None)
        place = nearby.read_place(body)
        if stall is None or place is None:
            raise ValueError("lat and lon must be a place on the earth" if stall is not None
                             else "sellers nearby is switched off")
        text = str(body.get("text") or "").strip()[:100]
        items = nearby.find_items(text) if text else []
        item = items[0] if len(items) == 1 else None
        now = self.dialogue._clock()
        sellers = [nearby.seller_view(listing, metres) for listing, metres in stall.near(place, now, item)]
        km, hours = "%g" % nearby.NEAR_KM, nearby.LISTING_HOURS
        if sellers:
            none = None
        elif item:
            none = phrase("near_none_item", km=km, item=nearby.item_name(item))
        else:
            none = phrase("near_none", km=km, hours=hours)
        return {"ok": True, "time": nearby.clock_words(now)["en"], "km": nearby.NEAR_KM, "hours": hours,
                "lead": phrase("near_lead", km=km, hours=hours), "sellers": sellers, "none": none,
                "looked_for": nearby.item_name(item) if item else None, "gone": phrase("ask_gone"),
                "unknown": phrase("near_unknown") if text and not item else None}

    def ask(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """A buyer asks a seller to keep an item, with how much if the page sends it. The request waits for the
        seller's yes; the code is given only then. No name, no number. The buyer's place, if the page sends it,
        is used once to say roughly how far away the buyer is, and is not kept."""
        stall = getattr(self.dialogue, "stall", None)
        if stall is None:
            raise ValueError("sellers nearby is switched off")
        now = self.dialogue._clock()
        try:
            listing = next(x for x in stall.live(now) if x.id == str(body.get("listing") or ""))
            place = nearby.read_place(body)
            metres = nearby.metres_between(place, listing.place) if place else None
            amount, unit = nearby.read_amount(str(body.get("amount") or ""), listing.unit)
            ask = stall.ask(listing.id, str(body.get("how") or ""), now, metres, amount, unit)
        except (StopIteration, LookupError):
            return {"ok": False, "say": phrase("ask_gone")}
        return nearby.ask_for_buyer(ask, listing)

    def ask_status(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """For the buyer's page while it waits: has the seller said yes or no? The code is in the reply only
        once the seller has said yes."""
        stall = getattr(self.dialogue, "stall", None)
        if stall is None:
            raise ValueError("sellers nearby is switched off")
        try:
            ask, listing = stall.look(str(body.get("key") or ""), self.dialogue._clock())
        except LookupError:
            return {"ok": False, "say": phrase("ask_gone")}
        return nearby.ask_for_buyer(ask, listing)

    def ask_done(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """The buyer's page says what happened to a request: picked up, refused for quality, or nobody coming."""
        stall = getattr(self.dialogue, "stall", None)
        if stall is None:
            raise ValueError("sellers nearby is switched off")
        try:
            ask, listing = stall.settle(str(body.get("key") or ""), str(body.get("outcome") or ""),
                                        self.dialogue._clock())
        except LookupError:
            return {"ok": False, "say": phrase("ask_gone")}
        return {"ok": True, "outcome": ask.outcome, "say": phrase("ask_done_" + ask.outcome)}

    def stall(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """For the seller's own page: how many listings the conversation holds, and who has asked for them."""
        stall = getattr(self.dialogue, "stall", None)
        sid = body.get("session_id")
        if stall is None or not isinstance(sid, str) or not sid:
            raise ValueError("session_id is needed")
        now = self.dialogue._clock()
        return {"ok": True, "listings": len(stall.listings_of(sid, now)), "yes": phrase("yes"), "no": phrase("no"),
                "asks": [nearby.ask_for_seller(ask, listing) for ask, listing in stall.asks_of(sid, now)]}

    def read(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """How one sentence is read. Nothing is remembered and no conversation is touched."""
        reading = understand(str(body.get("text") or "").strip()[:500])
        ranked = reading.ranked()
        tie = len(ranked) > 1 and ranked[0][1] == ranked[1][1]
        return {"reading": reading_view(reading),
                "service": cat.SERVICES[ranked[0][0]]["name"]["en"] if ranked and not tie else None,
                "tie": tie}

    def ui(self) -> Dict[str, Any]:
        names = lambda table, key: table[key]["en"] if key else None
        said = lambda item: {lang: item[lang] for lang in CODES}
        return {"ui": UI, "helpline": cat.HELPLINE_NUMBER, "version": __version__,
                "flow": {"ears": self.ears.on}, "mic": self.mic, "flow_logo": flow_logo(),
                "video_commands": VIDEO_COMMANDS,
                "farm": {"on": bool(self.farm_label()), "model": self.farm_label()},
                "stall": {"on": getattr(self.dialogue, "stall", None) is not None, "km": nearby.NEAR_KM,
                          "hours": nearby.LISTING_HOURS,
                          "lead": phrase("near_lead", km="%g" % nearby.NEAR_KM, hours=nearby.LISTING_HOURS)},
                "languages": [dict(LANGUAGES[code], code=code) for code in CODES], "default_language": DEFAULT,
                "services": [{"id": k, "name": v["name"], "mode": v["mode"]} for k, v in cat.SERVICES.items()],
                "try": [dict(said(t), id=t["id"], shows=t["shows"]) for t in TRY],
                "five": [dict(said(f), id=f["id"], service=cat.SERVICES[f["service"]]["name"]["en"],
                              district=names(cat.DISTRICTS, f["district"]), crop=names(cat.CROPS, f["crop"]))
                         for f in FIVE],
                # The voice service router: Krishi Voice first, then the demo customers of customers/.
                "customers": [{"id": KRISHI, "name": UI["title"], "kind": UI["pf_krishi_kind"], "made_up": False,
                               "origin": "krishi_voice/dialogue.py, with live sources"}]
                             + [c.summary() for c in self.customers.values()]}

    def log_page(self, only: Optional[str]) -> str:
        e = html.escape
        rows = []
        if only or self.log_all:
            for s in self.sessions.all():
                if only and s.id != only:
                    continue
                for t in s.log:
                    conf = "" if t["confidence"] is None else "%.2f" % t["confidence"]
                    cells = [s.id, t["n"], t["time"], t["input"], t["heard"], conf, t["state"], t["service"],
                             t["outcome"], t.get("route", ""), t["said"]]
                    handed = "".join("<li>%s</li>" % e(str(item)) for item in t.get("handed_on", []))
                    steps = "".join("<li>%s</li>" % e(str(step)) for step in t.get("steps", []))
                    rows.append("<tr>" + "".join("<td>%s</td>" % e(str(c)) for c in cells)
                                + "<td><ul>%s</ul></td><td><ol>%s</ol></td></tr>" % (handed, steps))
        head = ["Conversation", "Turn", "Time (IST)", "Input", "Text heard", "Confidence", "State", "Service chosen",
                "What happened", "Routing rule", "What the app said (English)", "Taken from earlier turns",
                "How it decided"]
        if only:
            scope = "The turns of one conversation, the one this link was opened from."
        elif self.log_all:
            scope = "Every turn this server has handled since it started, for every conversation."
        else:
            scope = ("This page shows one conversation at a time. Open it from the Test log link at the foot of "
                     "the app, which carries the id of your conversation. (The owner can list every conversation "
                     "by starting the app with LOG_PAGE=all.)")
        empty = "No turns yet." if (only or self.log_all) else "No conversation chosen."
        return ("<!doctype html><html lang='en'><meta charset='utf-8'><title>Test log | Krishi Voice</title>"
                "<meta name='viewport' content='width=device-width, initial-scale=1'>"
                "<link rel='icon' href='/static/icon.svg'>"
                "<link rel='stylesheet' href='/static/style.css'><body class='log'><h1>Test log</h1>"
                "<p>" + scope + " Held in memory only; restarting the app clears it. Confidence is empty when the "
                "browser gave none, or when the turn was typed or tapped. No language model is used: every step in "
                "the last column is a rule in <code>krishi_voice/dialogue.py</code>.</p>"
                "<p><a href='/'>Back to the app</a></p><div class='scroll'><table><thead><tr>"
                + "".join("<th>%s</th>" % h for h in head) + "</tr></thead><tbody>"
                + ("".join(rows) or "<tr><td colspan='%d'>%s</td></tr>" % (len(head), empty))
                + "</tbody></table></div></body></html>")


def make_handler(app: App):
    class Handler(BaseHTTPRequestHandler):
        server_version = "KrishiVoice/" + __version__

        def log_message(self, fmt: str, *args: Any) -> None:      # keep the terminal quiet
            pass

        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status: int, data: Dict[str, Any]) -> None:
            self._send(status, json.dumps(data, ensure_ascii=False).encode("utf-8"),
                       "application/json; charset=utf-8")

        def do_GET(self) -> None:
            url = urlparse(self.path)
            if url.path in ("/", "/index.html"):
                return self._file("index.html")
            if url.path in ("/check", "/check.html"):
                return self._file("check.html")
            if url.path == "/favicon.ico":
                return self._file("icon.svg")
            if url.path == "/manifest.webmanifest":       # what a phone reads to put the page on its home screen
                return self._file("manifest.webmanifest")
            if url.path.startswith("/static/"):
                return self._file(url.path[len("/static/"):])
            if url.path == "/api/health":
                return self._json(200, {"ok": True, "version": __version__})
            if url.path == "/api/prices":
                return self._json(200, app.prices())
            if url.path == "/api/ui":
                return self._json(200, app.ui())
            if url.path in ("/analysis", "/analysis.html"):
                return self._file("analysis.html")
            if url.path in ("/near", "/near.html"):       # the buyer's page: sellers near me
                return self._file("near.html")
            if url.path == "/api/analysis":
                only = (parse_qs(url.query).get("session") or [None])[0]
                return self._json(200, app.analysis(only))
            if url.path in ("/setup", "/setup.html"):       # a new customer of the voice service router
                return self._file("setup.html")
            if url.path == "/api/customer":
                config = app.customer_config((parse_qs(url.query).get("id") or [None])[0])
                return self._json(200, config) if config is not None else self._json(404, {"error": "no such customer"})
            if url.path == "/log":
                only = (parse_qs(url.query).get("session") or [None])[0]
                return self._send(200, app.log_page(only).encode("utf-8"), TYPES[".html"])
            self._json(404, {"error": "not found"})

        do_HEAD = do_GET

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            posts = {"/api/turn": app.turn, "/api/read": app.read, "/api/listen": app.listen, "/api/near": app.near,
                     "/api/ask": app.ask, "/api/ask/done": app.ask_done, "/api/ask/status": app.ask_status,
                     "/api/stall": app.stall, "/api/route": app.route, "/api/customer/check": app.customer_check}
            if path not in posts:
                return self._json(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = -1
            limit = MAX_SOUND_BODY if path == "/api/listen" else MAX_CONFIG_BODY if path in CONFIG_PATHS else MAX_BODY
            if length < 0 or length > limit:
                left = length if 0 < length <= 4 * MAX_SOUND_BODY else 0
                while left > 0:                          # take what is being sent, so the refusal can be read
                    chunk = self.rfile.read(min(left, 64 * 1024))
                    if not chunk:
                        break
                    left -= len(chunk)
                return self._json(413, {"error": "request too large"})
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
                if not isinstance(body, dict):
                    raise ValueError("the request must be a JSON object")
                reply = posts[path](body)
            except (ValueError, UnicodeDecodeError) as exc:
                return self._json(400, {"error": str(exc)})
            self._json(200, reply)

        def _file(self, name: str) -> None:
            path = os.path.realpath(os.path.join(STATIC, name))
            ext = os.path.splitext(path)[1]
            if not path.startswith(os.path.realpath(STATIC) + os.sep) or ext not in TYPES or not os.path.isfile(path):
                return self._json(404, {"error": "not found"})
            with open(path, "rb") as f:
                self._send(200, f.read(), TYPES[ext])

    return Handler


def make_server(host: str = "127.0.0.1", port: int = 8000, app: Optional[App] = None) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), make_handler(app or App()))
    server.daemon_threads = True
    return server
