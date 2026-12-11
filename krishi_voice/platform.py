"""The voice service router: one voice engine, many customers.

Krishi Voice is the first customer. It has its own conversation (dialogue.py) and its own live sources: the rain
forecast, mandi prices, sellers nearby. Every other customer is set up with a config, not with code:

  services    what the customer's helpline does, and the words that point to each, in Kannada, Hindi, Tamil or
              English, or any mix of them
  knowledge   the customer's own knowledge base: articles, each under one service, with the words that point to
              it and the answer to read out
  workflows   requests taken by voice after an answer: a field visit, a complaint, a payment query. Each asks its
              questions one at a time, says the whole request back, and sends it only after a yes
  try         a few questions to test it with, and where each should go

A config is a JSON file in customers/ (the five demo customers), or the one filled in on the setup page at /setup,
which the page keeps in the browser and sends with each turn. The same rules read every sentence:

  nothing heard                     -> "I could not hear you"; after two misses, the services as buttons
  a script the app does not read    -> "I work in Kannada, Hindi, Tamil and English for now"
  one target is clear               -> by voice: said back, and answered after a yes. Typed: answered at once
  two targets fit equally           -> "Is this about A or B?", with a button for each
  only a weak hint                  -> "Is this about A? Say yes or no."
  nothing fits                      -> "I am not sure what this is about, so I will not guess", with the services
                                       as buttons
  an answer with a request after it -> "Shall I book a field visit?" A yes starts the request

A target is a service, or an article of the knowledge base. Each of a service's words counts 2 points and each of
its hints 1. Each of an article's words counts 2 and each of its context words 1, and an article needs one of its
own words: context words alone (a crop name, "leaves") never choose it. When an article and its own service have
the same points, the article is chosen, because it is the more exact answer. Nothing is generated: every answer is
the customer's own text, and the card names where it came from.

The conversation state is small and travels with the page ("keep"): what the app waits for, the request being
filled in, and how many turns in a row got nowhere. So any copy of the server can take the next turn, and the
server keeps nothing of a customer's config between turns.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import time
import unicodedata
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from .dialogue import SOURCE_KINDS, YES_NO, time_words
from .languages import CODES, Line
# The router's own matching, one rule per script (see router.py). The voice service router reads a customer's
# words with exactly the rules Krishi Voice uses for its own lists.
from .router import _Sentence, _hit, _kannada_hit, _other_script, _scripts, _south_hit, _tamil_hit, yes_or_no
from .strings import join, phrase
from .weather import IST

KRISHI = "krishi"                 # the first customer: Krishi Voice, with its own conversation in dialogue.py
CUSTOM = "custom"                 # the customer filled in on the setup page, sent with each turn
STRONG, WEAK = 2, 1               # points for a word, and for a hint or a context word
CLEAR = 2                         # the points a target needs before the app answers without asking first
LOW_CONFIDENCE = 0.5              # below this, from the microphone: ask once to say it again slowly
MISSES_BEFORE_BUTTONS = 2

MAX_CONFIG_BYTES = 60 * 1024      # a customer's config, as JSON
MAX_TEXT = 1500                   # characters in one line of a config
MAX_WORDS = 150                   # words in one list, all languages together
MAX_WORD = 40                     # characters in one word or phrase
MAX_SERVICES = 20
MAX_ARTICLES = 150
MAX_FLOWS = 10
MAX_ASKS = 6
MAX_TRY = 12
MAX_VALUE = 80                    # characters kept of one detail of a request
MAX_HEARD = 500

_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")
_PREFIX = re.compile(r"^[A-Z0-9]{1,6}$")
_BLANK = re.compile(r"\{([A-Za-z0-9_]+)\}")
_LATIN = re.compile(r"[a-z0-9]+")
_JOINERS = ("‌", "‍")
_HELPLINE = re.compile(r"^[0-9+][0-9 -]{2,19}$")

# A request being filled in is dropped when the caller says one of these.
CANCEL_WORDS = ("cancel", "stop", "leave it", "forget it", "ರದ್ದು", "ಬೇಡ", "रद्द", "रहने दो", "रहने दीजिए",
                "ரத்து", "வேண்டாம்", "రద్దు", "వద్దు", "റദ്ദ", "വേണ്ട", "नको", "राहू द्या")

# The routing rules, in the words of the judge panel.
ROUTES = {
    "article": "Knowledge base: the words of this sentence point to one article of the customer's knowledge base.",
    "clear": "Clear match: the words of this sentence point to one service.",
    "tie": "Two fit equally well, so the app asked which.",
    "weak": "Only a weak hint, so the app asked before answering.",
    "none": "Nothing fits, so the app did not guess.",
    "yes": "Chosen by the caller's yes to what the app said back.",
    "picked": "Chosen by the caller, between the two the app offered.",
    "tap": "Chosen by a tap on a service button.",
    "request": "A request, filled in by voice and sent after the caller's yes.",
}
WAITING = {
    "understood": "a yes or a no (did the app understand the question)",
    "service_yes_no": "a yes or a no (is it about this service)",
    "choose": "a choice between two",
    "offer": "a yes or a no (shall the app take a request)",
    "slot": "a detail of the request",
    "send": "a yes or a no (shall the app send the request)",
}


class ConfigError(ValueError):
    """A config that cannot be used, with what is wrong in plain words."""


# ------------------------------------------------------------------------------------------ a customer
@dataclass
class Target:
    """What a sentence can be routed to: a service, or an article of the knowledge base."""
    kind: str                      # "service" or "article"
    id: str
    service: str                   # the service it belongs to (its own id, for a service)
    name: Line                     # the service's name, or the article's title
    about: Line                    # what the caller asked, for "I understood this: ..."
    words: List[str]               # STRONG points each
    hints: List[str]               # WEAK points each (an article's context words)
    answer: Line
    source: Line
    then: Optional[str] = None     # the request offered after the answer
    auto: bool = False             # the help desk the app makes for articles that name no service

    @property
    def ref(self) -> str:
        return "%s:%s" % (self.kind, self.id)


@dataclass
class Ask:
    id: str
    ask: Line
    label: Line


@dataclass
class Flow:
    """A request taken by voice: its questions, the line that says it back, and the line that confirms it."""
    id: str
    name: Line
    offer: Line
    asks: List[Ask]
    check: Optional[Line]
    done: Optional[Line]
    prefix: str


@dataclass
class Customer:
    id: str
    name: Line
    kind: Line
    greeting: Line
    made_up: bool
    origin: str                    # where the config came from: "customers/chiguru.json", or the setup page
    services: Dict[str, Target]
    articles: Dict[str, Target]
    flows: Dict[str, Flow]
    tries: List[Dict[str, Any]]
    language: Optional[str] = None  # the one language its text is written in, when there is one
    helpline: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None   # the config as written, for the setup page's "start from" buttons
    order: int = 99                         # where it stands in the row of customers on the page

    def targets(self) -> List[Target]:
        return list(self.services.values()) + list(self.articles.values())

    def find(self, ref: Any) -> Optional[Target]:
        kind, _, key = str(ref).partition(":")
        table = self.services if kind == "service" else self.articles if kind == "article" else {}
        return table.get(key)

    def summary(self) -> Dict[str, Any]:
        """What the page needs to show the customer: names, services, the test sentences."""
        return {"id": self.id, "name": self.name, "kind": self.kind, "made_up": self.made_up, "origin": self.origin,
                "language": self.language,
                "services": [{"id": "service:" + key, "name": t.name} for key, t in self.services.items()],
                "articles": len(self.articles), "workflows": [f.name for f in self.flows.values()],
                "try": self.tries}


# ------------------------------------------------------------------------------------------ reading a config
def _text(value: Any, where: str, required: bool = True) -> Optional[Line]:
    """A line of a config: text in every language, or one text for all of them. A language left out takes the
    English text, or the first one given."""
    given: Dict[str, str] = {}
    if isinstance(value, str):
        if value.strip():
            given = {lang: value.strip() for lang in CODES}
    elif isinstance(value, dict):
        for lang in CODES:
            text = value.get(lang)
            if text is not None and not isinstance(text, str):
                raise ConfigError("%s: the %s text must be text" % (where, lang))
            if text and text.strip():
                given[lang] = text.strip()
    elif value is not None:
        raise ConfigError("%s must be text, or text in each language" % where)
    if not given:
        if required:
            raise ConfigError("%s is missing" % where)
        return None
    first = given.get("en") or next(given[lang] for lang in CODES if lang in given)
    line = {lang: unicodedata.normalize("NFC", given.get(lang, first)) for lang in CODES}
    for text in line.values():
        if len(text) > MAX_TEXT:
            raise ConfigError("%s is longer than %d characters" % (where, MAX_TEXT))
    return line


def _key(word: str) -> Optional[str]:
    """A word as it is looked for: Latin letters lower case and as whole words, other scripts as written, without
    the invisible joining marks. None for a word with no letters in it."""
    word = unicodedata.normalize("NFC", " ".join(str(word).split()))
    for joiner in _JOINERS:
        word = word.replace(joiner, "")
    if not _scripts(word):
        return None
    if _scripts(word) == frozenset({"latin"}):
        word = " ".join(_LATIN.findall(word.lower()))
    return word.strip() or None


def _words(value: Any, where: str) -> List[str]:
    """A list of words: a list, words separated by commas, or either of these per language."""
    if value is None:
        return []
    parts: List[Any] = []
    for chunk in (value.values() if isinstance(value, dict) else [value]):
        if isinstance(chunk, str):
            parts += chunk.split(",")
        elif isinstance(chunk, list):
            parts += chunk
        elif chunk is not None:
            raise ConfigError("%s must be a list of words, or words separated by commas" % where)
    out: List[str] = []
    for part in parts:
        if not isinstance(part, str):
            raise ConfigError("%s must hold words, not %s" % (where, type(part).__name__))
        word = _key(part)
        if not word:
            continue
        if len(word) > MAX_WORD:
            raise ConfigError("%s: \"%s...\" is longer than %d characters" % (where, word[:20], MAX_WORD))
        if word not in out:
            out.append(word)
    if len(out) > MAX_WORDS:
        raise ConfigError("%s has more than %d words" % (where, MAX_WORDS))
    return out


def _id(value: Any, fallback: str, where: str, taken: Dict[str, Any]) -> str:
    key = value if isinstance(value, str) and value else fallback
    if not _ID.match(key):
        raise ConfigError("%s: the id \"%s\" may hold only small letters, digits, - and _" % (where, key))
    if key in taken:
        raise ConfigError("%s: the id \"%s\" is used twice" % (where, key))
    return key


def _slug(line: Line, fallback: str) -> str:
    words = _LATIN.findall(line["en"].lower())
    return ("-".join(words)[:30].strip("-") or fallback) if words else fallback


def _list(raw: Dict[str, Any], key: str, limit: int) -> List[Any]:
    items = raw.get(key)
    if items is None:
        return []
    if not isinstance(items, list):
        raise ConfigError("%s must be a list" % key)
    if len(items) > limit:
        raise ConfigError("%s has more than %d entries" % (key, limit))
    return items


def _asked(title: Line) -> Line:
    """A question as the app says it back: "you asked, when is the milk payment made"."""
    def one(text: str, lang: str) -> str:
        text = text.rstrip(" ?？")
        if lang == "en" and len(text) > 1 and text[0].isupper() and text[1].islower():
            text = text[0].lower() + text[1:]
        return text
    return phrase("pf_asked", question={lang: one(title[lang], lang) for lang in CODES})


def _fill(line: Line, values: Dict[str, str]) -> Line:
    """Put the details of a request into a line: {village} -> the village the caller said. Unknown blanks stay."""
    return {lang: _BLANK.sub(lambda m: values.get(m.group(1), m.group(0)), line[lang]) for lang in CODES}


def customer_from_config(raw: Any, origin: str, custom: bool = False) -> Customer:
    """Read a customer's config. Raises ConfigError, with what is wrong, for one that cannot be used."""
    if not isinstance(raw, dict):
        raise ConfigError("The config must be a JSON object.")
    size = len(json.dumps(raw, ensure_ascii=False).encode("utf-8"))
    if size > MAX_CONFIG_BYTES:
        raise ConfigError("The config is %d KB; the most is %d KB." % (size // 1024, MAX_CONFIG_BYTES // 1024))
    cid = CUSTOM if custom else raw.get("id")
    if not isinstance(cid, str) or not _ID.match(cid) or cid == KRISHI:
        raise ConfigError("id must be small letters, digits, - and _ (and not \"%s\")" % KRISHI)
    name = _text(raw.get("name"), "name")
    kind = _text(raw.get("kind"), "kind", required=False) or phrase("pf_kind")
    greeting = _text(raw.get("greeting"), "greeting", required=False) or phrase("pf_greeting", name=name)
    language = raw.get("language")
    if language is not None and language not in CODES:
        raise ConfigError("language must be one of: " + ", ".join(CODES))
    helpline = raw.get("helpline")
    if helpline is not None and (not isinstance(helpline, str) or not _HELPLINE.match(helpline.strip())):
        raise ConfigError("helpline must be a phone number")

    flows: Dict[str, Flow] = {}
    for n, item in enumerate(_list(raw, "workflows", MAX_FLOWS), 1):
        where = "workflow %d" % n
        if not isinstance(item, dict):
            raise ConfigError(where + " must be an object")
        fname = _text(item.get("name"), where + ", name")
        fid = _id(item.get("id"), _slug(fname, "w%d" % n), where, flows)
        asks: List[Ask] = []
        raw_asks = item.get("asks")
        if not isinstance(raw_asks, list) or not raw_asks or len(raw_asks) > MAX_ASKS:
            raise ConfigError("%s needs from 1 to %d questions to ask (asks)" % (where, MAX_ASKS))
        for m, ask in enumerate(raw_asks, 1):
            if isinstance(ask, (str, dict)) and not (isinstance(ask, dict) and "ask" in ask):
                ask = {"ask": ask}
            if not isinstance(ask, dict):
                raise ConfigError("%s, question %d must be an object" % (where, m))
            line = _text(ask.get("ask"), "%s, question %d" % (where, m))
            aid = _id(ask.get("id"), "q%d" % m, "%s, question %d" % (where, m), {a.id: a for a in asks})
            label = _text(ask.get("label"), "%s, question %d, label" % (where, m), required=False) or \
                {lang: line[lang].rstrip(" ?？।") for lang in CODES}
            asks.append(Ask(aid, line, label))
        known = {a.id for a in asks} | {"ref"}
        check = _text(item.get("check"), where + ", check", required=False)
        done = _text(item.get("done"), where + ", done", required=False)
        for label, line in (("check", check), ("done", done)):
            for blank in (_BLANK.findall(" ".join(line.values())) if line else []):
                if blank not in known:
                    raise ConfigError("%s, %s: {%s} is not one of its questions (%s)"
                                      % (where, label, blank, ", ".join(sorted(known))))
        initials = "".join(w[0] for w in re.findall("[A-Za-z0-9]+", name["en"])).upper()[:3]
        prefix = item.get("prefix") or initials or "REQ"
        if not isinstance(prefix, str) or not _PREFIX.match(prefix):
            raise ConfigError("%s: prefix must be 1 to 6 capital letters or digits" % where)
        offer = _text(item.get("offer"), where + ", offer", required=False) or phrase("pf_offer", request=fname)
        flows[fid] = Flow(fid, fname, offer, asks, check, done, prefix)

    def then_of(item: Dict[str, Any], where: str, inherited: Optional[str]) -> Optional[str]:
        then = item["then"] if "then" in item else inherited
        if then is not None and then not in flows:
            raise ConfigError("%s: then \"%s\" is not one of the workflows" % (where, then))
        return then

    services: Dict[str, Target] = {}
    for n, item in enumerate(_list(raw, "services", MAX_SERVICES), 1):
        where = "service %d" % n
        if not isinstance(item, dict):
            raise ConfigError(where + " must be an object")
        sname = _text(item.get("name"), where + ", name")
        sid = _id(item.get("id"), _slug(sname, "s%d" % n), where, services)
        where = "service \"%s\"" % sid
        source = _text(item.get("source"), where + ", source", required=False) or \
            {lang: "%s: %s" % (name[lang], sname[lang]) for lang in CODES}
        services[sid] = Target(
            "service", sid, sid, sname,
            _text(item.get("about"), where + ", about", required=False) or phrase("pf_about", topic=sname),
            _words(item.get("words"), where + ", words"), _words(item.get("hints"), where + ", hints"),
            _text(item.get("answer"), where + ", answer"), source, then_of(item, where, None))

    articles: Dict[str, Target] = {}
    raw_articles = _list(raw, "knowledge", MAX_ARTICLES)
    if not services and not raw_articles:
        raise ConfigError("A customer needs at least one service or one article of its knowledge base.")
    loose = [a for a in raw_articles if isinstance(a, dict) and not a.get("service")]
    general = None
    if loose:
        # Articles that name no service (questions and answers pasted on the setup page) go under a help desk named
        # after the customer. Its own answer names what it can answer.
        general = next(key for key in ("general", "general-desk", "general-help") if key not in services)
        titles = [_text(a.get("title"), "article") for a in loose if a.get("title")]
        topics = {lang: ", ".join(t[lang].rstrip(" ?？") for t in titles[:5]) for lang in CODES}
        desk = phrase("pf_help_desk", name=name)
        services[general] = Target("service", general, general, desk, phrase("pf_about", topic=desk), [], [],
                                   phrase("pf_topics", topics=topics), desk, auto=True)
    for n, item in enumerate(raw_articles, 1):
        where = "article %d" % n
        if not isinstance(item, dict):
            raise ConfigError(where + " must be an object")
        title = _text(item.get("title"), where + ", title")
        aid = _id(item.get("id"), _slug(title, "a%d" % n), where, articles)
        where = "article \"%s\"" % aid
        sid = item.get("service") or general
        if sid not in services:
            raise ConfigError("%s: service \"%s\" is not one of the services (%s)"
                              % (where, sid, ", ".join(services)))
        source = _text(item.get("source"), where + ", source", required=False) or \
            phrase("pf_source_kb", customer=name, title=title)
        about = _text(item.get("about"), where + ", about", required=False)
        if about is None:                         # a pasted question is said back as the question it is
            asked = any(t.rstrip().endswith(("?", "？")) for t in title.values())
            about = _asked(title) if asked else phrase("pf_about", topic=title)
        articles[aid] = Target(
            "article", aid, sid, title, about,
            _words(item.get("words"), where + ", words"), _words(item.get("also"), where + ", also"),
            _text(item.get("answer"), where + ", answer"), source, then_of(item, where, services[sid].then))

    order = raw.get("order", 99)
    if not isinstance(order, int) or isinstance(order, bool):
        raise ConfigError("order must be a whole number")
    customer = Customer(cid, name, kind, greeting, raw.get("made_up") is True, origin, services, articles, flows,
                        [], language, helpline.strip() if isinstance(helpline, str) else None, order=order)
    for n, item in enumerate(_list(raw, "try", MAX_TRY), 1):
        if isinstance(item, (str, dict)) and not (isinstance(item, dict) and "say" in item):
            item = {"say": item}
        if not isinstance(item, dict):
            raise ConfigError("try %d must be text, or an object with say" % n)
        say = _text(item.get("say"), "try %d" % n)
        goes = item.get("goes_to")
        target = customer.find(goes) if goes is not None else None
        if goes is not None and target is None:
            raise ConfigError("try %d: goes_to \"%s\" is not a service or an article (service:<id>, article:<id>)"
                              % (n, goes))
        shows = ""
        if target is not None:
            shows = ("Knowledge base: " if target.kind == "article" else "Service: ") + target.name["en"]
            if target.then:
                shows += ", then the request " + flows[target.then].name["en"]
        customer.tries.append(dict(say, id="try%d" % n, shows=shows or "A question to test with",
                                   goes_to=target.ref if target else None))
    return customer


def load_customers(folder: str) -> Dict[str, Customer]:
    """The customers in a folder: one JSON file each. A file that cannot be read stops the server with its name."""
    found: Dict[str, Customer] = {}
    if not os.path.isdir(folder):
        return found
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8") as f:
            try:
                raw = json.load(f)
            except ValueError as exc:
                raise ConfigError("%s: not valid JSON (%s)" % (name, exc)) from None
        try:
            customer = customer_from_config(raw, "customers/" + name)
        except ConfigError as exc:
            raise ConfigError("%s: %s" % (name, exc)) from None
        if customer.id in found:
            raise ConfigError("%s: the id \"%s\" is used by another file" % (name, customer.id))
        customer.raw = raw
        found[customer.id] = customer
    return dict(sorted(found.items(), key=lambda kv: (kv[1].order, kv[0])))


# ------------------------------------------------------------------------------------------ reading a sentence
class _Said:
    """One sentence, laid out for matching: the router's own layouts, with the joining marks taken out."""

    def __init__(self, text: str) -> None:
        self.s = _Sentence(text)
        plain = self.s.text
        for joiner in _JOINERS:
            plain = plain.replace(joiner, "")
        self.kannada = plain


def _found(word: str, said: _Said) -> bool:
    """Is this word in the sentence? Kannada and Tamil words match at the start of a word (endings may follow);
    Hindi words whole, with the plural and oblique forms of a noun; Latin letters as whole words."""
    scripts = _scripts(word)
    if len(scripts) > 1:
        return _hit(word, said.s)
    if "kannada" in scripts:
        return _kannada_hit(word, said.kannada, word_start=True)
    if "tamil" in scripts:
        return _tamil_hit(word, said.s.tamil, word_start=True)
    if "telugu" in scripts:
        return _south_hit(word, said.s.telugu, "telugu", word_start=True)
    if "malayalam" in scripts:
        return _south_hit(word, said.s.malayalam, "malayalam", word_start=True)
    return _hit(word, said.s)


@dataclass
class Row:
    """One target's points for one sentence."""
    target: Target
    score: int
    matched: List[Tuple[str, int]]
    why: str = ""


def rank(customer: Customer, text: str) -> List[Row]:
    """Every target of the customer, best first. Equal points: an article before a service, then config order."""
    said = _Said(text)
    order = {t.ref: i for i, t in enumerate(customer.targets())}
    rows = []
    for t in customer.targets():
        matched = [(w, STRONG) for w in t.words if _found(w, said)] + [(w, WEAK) for w in t.hints if _found(w, said)]
        score = sum(points for _, points in matched)
        why = ""
        if t.kind == "article" and matched and not any(points == STRONG for _, points in matched):
            score, why = 0, "context words only: an article needs one of its own words"
        rows.append(Row(t, score, matched, why))
    rows.sort(key=lambda r: (-r.score, 0 if r.target.kind == "article" else 1, order[r.target.ref]))
    return rows


def decide(rows: List[Row]) -> Tuple[str, List[Row]]:
    """("clear", [row]), ("tie", [a, b]), ("weak", [row]) or ("none", []), from the rows of rank()."""
    if not rows or rows[0].score <= 0:
        return "none", []
    top = rows[0].score
    tied = [r for r in rows if r.score == top]
    groups: Dict[str, List[Row]] = {}
    for r in tied:
        groups.setdefault(r.target.service, []).append(r)

    def best(group: List[Row]) -> Tuple[Optional[Row], List[Row]]:
        """The one row a service's group stands for, or None and the two articles to ask between."""
        arts = [r for r in group if r.target.kind == "article"]
        own = [r for r in group if r.target.kind == "service"]
        if len(arts) == 1:
            return arts[0], []
        if len(arts) == 2 and own:
            return None, arts                    # two articles of the same service: ask which
        return (own[0] if own else arts[0]), []

    if len(groups) == 1:
        row, two = best(tied)
        if row is None:
            return "tie", two
        return ("clear" if top >= CLEAR else "weak"), [row]
    first, second = list(groups.values())[:2]
    return "tie", [best(first)[0] or first[0], best(second)[0] or second[0]]


# ------------------------------------------------------------------------------------------ one turn
def fresh(customer: Customer) -> Dict[str, Any]:
    return {"customer": customer.id, "pending": None, "misses": 0, "slow": False, "requests": 0}


def _clean_text(value: Any, limit: int) -> Optional[str]:
    return " ".join(value.split())[:limit] if isinstance(value, str) else None


def restore(keep: Any, customer: Customer) -> Dict[str, Any]:
    """The conversation state the page sent back, checked against the customer. Anything that does not fit is
    dropped, so a page can never make the app wait for something the customer does not have."""
    state = fresh(customer)
    if not isinstance(keep, dict) or keep.get("customer") != customer.id:
        return state
    for key, top in (("misses", 10), ("requests", 999)):
        value = keep.get(key)
        if isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= top:
            state[key] = value
    state["slow"] = keep.get("slow") is True
    p = keep.get("pending")
    if not isinstance(p, dict) or p.get("type") not in WAITING:
        return state
    clean: Dict[str, Any] = {"type": p["type"], "heard": _clean_text(p.get("heard"), MAX_HEARD) or ""}
    words = p.get("words")
    clean["words"] = [w[:MAX_WORD] for w in words[:8] if isinstance(w, str)] if isinstance(words, list) else []
    if p["type"] in ("understood", "service_yes_no"):
        if customer.find(p.get("target")) is None:
            return state
        clean["target"] = p["target"]
        clean["rule"] = p.get("rule") if p.get("rule") in ROUTES else "clear"
    elif p["type"] == "choose":
        choices = p.get("choices")
        if not isinstance(choices, list) or len(choices) != 2 or any(customer.find(c) is None for c in choices):
            return state
        clean["choices"] = list(choices)
    else:
        flow = customer.flows.get(p.get("flow"))
        if flow is None:
            return state
        clean["flow"] = flow.id
        if p["type"] in ("slot", "send"):
            values: Dict[str, List[Any]] = {}
            raw_values = p.get("values") if isinstance(p.get("values"), dict) else {}
            for ask in flow.asks:
                item = raw_values.get(ask.id)
                if (isinstance(item, list) and len(item) == 2 and isinstance(item[0], str)
                        and isinstance(item[1], int) and not isinstance(item[1], bool)):
                    values[ask.id] = [_clean_text(item[0], MAX_VALUE), item[1]]
            at = p.get("at")
            if p["type"] == "slot":
                if not isinstance(at, int) or isinstance(at, bool) or not 0 <= at < len(flow.asks):
                    return state
                if any(ask.id not in values for ask in flow.asks[:at]):
                    return state
                clean["at"] = at
            elif any(ask.id not in values for ask in flow.asks):
                return state
            clean["values"] = values
    state["pending"] = clean
    return state


def _names(lines: List[Line]) -> Line:
    return {lang: ", ".join(line[lang] for line in lines) for lang in CODES}


class _Turn:
    """What one turn has found and decided, for the reply and for the judge panel."""

    def __init__(self, customer: Customer, state: Dict[str, Any], now: dt.datetime, kind: str, source: str,
                 confidence: Optional[float], session_id: str, turn_no: int, simulated: bool) -> None:
        self.c, self.state, self.now = customer, state, now
        self.kind, self.source, self.confidence = kind, source, confidence
        self.session_id, self.turn_no = session_id, turn_no
        self.input = (source if kind == "utterance" else kind) + (" (simulated)" if simulated else "")
        self.raw = ""
        self.steps: List[str] = []
        self.reading: Optional[Dict[str, Any]] = None
        self.ranking: Optional[Dict[str, Any]] = None
        self.route: Optional[Dict[str, Any]] = None
        self.src: Optional[Dict[str, Any]] = None
        self.evidence: List[Dict[str, Any]] = []
        self.started = time.perf_counter()

    def note(self, step: str) -> None:
        self.steps.append(step)

    def routed(self, rule: str, service: Optional[Target] = None) -> None:
        self.route = {"rule": rule, "label": ROUTES[rule], "service": service.name["en"] if service else None,
                      "turn": self.turn_no}

    def read(self, text: str, rows: List[Row]) -> None:
        """Keep the reading of a sentence and its ranking, as the judge panel shows them."""
        label = lambda t: t.name["en"] if t.kind == "service" else "Article: " + t.name["en"]
        scored = [r for r in rows if r.score > 0 or r.matched]
        self.reading = {"text": text, "words": len(text.split()),
                        "services": [{"key": r.target.ref, "name": label(r.target), "score": r.score,
                                      "words": [{"word": w, "weight": p} for w, p in r.matched]}
                                     for r in scored if r.score > 0],
                        "district": None, "district_choices": [], "crop": None, "yes_no": yes_or_no(text),
                        "flags": []}
        shown = [r for r in rows if r.target.kind == "service" or r.matched][:12]
        self.ranking = {"turn": self.turn_no, "needs": CLEAR,
                        "rows": [{"key": r.target.ref, "name": label(r.target), "why": r.why, "words": r.score,
                                  "conversation": 0, "total": r.score,
                                  "matched": [{"word": w, "weight": p} for w, p in r.matched]} for r in shown]}

    def remembered(self) -> List[Line]:
        """The request being filled in, so the caller can see what has been taken down so far."""
        p = self.state["pending"]
        if not p or p["type"] not in ("slot", "send"):
            return []
        flow = self.c.flows[p["flow"]]
        got = [{lang: "%s: %s" % (a.label[lang], p["values"][a.id][0]) for lang in CODES}
               for a in flow.asks if a.id in p["values"]]
        return [flow.name] + got

    def out(self, state: str, lines: List[Line], heard: Optional[str] = None, card: Optional[Dict[str, Any]] = None,
            message: Optional[Line] = None, options: Optional[List[Dict[str, Any]]] = None,
            buttons: Optional[List[Dict[str, Any]]] = None, outcome: str = "", service: Optional[Target] = None,
            waits: bool = False) -> Dict[str, Any]:
        say = join(*lines)
        p = self.state["pending"]
        record = []
        if p and p["type"] in ("slot", "send"):
            flow = self.c.flows[p["flow"]]
            for a in flow.asks:
                if a.id in p["values"]:
                    value, turn = p["values"][a.id]
                    record.append({"fact": a.label["en"], "value": value, "turn": turn,
                                   "how": "given in reply to the app's question"})
        explain = {
            "turn": self.turn_no, "input": self.input, "confidence": self.confidence,
            "limits": {"say_again_below": LOW_CONFIDENCE}, "arrived": self.raw, "sentence": heard or "",
            "reading": self.reading, "steps": list(self.steps), "state": state,
            "service": service.name["en"] if service else None, "outcome": outcome, "source": self.src,
            "ranking": self.ranking, "route": self.route, "evidence": list(self.evidence), "record": record,
            "alone": False, "memory": {"district": None, "crop": None, "last_service": None},
            "waiting_for": WAITING[p["type"]] if p else None, "model": "none",
            "server_ms": round((time.perf_counter() - self.started) * 1000, 1),
            "customer": {"id": self.c.id, "name": self.c.name["en"], "origin": self.c.origin},
        }
        return {"state": state, "heard": heard, "say": say, "message": message if card else say, "card": card,
                "options": options or [], "buttons": buttons or [],
                "helpline": self.c.helpline if state == "BUTTONS" else None,
                "memory": {"district": None, "crop": None, "last_service": None}, "remembered": self.remembered(),
                "explain": explain, "keep": self.state, "waits": waits,
                "customer": {"id": self.c.id, "name": self.c.name, "kind": self.c.kind, "made_up": self.c.made_up}}


class Router:
    """The voice service router. One call to turn() is one turn of one caller with one customer."""

    def __init__(self, clock: Optional[Callable[[], dt.datetime]] = None) -> None:
        self._clock = clock or (lambda: dt.datetime.now(IST))

    def turn(self, customer: Customer, keep: Any, kind: str, text: str = "", source: str = "typed",
             confidence: Optional[float] = None, choice: str = "", session_id: str = "", turn_no: int = 1,
             simulated: bool = False, new_question: bool = False) -> Dict[str, Any]:
        """kind: "start", "utterance", "silence" or "button". source: "mic" (spoken: the browser's microphone, Wispr
        Flow's API, or a voice keyboard such as the Wispr Flow app) or "typed"."""
        x = _Turn(customer, restore(keep, customer), self._clock(), kind, source, confidence, session_id, turn_no,
                  simulated)
        if simulated:
            x.note("Sent from judge mode in place of the microphone.")
        x.note("Customer: %s, set up from %s. The same rules as every customer; only the config differs."
               % (customer.name["en"], customer.origin))
        if new_question and x.state["pending"]:
            x.state["pending"] = None
            x.note("Sent from the judge-mode list: the question the app was waiting on is dropped, so this sentence "
                   "is read as a new question.")
        if kind == "start":
            x.state = fresh(customer)
            x.note("The page opened, or Start over was pressed: the app greets the caller and waits.")
            return x.out("GREET", [customer.greeting, phrase("ask_problem")], outcome="greeting")
        if kind == "silence":
            return self._silence(x)
        if kind == "button":
            x.raw = choice
            return self._button(x, choice)
        return self._utterance(x, text)

    # ---------------------------------------------------------------- nothing, a tap, a sentence
    def _service_buttons(self, x: _Turn) -> List[Dict[str, Any]]:
        return [{"id": "service:" + key, "label": t.name} for key, t in x.c.services.items()]

    def _buttons(self, x: _Turn, heard: Optional[str], outcome: str) -> Dict[str, Any]:
        x.state["pending"], x.state["misses"] = None, 0
        x.note("This is the second turn in a row that got the caller nowhere: show the services as buttons.")
        return x.out("BUTTONS", [phrase("pf_use_buttons")], heard=heard, buttons=self._service_buttons(x),
                     outcome=outcome + "; buttons shown")

    def _silence(self, x: _Turn) -> Dict[str, Any]:
        x.state["misses"] += 1
        if x.state["misses"] >= MISSES_BEFORE_BUTTONS:
            return self._buttons(x, None, "nothing heard")
        x.note("Nothing was heard: the app asks the caller to speak again.")
        return x.out("LISTEN", [phrase("not_heard")], options=self._pending_options(x), outcome="nothing heard")

    def _pending_options(self, x: _Turn) -> List[Dict[str, Any]]:
        p = x.state["pending"]
        if not p or p["type"] == "slot":
            return []
        if p["type"] == "choose":
            return [{"id": "pick:" + ref, "label": x.c.find(ref).name} for ref in p["choices"]]
        return YES_NO

    def _button(self, x: _Turn, choice: str) -> Dict[str, Any]:
        p = x.state["pending"]
        if choice in ("yes", "no") and p and p["type"] != "slot":
            x.note("A tap on %s, the same as saying it." % choice.capitalize())
            return self._reply(x, p, choice, tapped=choice)
        if choice.startswith("pick:") and p and p["type"] == "choose" and choice[5:] in p["choices"]:
            target = x.c.find(choice[5:])
            x.note("The caller tapped %s, one of the two the app offered." % target.name["en"])
            return self._answer(x, target, p, "picked")
        if choice.startswith("service:") and x.c.find(choice) is not None:
            target = x.c.find(choice)
            x.state["pending"] = None
            x.note("A tap on the service button %s: a tap is not misheard, so it is answered at once."
                   % target.name["en"])
            return self._answer(x, target, {"heard": target.name["en"], "words": []}, "tap")
        raise ValueError("this button is not on the page: " + choice[:40])

    def _utterance(self, x: _Turn, text: str) -> Dict[str, Any]:
        text = " ".join(str(text or "").split())[:MAX_HEARD]
        x.raw = text
        if not text:
            return self._silence(x)
        other = _other_script(text)
        if other:
            x.state["pending"] = None
            x.note("Most letters are in the %s script, which the app does not read yet." % other)
            return x.out("LISTEN", [phrase("pf_other_language")], heard=text, outcome="another script: " + other)
        p = x.state["pending"]
        if p:
            reply = self._reply(x, p, text)
            if reply is not None:
                return reply
        spoken = x.source == "mic"
        if (spoken and isinstance(x.confidence, (int, float)) and x.confidence < LOW_CONFIDENCE
                and not x.state["slow"]):
            x.state["slow"] = True
            x.note("The browser was not sure of the words (confidence %.2f, below %.2f): ask once to say it again "
                   "slowly." % (x.confidence, LOW_CONFIDENCE))
            return x.out("LISTEN", [phrase("say_again_slowly")], heard=text, outcome="unclear: asked to say it again")
        x.state["slow"] = False
        return self._question(x, text)

    # ---------------------------------------------------------------- a new question
    def _question(self, x: _Turn, text: str) -> Dict[str, Any]:
        rows = rank(x.c, text)
        x.read(text, rows)
        how, picked = decide(rows)
        if how == "none":
            x.routed("none")
            x.state["misses"] += 1
            if x.state["misses"] >= MISSES_BEFORE_BUTTONS:
                return self._buttons(x, text, "not understood")
            x.note("No word of the sentence is in this customer's lists. The app does not guess: it names what can be "
                   "asked about, with a button for each.")
            services = _names([t.name for t in x.c.services.values()])
            return x.out("LISTEN", [phrase("pf_not_sure", services=services)], heard=text,
                         options=self._service_buttons(x), outcome="not understood")
        x.state["misses"] = 0
        if how == "tie":
            a, b = picked[0].target, picked[1].target
            x.routed("tie")
            x.state["pending"] = {"type": "choose", "choices": [a.ref, b.ref], "heard": text, "words": []}
            x.note("%s and %s have the same points (%d). The app does not choose between them: it asks which."
                   % (a.name["en"], b.name["en"], picked[0].score))
            return x.out("ASK", [phrase("which_service", a=a.name, b=b.name)], heard=text,
                         options=[{"id": "pick:" + t.ref, "label": t.name} for t in (a, b)],
                         outcome="asked which of two")
        row = picked[0]
        target = row.target
        words = [w for w, _ in row.matched]
        if how == "weak":
            x.routed("weak")
            x.state["pending"] = {"type": "service_yes_no", "target": target.ref, "heard": text, "words": words,
                                  "rule": "weak"}
            x.note("Only a hint (%d point, under the %d an answer needs) points to %s: the app asks first."
                   % (row.score, CLEAR, target.name["en"]))
            return x.out("CONFIRM", [phrase("is_it_service", a=target.name)], heard=text, options=YES_NO,
                         outcome="weak hint of " + target.ref)
        rule = "article" if target.kind == "article" else "clear"
        x.note("Best: %s, with %d points (%s)." % (("the article " if target.kind == "article" else "the service ")
                                                    + target.name["en"], row.score,
                                                    ", ".join("%s +%d" % m for m in row.matched)))
        if x.source == "mic":
            x.routed(rule, x.c.services[target.service])
            x.state["pending"] = {"type": "understood", "target": target.ref, "heard": text, "words": words,
                                  "rule": rule}
            x.note("The question came by voice, so the app says back what it understood and answers only after a "
                   "yes. A wrong word in hearing cannot send the caller to the wrong answer.")
            return x.out("CONFIRM", [phrase("check", question=target.about)], heard=text, options=YES_NO,
                         outcome="said back: " + target.ref)
        return self._answer(x, target, {"heard": text, "words": words}, rule)

    # ---------------------------------------------------------------- a reply to the app's own question
    def _clear(self, text: str, x: _Turn) -> bool:
        """Is this a full question of its own (so it may replace the question the app was waiting on)?"""
        how, picked = decide(rank(x.c, text))
        return how == "clear"

    def _ask_again(self, x: _Turn, lines: List[Line], heard: str, options: List[Dict[str, Any]],
                   outcome: str) -> Dict[str, Any]:
        x.state["misses"] += 1
        if x.state["misses"] >= MISSES_BEFORE_BUTTONS:
            return self._buttons(x, heard, outcome)
        p = x.state["pending"]
        said_back = p and p["type"] in ("understood", "service_yes_no", "send")
        return x.out("CONFIRM" if said_back else "ASK", lines, heard=heard, options=options, outcome=outcome)

    def _reply(self, x: _Turn, p: Dict[str, Any], text: str, tapped: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """The caller's answer to what the app asked. None: it is not an answer but a new question."""
        if p["type"] == "slot":
            return self._detail(x, p, text)
        yes_no = tapped or yes_or_no(text)
        if tapped is None:
            x.reading = {"text": text, "words": len(text.split()), "services": [], "district": None,
                         "district_choices": [], "crop": None, "yes_no": yes_no, "flags": []}
        if p["type"] in ("understood", "service_yes_no"):
            target = x.c.find(p["target"])
            if yes_no == "yes":
                x.note("The caller said yes to what the app said back: %s." % target.name["en"])
                return self._answer(x, target, p, "yes")
            if yes_no == "no":
                x.state["pending"] = None
                x.routed("none")
                x.note("The caller said no: what was taken from that question is dropped, and the app asks again.")
                return x.out("LISTEN", [phrase("pf_check_no")], heard=text, outcome="said no")
            if self._clear(text, x):
                x.state["pending"] = None
                x.note("Neither yes nor no, and the sentence is a full question of its own: it is read as a new one.")
                return None
            x.note("Neither yes nor no: the app asks again.")
            again = phrase("check", question=target.about) if p["type"] == "understood" else \
                phrase("is_it_service", a=target.name)
            return self._ask_again(x, [again], text, YES_NO, "neither yes nor no")
        if p["type"] == "choose":
            targets = [x.c.find(ref) for ref in p["choices"]]
            scores = []
            said = _Said(text)
            for t in targets:
                scores.append(sum(STRONG for w in t.words if _found(w, said)) +
                              sum(WEAK for w in t.hints if _found(w, said)) +
                              (STRONG if _key(t.name["en"]) and _found(_key(t.name["en"]), said) else 0))
            if scores[0] != scores[1] and max(scores) > 0:
                target = targets[0] if scores[0] > scores[1] else targets[1]
                x.note("The reply names %s, one of the two the app offered." % target.name["en"])
                return self._answer(x, target, p, "picked")
            if yes_no == "no":
                x.state["pending"] = None
                x.routed("none")
                x.note("The caller said no to both: the app asks for the question again.")
                return x.out("LISTEN", [phrase("pf_check_no")], heard=text, outcome="said no")
            if self._clear(text, x):
                x.state["pending"] = None
                x.note("The reply names neither of the two, and is a full question of its own: it is read as a new "
                       "one.")
                return None
            x.note("The reply names neither of the two: the app asks again, with a button for each.")
            return self._ask_again(x, [phrase("which_service", a=targets[0].name, b=targets[1].name)], text,
                                   [{"id": "pick:" + t.ref, "label": t.name} for t in targets], "neither of the two")
        flow = x.c.flows[p["flow"]]
        if p["type"] == "offer":
            if yes_no == "yes":
                x.state["pending"] = {"type": "slot", "flow": flow.id, "at": 0, "values": {}, "heard": p["heard"],
                                      "words": []}
                x.routed("request")
                x.note("The caller wants the request %s. The app asks its %d question%s one at a time, by voice."
                       % (flow.name["en"], len(flow.asks), "" if len(flow.asks) == 1 else "s"))
                return x.out("ASK", [flow.asks[0].ask], heard=text, outcome="request started: " + flow.id)
            if yes_no == "no":
                x.state["pending"] = None
                x.note("The caller does not want the request. Nothing is taken down.")
                return x.out("LISTEN", [phrase("pf_all_right"), phrase("another_question")], heard=text,
                             outcome="request not wanted")
            if self._clear(text, x):
                x.state["pending"] = None
                x.note("Neither yes nor no, and the sentence is a full question of its own: it is read as a new one.")
                return None
            x.note("Neither yes nor no: the app asks again.")
            return self._ask_again(x, [phrase("sell_yes_or_no"), flow.offer], text, YES_NO, "neither yes nor no")
        # p["type"] == "send": the whole request was said back
        if yes_no == "yes":
            return self._send(x, flow, p)
        if yes_no == "no":
            x.state["pending"] = None
            x.note("The caller said no to the request as it was said back. Nothing is sent.")
            return x.out("LISTEN", [phrase("pf_request_cancel"), phrase("another_question")], heard=text,
                         outcome="request not sent")
        x.note("Neither yes nor no: the app says the request back again.")
        return self._ask_again(x, [phrase("sell_yes_or_no"), self._check_line(flow, p["values"])], text, YES_NO,
                               "neither yes nor no")

    def _detail(self, x: _Turn, p: Dict[str, Any], text: str) -> Dict[str, Any]:
        """One detail of a request, in the caller's own words."""
        flow = x.c.flows[p["flow"]]
        ask = flow.asks[p["at"]]
        said = _Said(text)
        if any(_found(_key(w), said) for w in CANCEL_WORDS):
            x.state["pending"] = None
            x.note("The caller asked to stop: the request is dropped and nothing is sent.")
            return x.out("LISTEN", [phrase("pf_request_cancel"), phrase("another_question")], heard=text,
                         outcome="request cancelled")
        value = text.strip(" .,;:!?।")[:MAX_VALUE].strip()
        if not value:
            return self._ask_again(x, [phrase("pf_slot_again", ask=ask.ask)], text, [], "detail not heard")
        p["values"][ask.id] = [value, x.turn_no]
        x.evidence.append({"fact": ask.label["en"], "value": value, "origin": "given in reply to the app's "
                           "question, turn %d" % x.turn_no, "handed_on": False})
        x.note("Taken down as said: %s = \"%s\". A detail of a request is the caller's own words: it is not "
               "matched against any list." % (ask.label["en"], value))
        x.routed("request")
        if p["at"] + 1 < len(flow.asks):
            p["at"] += 1
            return x.out("ASK", [flow.asks[p["at"]].ask], heard=text, outcome="request detail: " + ask.id)
        x.state["pending"] = {"type": "send", "flow": flow.id, "values": p["values"], "heard": p["heard"],
                              "words": []}
        x.note("Every detail is in. The app says the whole request back and sends it only after a yes.")
        return x.out("CONFIRM", [self._check_line(flow, p["values"])], heard=text, options=YES_NO,
                     outcome="request said back")

    @staticmethod
    def _check_line(flow: Flow, values: Dict[str, List[Any]]) -> Line:
        plain = {key: item[0] for key, item in values.items()}
        if flow.check:
            return _fill(flow.check, plain)
        summary = {lang: "%s: %s" % (flow.name[lang], "; ".join("%s: %s" % (a.label[lang], plain.get(a.id, ""))
                                                                  for a in flow.asks)) for lang in CODES}
        return phrase("pf_request_check", request=summary)

    # ---------------------------------------------------------------- answers
    def _answer(self, x: _Turn, target: Target, p: Dict[str, Any], rule: str) -> Dict[str, Any]:
        service = x.c.services[target.service]
        x.routed(rule, service)
        heard = p.get("heard") or x.raw
        words = list(p.get("words") or [])
        card = {"service": service.name, "answer": target.answer,
                "source": phrase("source_line", source=target.source, time=time_words(x.now)),
                "trace": {"found": ([{"kind": "topic", "name": target.name, "earlier": False}]
                                    if target.kind == "article" else []),
                          "words": words[:4], "service": service.name, "service_earlier": False,
                          "source": target.source}}
        x.src = {"kind": "kb", "how": SOURCE_KINDS["kb"], "name": target.source["en"],
                 "time": time_words(x.now)["en"]}
        x.evidence.append({"fact": "Answer", "value": target.name["en"],
                           "origin": ("an article of the customer's knowledge base" if target.kind == "article"
                                      else "the service's own answer") + ", " + x.c.origin, "handed_on": False})
        x.state["misses"] = 0
        flow = x.c.flows.get(target.then) if target.then else None
        lines = [target.answer, phrase("source_spoken", source=target.source)]
        if flow:
            x.state["pending"] = {"type": "offer", "flow": flow.id, "heard": heard, "words": []}
            x.note("Answered from %s. The answer comes with a request the caller can make by voice (%s): the app "
                   "offers it and listens for a yes or a no." % (target.source["en"], flow.name["en"]))
            return x.out("ANSWER", lines + [flow.offer], heard=heard, card=card, message=flow.offer, options=YES_NO,
                         outcome="answered by %s; request offered" % target.ref, service=service, waits=True)
        x.state["pending"] = None
        x.note("Answered from %s." % target.source["en"])
        return x.out("ANSWER", lines + [phrase("another_question")], heard=heard, card=card,
                     message=phrase("another_question"), outcome="answered by " + target.ref, service=service)

    def _send(self, x: _Turn, flow: Flow, p: Dict[str, Any]) -> Dict[str, Any]:
        digest = hashlib.sha256(("%s|%s|%s|%d" % (x.session_id, x.c.id, flow.id, x.turn_no)).encode("utf-8"))
        ref = "%s-%04d" % (flow.prefix, int(digest.hexdigest()[:8], 16) % 10000)
        values = {key: item[0] for key, item in p["values"].items()}
        done = _fill(flow.done, dict(values, ref=ref)) if flow.done else phrase("pf_request_sent", ref=ref)
        source = phrase("pf_request_source")
        x.routed("request")
        x.src = {"kind": "request", "how": SOURCE_KINDS["request"], "name": source["en"],
                 "time": time_words(x.now)["en"]}
        for a in flow.asks:
            value, turn = p["values"][a.id]
            x.evidence.append({"fact": a.label["en"], "value": value,
                               "origin": "given in reply to the app's question, turn %d" % turn,
                               "handed_on": turn != x.turn_no})
        card = {"service": flow.name, "answer": done,
                "source": phrase("source_line", source=source, time=time_words(x.now)),
                "trace": {"found": [{"kind": "detail", "earlier": False,
                                     "name": {lang: "%s: %s" % (a.label[lang], values[a.id]) for lang in CODES}}
                                    for a in flow.asks],
                          "words": [], "service": flow.name, "service_earlier": False,
                          "source": phrase("pf_request_short")},
                "request": {"ref": ref, "values": values}}
        x.state["pending"] = None
        x.state["requests"] += 1
        x.note("The caller said yes to the request as it was said back. It gets the number %s. In this demo it is "
               "kept in the conversation and sent nowhere; a live customer's config would name where it goes." % ref)
        return x.out("ANSWER", [done, phrase("another_question")], heard=p.get("heard") or None, card=card,
                     message=phrase("another_question"), outcome="request sent: " + ref)


def check(raw: Any) -> Dict[str, Any]:
    """What the setup page shows for a config: whether it can be used, what to look at, and where each test
    sentence goes. Never raises for a bad config: the problem comes back as text."""
    try:
        customer = customer_from_config(raw, "the setup page", custom=True)
    except ConfigError as exc:
        return {"ok": False, "error": str(exc), "warnings": [], "summary": None, "tries": []}
    warnings = []
    for t in customer.targets():
        if t.kind == "service" and not t.words and not t.hints and not t.auto:
            warnings.append("The service \"%s\" has no words, so only its button can choose it." % t.name["en"])
        if t.kind == "article" and not t.words:
            warnings.append("The article \"%s\" has no words of its own, so no sentence can choose it."
                            % t.name["en"])
    owners: Dict[str, List[Target]] = {}
    for t in customer.targets():
        for w in t.words:
            owners.setdefault(w, []).append(t)
    for word, targets in owners.items():
        services = {t.service for t in targets}
        if len(services) > 1:
            warnings.append("The word \"%s\" points to %s. A sentence with only that word gets the question "
                            "\"Is this about A or B?\"" % (word, " and ".join("\"%s\"" % t.name["en"]
                                                                              for t in targets[:2])))
    tries = []
    for item in customer.tries:
        lang = customer.language or "en"
        rows = rank(customer, item[lang])
        how, picked = decide(rows)
        went = None if how == "none" else picked[0].target.ref if how in ("clear", "weak") else \
            " or ".join(r.target.ref for r in picked)
        tries.append({"say": item[lang], "how": how, "went": went,
                      "went_name": (picked[0].target.name["en"] if how in ("clear", "weak") else
                                    " or ".join(r.target.name["en"] for r in picked) if how == "tie" else None),
                      "expected": item.get("goes_to"),
                      "ok": item.get("goes_to") is None or (how == "clear" and went == item.get("goes_to"))})
        if not tries[-1]["ok"]:
            warnings.append("\"%s\" should go to %s, but %s." % (
                item[lang], item["goes_to"], "nothing fits it" if how == "none" else
                "the app would ask between %s" % tries[-1]["went_name"] if how == "tie" else
                "it goes to %s" % tries[-1]["went_name"]))
    return {"ok": True, "error": None, "warnings": warnings[:20], "summary": customer.summary(), "tries": tries}
