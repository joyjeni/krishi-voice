"""The farm model: a language model the owner chooses, for the farm questions no checked source covers.

Off unless the owner sets FARM_MODEL_URL. With it off, the app answers as it always has: from its sources, or
not at all, with the helpline. With it on, the model also answers

  - a farm question no service covers ("How do I grow groundnut?"), and a follow-up to such a question,
  - a pest or disease question, chemicals and doses included,
  - "where is that?" when the app asked for the district and heard a town, a village or an area instead.

Prices and the rain forecast still come only from data.gov.in and Open-Meteo: the model is told never to give
them. Every answer from the model is marked as AI, names the model, and comes with the helpline number.

Settings (environment variables, all optional; see .env.example):
    FARM_MODEL_URL         where the model answers. Either an OpenAI-compatible chat endpoint
                           (.../chat/completions: Gemini, Groq, or a llama.cpp or vLLM server running Dhenu2),
                           or a Gradio Space on Hugging Face (https://<owner>-<name>.hf.space) whose endpoint
                           /answer takes (question, instructions, longest answer in tokens, temperature)
    FARM_MODEL_KEY         its key, sent as a Bearer token. Never shown, logged or printed
    FARM_MODEL             the model to ask for, for endpoints that serve several (gemini-flash-latest, ...)
    FARM_MODEL_LABEL       how answers name the model ("Dhenu2, KissanAI's farm model"); default: FARM_MODEL
    FARM_MODEL_MAX_TOKENS  the longest answer, in tokens, thinking included (default 1024)

Standard library only, like the rest of the app.
"""
from __future__ import annotations

import json
import os
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from . import catalogue as cat
from .languages import devanagari_language

TIMEOUT = 40              # seconds; the hosted copy on Vercel stops a request after 60
MAX_ANSWER = 1200         # characters of an answer that are kept
LANGUAGE_NAMES = {"en": "English", "kn": "Kannada", "hi": "Hindi", "ta": "Tamil", "te": "Telugu", "ml": "Malayalam",
                  "mr": "Marathi"}
SCRIPTS = {"kn": ("ಀ", "೿"), "ta": ("஀", "௿"), "hi": ("ऀ", "ॿ"), "te": ("ఀ", "౿"), "ml": ("ഀ", "ൿ")}

ADVICE = (
    "You are the farm adviser inside Krishi Voice, a voice app for small farmers in Karnataka, India. "
    "Reply in {language} only. Write plain sentences that sound right when they are read aloud: no lists, no "
    "headings, no markdown, no emoji. Use three to six short sentences. "
    "Be practical and specific to Karnataka: the season (kharif, rabi or summer), what to do now, and amounts per "
    "acre. "
    "When you suggest a pesticide, fungicide, weedicide or fertilizer, give its common name, the dose per litre "
    "of water or per acre, and when to apply it. Then tell the farmer to read the label, wear gloves and a mask, "
    "and keep the waiting days before harvest. "
    "If you are not sure, say so plainly, and say who can check: the Raitha Samparka Kendra, the Krishi Vigyan "
    "Kendra, or the Kisan Call Centre on 1800-180-1551. "
    "Never give a market price, a weather forecast, or the status of a payment or an application. Say instead "
    "that Krishi Voice gives mandi prices and the rain forecast for each district. "
    "Name only schemes, subsidies, loans, insurance and prices of India and its states, never another "
    "country's. Methods used in other countries to protect a crop or raise its yield are fine when they work "
    "in India. "
    "If the question is not about farming, say in one sentence that you answer farming questions."
)
PEST = (" This question is about a pest or a disease. Say what it most likely is, what to do first without "
        "chemicals, and then which chemical to use, how much, and when.")
PLACE = (
    "You find the district of a place in Karnataka, India. The farmer named where they are. Reply with exactly "
    "one district name from this list, written as in the list, and nothing else: {names}. "
    "Bengaluru Urban is the city of Bengaluru and its suburbs. Bengaluru North was called Bengaluru Rural. "
    "Bengaluru South was called Ramanagara. "
    "If you do not know the place, or it is not in Karnataka, reply NONE."
)


class AdvisorError(Exception):
    """The model could not give an answer. The message says why in one line, and never holds the key."""


def language_of(text: str) -> str:
    """The language a sentence is written in, told from its letters: kn, ta, hi, mr, te, ml, or en for anything
    else. Devanagari is Hindi or Marathi, told apart by the small words around the names."""
    counts = {lang: sum(1 for ch in text if lo <= ch <= hi) for lang, (lo, hi) in SCRIPTS.items()}
    lang, most = max(counts.items(), key=lambda item: item[1])
    if lang == "hi" and most:
        return devanagari_language(text)
    return lang if most else "en"


def clean(text: str) -> str:
    """The model's answer as plain sentences: no thinking, no markdown, no lists, at most MAX_ANSWER characters."""
    text = re.sub(r"<think>.*?(</think>|$)", " ", text or "", flags=re.S | re.I)
    lines = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(#+|[-*•]|\d+[.)])\s+", "", line).strip()
        if line:
            lines.append(line if line[-1] in ".!?:।" else line + ".")
    text = " ".join(lines).replace("**", "").replace("__", "").replace("`", "")
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > MAX_ANSWER:
        cut = text[:MAX_ANSWER]
        end = max(cut.rfind(". "), cut.rfind("।"), cut.rfind("? "), cut.rfind("! "))
        text = cut[:end + 1] if end > MAX_ANSWER // 2 else cut.rstrip() + "..."
    return text


def _district_names() -> List[str]:
    return [cat.DISTRICTS[key]["en"] for key in cat.DISTRICTS]


def district_from(reply: str) -> Optional[str]:
    """The district key a reply names, or None. The longest name wins: "Bengaluru North" before "Bengaluru"."""
    said = " ".join(re.sub(r"[^a-z ]", " ", (reply or "").lower()).split())
    if not said or said.startswith("none"):
        return None
    names = sorted(((cat.DISTRICTS[k]["en"].lower(), k) for k in cat.DISTRICTS), key=lambda nk: -len(nk[0]))
    for name, key in names:
        if said == name:
            return key
    found = [key for name, key in names if re.search(r"\b%s\b" % re.escape(name), said)]
    return found[0] if found else None


class Advisor:
    """One farm model, asked over HTTP. Build it with Advisor.from_env(), or directly in a test."""

    def __init__(self, url: str, key: Optional[str] = None, model: Optional[str] = None,
                 label: Optional[str] = None, max_tokens: int = 1024,
                 opener: Optional[Callable[..., Any]] = None) -> None:
        self.url = url.strip()
        self.key = (key or "").strip() or None
        self.model = (model or "").strip() or None
        host = urllib.parse.urlparse(self.url).hostname or "the farm model"
        self.label = (label or "").strip() or self.model or host
        self.max_tokens = max(64, int(max_tokens))
        self.gradio = ".hf.space" in self.url or "/gradio_api" in self.url
        self._open = opener or urllib.request.urlopen

    @classmethod
    def from_env(cls) -> Optional["Advisor"]:
        url = os.environ.get("FARM_MODEL_URL", "").strip()
        if not url:
            return None
        try:
            limit = int(os.environ.get("FARM_MODEL_MAX_TOKENS") or 1024)
        except ValueError:
            limit = 1024
        return cls(url, key=os.environ.get("FARM_MODEL_KEY"), model=os.environ.get("FARM_MODEL"),
                   label=os.environ.get("FARM_MODEL_LABEL"), max_tokens=limit)

    # ------------------------------------------------------------------ what the app asks
    def answer(self, question: str, lang: str = "en", district: Optional[str] = None, crop: Optional[str] = None,
               previous: Optional[str] = None, pest: bool = False) -> str:
        """An answer to one farm question, in plain sentences in the language given. Raises AdvisorError."""
        system = ADVICE.format(language=LANGUAGE_NAMES.get(lang, "English")) + (PEST if pest else "")
        known = []
        if district:
            known.append("The farmer is in %s district." % district)
        if crop:
            known.append("The crop talked about is %s." % crop)
        if previous:
            known.append("The farmer's previous question was: %s" % previous.strip()[:300])
        prompt = (" ".join(known) + "\n\nQuestion: " if known else "") + question.strip()[:1000]
        text = clean(self._ask(system, prompt, self.max_tokens, 0.3))
        if not text:
            raise AdvisorError("the model gave an empty answer")
        return text

    def district(self, place: str) -> Optional[str]:
        """The district of a place the farmer named, as a key of catalogue.DISTRICTS, or None. Raises
        AdvisorError when the model cannot be asked."""
        system = PLACE.format(names=", ".join(_district_names()))
        return district_from(clean(self._ask(system, "Place: " + place.strip()[:200], 64, 0.0)))

    # ------------------------------------------------------------------ talking to the model's server
    def _ask(self, system: str, prompt: str, max_tokens: int, temperature: float) -> str:
        if self.gradio:
            return self._gradio(system, prompt, max_tokens, temperature)
        body: Dict[str, Any] = {"messages": [{"role": "system", "content": system},
                                             {"role": "user", "content": prompt}],
                                "max_tokens": max_tokens, "temperature": temperature}
        if self.model:
            body["model"] = self.model
        reply = _json(self._send(self.url, json.dumps(body).encode("utf-8")))
        try:
            message = reply["choices"][0]["message"]
        except (KeyError, IndexError, TypeError):
            raise AdvisorError("the model sent no answer: %s" % _brief(reply)) from None
        content = message.get("content") if isinstance(message, dict) else None
        if isinstance(content, list):                      # some servers send the answer in parts
            content = " ".join(str(p.get("text", "")) for p in content if isinstance(p, dict))
        return str(content or "")

    def _gradio(self, system: str, prompt: str, max_tokens: int, temperature: float) -> str:
        """A Gradio Space: start the call, then read the event stream until it says complete."""
        base = self.url.split("/gradio_api")[0].rstrip("/")
        call = base + "/gradio_api/call/answer"
        started = _json(self._send(call, json.dumps({"data": [prompt, system, max_tokens, temperature]})
                                   .encode("utf-8")))
        event_id = started.get("event_id") if isinstance(started, dict) else None
        if not event_id:
            raise AdvisorError("the Space did not start the answer: %s" % _brief(started))
        stream = self._send(call + "/" + urllib.parse.quote(str(event_id)), None)
        event = ""
        for line in stream.splitlines():
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:") and event in ("complete", "error"):
                data = line[5:].strip()
                if event == "error":
                    raise AdvisorError("the Space failed: %s" % data[:120])
                try:
                    out = json.loads(data)
                except ValueError:
                    raise AdvisorError("the Space sent something that is not an answer") from None
                return str(out[0] if isinstance(out, list) and out else out or "")
        raise AdvisorError("the Space ended without an answer")

    def _send(self, url: str, data: Optional[bytes]) -> str:
        headers = {"Accept": "application/json, text/event-stream", "User-Agent": "krishi-voice"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        if self.key:
            headers["Authorization"] = "Bearer " + self.key
        request = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
        try:
            with self._open(request, timeout=TIMEOUT) as reply:
                return reply.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            raise AdvisorError("the model service answered with status %s" % exc.code) from None
        except urllib.error.URLError as exc:
            raise AdvisorError("the model service could not be reached: %s" % exc.reason) from None
        except (socket.timeout, TimeoutError):
            raise AdvisorError("the model took longer than %d seconds" % TIMEOUT) from None
        except ValueError:
            raise AdvisorError("the model service sent something that could not be read") from None


def _json(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError:
        raise AdvisorError("the model service sent something that is not JSON: %s" % _brief(text)) from None


def _brief(value: Any) -> str:
    text = json.dumps(value)[:120] if not isinstance(value, str) else value[:120]
    return " ".join(text.split())
