"""Wispr Flow as the app's ears, and the word lists the app hands to Flow.

Two ways the farmer's voice reaches the app through Wispr Flow:

1. Flow's Voice Interface API (this file's `Ears`). The page records the farmer, the server sends the sound to
   Flow and gets words back. On only when WISPR_FLOW_API_KEY is set. Without the key nothing in this file
   touches the network, and the page listens with the browser's own speech recognition as before.

2. The Wispr Flow app itself (desktop or phone keyboard) typing into the page's box. Nothing here is needed
   for that except the word lists at the bottom, which `python -m krishi_voice.flow` writes as files that Flow's
   Dictionary and Snippets pages import.

What the API is told, and why (field names from https://api-docs.wisprflow.ai/request_schema):

    audio                      16 kHz WAV, base64
    language                   the page's language first, then Hindi and English (see languages_for), so that
                               Flow picks among two or three languages and a farmer may change language between
                               one sentence and the next. WISPR_FLOW_ONE_LANGUAGE=1 holds Flow to the page's
                               language alone, which Flow's documentation says is the most accurate.
    context.app                {"name": "Krishi Voice", "type": "ai"}
    context.dictionary_context the names a farmer is likely to say at this point of the conversation, in that
                               language: district names when the app has just asked for the district, crop
                               names when it asked for the crop, yes and no words when it asked to confirm,
                               the video commands and crop names while videos are on the screen
    context.conversation       the question the app has just asked, so a one-word reply is heard as a reply
    context.content_text       the same question as plain text (it is what is on the screen)

The words Flow returns are treated like any other spoken words: they are said back before any answer is given.
The key is read from the environment, sent only to Flow in the Authorization header, and never logged.
"""
from __future__ import annotations

import base64
import json
import os
import struct
import time
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import catalogue as cat
from .languages import CODES

API_URL = "https://platform-api.wisprflow.ai/api/v1/dash/api"
APP = {"name": "Krishi Voice", "type": "ai"}
TIMEOUT = 15                     # seconds
SAMPLE_RATE = 16000
MAX_SECONDS = 30                 # the page stops at 20; Flow itself takes up to 6 minutes
MAX_WAV_BYTES = 44 + SAMPLE_RATE * 2 * MAX_SECONDS
MAX_DICTIONARY = 150
CALLS_PER_MINUTE = 40            # across all visitors: the key is the owner's, so its use is capped

_SCRIPT = {"kn": ("ಀ", "೿"), "hi": ("ऀ", "ॿ"), "ta": ("஀", "௿"), "te": ("ఀ", "౿"), "ml": ("ഀ", "ൿ"),
           "mr": ("ऀ", "ॿ")}


class FlowError(Exception):
    """Flow could not be used for this sentence. `reason` is safe to show; it never holds the key."""

    def __init__(self, reason: str, detail: str = "") -> None:
        super().__init__(detail or reason)
        self.reason = reason


def _in_script(word: str, lang: str) -> bool:
    if lang == "en":
        return all(ord(ch) < 128 for ch in word)
    low, high = _SCRIPT[lang]
    return any(low <= ch <= high for ch in word)


def _unique(words: List[str]) -> List[str]:
    seen, out = set(), []
    for word in words:
        word = " ".join(str(word).split())
        if word and word.lower() not in seen:
            seen.add(word.lower())
            out.append(word)
    return out


def district_words(lang: str) -> List[str]:
    return _unique([d[lang] for d in cat.DISTRICTS.values()])


def crop_words(lang: str) -> List[str]:
    return _unique([c[lang] for c in cat.CROPS.values()])


def produce_words(lang: str) -> List[str]:
    """The fresh fruit, vegetables and flowers a seller may name that are not among the 55 crops (nearby.py)."""
    from .nearby import EXTRA
    return _unique([item[lang] for item in EXTRA.values()])


def yes_no_words(lang: str) -> List[str]:
    return _unique([w for w in cat.YES_WORDS + cat.NO_WORDS if _in_script(w, lang)])


def service_words(lang: str) -> List[str]:
    """Each service's name, and the scheme and helpline names a recogniser is least likely to know."""
    extra = {"kn": ["ಪಿಎಂ ಕಿಸಾನ್", "ಬೆಳೆ ವಿಮೆ", "ಫಸಲ್ ಬಿಮಾ", "ಎಪಿಎಂಸಿ", "ಮಂಡಿ ಬೆಲೆ", "ಕ್ವಿಂಟಾಲ್", "ಜಿಲ್ಲೆ", "ರೈತ ಸಹಾಯವಾಣಿ"],
             "hi": ["पीएम किसान", "फसल बीमा", "एपीएमसी", "मंडी भाव", "क्विंटल", "ज़िला", "किसान हेल्पलाइन"],
             "ta": ["பிஎம் கிசான்", "பயிர் காப்பீடு", "ஏபிஎம்சி", "சந்தை விலை", "குவிண்டால்", "மாவட்டம்"],
             "te": ["పీఎం కిసాన్", "పంట బీమా", "ఏపీఎంసీ", "మార్కెట్ ధర", "క్వింటాల్", "జిల్లా", "రైతు సహాయ నంబర్"],
             "ml": ["പിഎം കിസാൻ", "വിള ഇൻഷുറൻസ്", "എപിഎംസി", "ചന്ത വില", "ക്വിന്റൽ", "ജില്ല", "കർഷക ഹെൽപ്‌ലൈൻ"],
             "mr": ["पीएम किसान", "पीक विमा", "एपीएमसी", "बाजारभाव", "क्विंटल", "जिल्हा", "शेतकरी हेल्पलाइन"],
             "en": ["PM-KISAN", "PMFBY", "Fasal Bima", "APMC", "mandi", "quintal", "Kisan Call Centre"]}
    return _unique([s["name"][lang] for s in cat.SERVICES.values()] + extra[lang])


# What a farmer says to the videos on the screen. The page acts on these itself (play, stop, the next video, the
# translated voice on or off) and sends them to no service, and Flow is handed them while videos are showing, so
# that a one-word command is written down as that word. English words are in every list: farmers say "play".
VIDEO_COMMANDS: Dict[str, Dict[str, List[str]]] = {
    "en": {"play": ["play", "play video", "play the video", "start"], "stop": ["stop", "pause", "stop the video"],
           "next": ["next", "next video", "another video"], "voice_on": ["voice on"], "voice_off": ["voice off"]},
    "kn": {"play": ["ಪ್ಲೇ", "ಪ್ಲೇ ಮಾಡಿ", "ಶುರು ಮಾಡಿ"], "stop": ["ನಿಲ್ಲಿಸಿ", "ಸ್ಟಾಪ್"],
           "next": ["ಮುಂದಿನ ವಿಡಿಯೋ", "ಬೇರೆ ವಿಡಿಯೋ"], "voice_on": ["ಧ್ವನಿ ಆನ್"], "voice_off": ["ಧ್ವನಿ ಆಫ್"]},
    "hi": {"play": ["चलाओ", "चलाइए", "प्ले"], "stop": ["रोको", "रोकिए", "बंद करो"],
           "next": ["अगला वीडियो", "दूसरा वीडियो"], "voice_on": ["आवाज़ चालू"], "voice_off": ["आवाज़ बंद"]},
    "ta": {"play": ["இயக்கு", "இயக்குங்கள்", "ப்ளே"], "stop": ["நிறுத்து", "நிறுத்துங்கள்"],
           "next": ["அடுத்த வீடியோ", "வேறு வீடியோ"], "voice_on": ["குரல் ஆன்"], "voice_off": ["குரல் ஆஃப்"]},
    "te": {"play": ["ప్లే", "ప్లే చేయండి", "మొదలుపెట్టండి"], "stop": ["ఆపు", "ఆపండి"],
           "next": ["తర్వాతి వీడియో", "వేరే వీడియో"], "voice_on": ["గొంతు ఆన్"], "voice_off": ["గొంతు ఆఫ్"]},
    "ml": {"play": ["പ്ലേ", "പ്ലേ ചെയ്യൂ", "തുടങ്ങൂ"], "stop": ["നിർത്തൂ", "നിർത്തുക"],
           "next": ["അടുത്ത വീഡിയോ", "വേറെ വീഡിയോ"], "voice_on": ["ശബ്ദം ഓൺ"], "voice_off": ["ശബ്ദം ഓഫ്"]},
    "mr": {"play": ["चालू करा", "प्ले"], "stop": ["थांबवा", "बंद करा"],
           "next": ["पुढचा व्हिडिओ", "दुसरा व्हिडिओ"], "voice_on": ["आवाज चालू"], "voice_off": ["आवाज बंद"]},
}
VIDEO_WORD = {"en": "video", "kn": "ವಿಡಿಯೋ", "hi": "वीडियो", "ta": "வீடியோ", "te": "వీడియో", "ml": "വീഡിയോ",
              "mr": "व्हिडिओ"}


def video_words(lang: str) -> List[str]:
    """The word for a video, and the commands for the videos on the screen, in this language and in English."""
    own = [VIDEO_WORD[lang]] + [w for words in VIDEO_COMMANDS[lang].values() for w in words]
    english = [w for words in VIDEO_COMMANDS["en"].values() for w in words] if lang != "en" else []
    return _unique(own + english)


def dictionary_context(lang: str, waiting_for: Optional[str] = None) -> List[str]:
    """The names to hand Flow for this turn. Narrow when the app has asked a question, wide for a new one."""
    if waiting_for == "district":
        words = district_words(lang) + service_words(lang)[-2:]
    elif waiting_for == "crop":
        words = crop_words(lang)
    elif waiting_for in ("understood", "service_yes_no"):
        words = yes_no_words(lang) + district_words(lang) + crop_words(lang)
    elif waiting_for == "videos":                         # videos are on the screen: commands, then crops
        words = video_words(lang) + crop_words(lang)
    else:
        words = service_words(lang) + [VIDEO_WORD[lang]] + district_words(lang) + crop_words(lang) + produce_words(lang)
    return _unique(words)[:MAX_DICTIONARY]


def check_wav(data: bytes) -> float:
    """Seconds of sound in a 16 kHz, 16-bit, one-channel WAV. Raises ValueError for anything else."""
    if len(data) < 44 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("the sound is not a WAV file")
    if len(data) > MAX_WAV_BYTES:
        raise ValueError("the sound is longer than %d seconds" % MAX_SECONDS)
    at, fmt, frames = 12, None, None
    while at + 8 <= len(data):
        name, size = data[at:at + 4], struct.unpack("<I", data[at + 4:at + 8])[0]
        if name == b"fmt " and size >= 16:
            fmt = struct.unpack("<HHIIHH", data[at + 8:at + 24])
        elif name == b"data":
            frames = min(size, len(data) - at - 8) // 2
            break
        at += 8 + size + (size & 1)
    if fmt is None or frames is None:
        raise ValueError("the WAV file has no sound in it")
    coding, channels, rate, _, _, bits = fmt
    if (coding, channels, rate, bits) != (1, 1, SAMPLE_RATE, 16):
        raise ValueError("the sound must be 16 kHz, 16-bit, one channel")
    if frames < SAMPLE_RATE // 10:
        raise ValueError("the sound is shorter than a tenth of a second")
    return frames / SAMPLE_RATE


# The two of the app's languages that Flow's own help pages list among those it can tell from speech alone.
# Kannada and Tamil are not on that list, and the same pages say to choose only one such language at a time,
# because two together may come out in the wrong one. So Flow is never offered Kannada and Tamil together.
TOLD_FROM_SPEECH = ("hi", "en")


def languages_for(lang: str) -> List[str]:
    """The languages Flow may write one sentence in: the page's own first, then Hindi and English.

    A farmer on the Kannada page who asks in Hindi or in English is written down in that language, and the page
    follows. A Tamil speaker chooses Tamil on the page once; after that Tamil, Hindi and English are offered.
    """
    if lang not in CODES:
        raise ValueError("language must be one of: " + ", ".join(CODES))
    return [lang] + [code for code in TOLD_FROM_SPEECH if code != lang]


def build_request(wav: bytes, lang: str, waiting_for: Optional[str] = None, asked: str = "",
                  conversation_id: str = "", languages: Optional[List[str]] = None) -> Dict[str, Any]:
    """The body sent to Flow for one sentence.

    lang is the page's language: the dictionary is in it. languages is every language Flow may write in, the
    page's own first. Left out, Flow is held to the page's language alone.
    """
    languages = list(languages or [lang])
    if lang not in CODES or any(code not in CODES for code in languages) or languages[0] != lang:
        raise ValueError("language must be one of: " + ", ".join(CODES))
    context: Dict[str, Any] = {"app": dict(APP), "dictionary_context": dictionary_context(lang, waiting_for)}
    asked = " ".join(str(asked or "").split())[:600]
    if asked:
        context["conversation"] = {"id": conversation_id or "krishi-voice", "participants": [],
                                   "messages": [{"role": "assistant", "content": asked}]}
        context["content_text"] = asked
    return {"audio": base64.b64encode(wav).decode("ascii"), "language": languages, "context": context}


class Ears:
    """Sends one recorded sentence to Flow and returns its words."""

    def __init__(self, key: Optional[str] = None, url: Optional[str] = None,
                 opener: Optional[Callable[..., Any]] = None, clock: Callable[[], float] = time.monotonic) -> None:
        self.key = (key or "").strip() or None
        self.url = (url or "").strip() or API_URL
        self._opener = opener or urllib.request.urlopen
        self._clock = clock
        self._calls: List[float] = []

    @property
    def on(self) -> bool:
        return bool(self.key)

    def _allow(self) -> bool:
        now = self._clock()
        self._calls = [t for t in self._calls if now - t < 60]
        if len(self._calls) >= CALLS_PER_MINUTE:
            return False
        self._calls.append(now)
        return True

    def hear(self, wav: bytes, lang: str, waiting_for: Optional[str] = None, asked: str = "",
             conversation_id: str = "", languages: Optional[List[str]] = None) -> Dict[str, Any]:
        """{"text", "language", "ms", "seconds", "dictionary": how many names were handed over}."""
        if not self.key:
            raise FlowError("off")
        seconds = check_wav(wav)
        body = build_request(wav, lang, waiting_for, asked, conversation_id, languages)
        if not self._allow():
            raise FlowError("busy", "too many sentences in one minute")
        request = urllib.request.Request(self.url, data=json.dumps(body).encode("utf-8"), method="POST",
                                         headers={"Content-Type": "application/json",
                                                  "Authorization": "Bearer " + self.key,
                                                  "User-Agent": "krishi-voice"})
        try:
            with self._opener(request, timeout=TIMEOUT) as reply:
                data = json.loads(reply.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise FlowError("key_refused" if exc.code in (401, 403) else "flow_down",
                            "Wispr Flow answered with status %s" % exc.code) from None
        except (urllib.error.URLError, OSError, ValueError) as exc:
            raise FlowError("flow_down", "Wispr Flow could not be reached (%s)" % type(exc).__name__) from None
        if not isinstance(data, dict) or not isinstance(data.get("text"), str):
            raise FlowError("flow_down", "Wispr Flow sent no text")
        return {"text": " ".join(data["text"].split())[:500], "language": str(data.get("detected_language") or ""),
                "ms": data.get("total_time") if isinstance(data.get("total_time"), int) else None,
                "seconds": round(seconds, 2), "dictionary": len(body["context"]["dictionary_context"])}


# ---------------------------------------------------------------------- the kit for the Wispr Flow app
def dictionary_file(lang: str) -> str:
    """One word or phrase to a line, no header: the layout Flow's Dictionary page imports (desktop)."""
    words = _unique(service_words(lang) + video_words(lang) + district_words(lang) + crop_words(lang)
                    + produce_words(lang))
    return "".join('"%s"\n' % w.replace('"', '""') if "," in w else w + "\n" for w in words if len(w) <= 60)


def snippets(lang: str, district: str, crops: Optional[List[str]] = None) -> List[Dict[str, str]]:
    """Voice shortcuts for one district: a short cue the user says, and the full question Flow types.

    Every expansion is a sentence the app's own tests read as the intended question.
    """
    if district not in cat.DISTRICTS:
        raise ValueError("district must be one of: " + ", ".join(cat.DISTRICTS))
    place = cat.DISTRICTS[district][lang]
    cue = {"kn": ("ನನ್ನ ಜಿಲ್ಲೆ", "ಮಳೆ ವರದಿ", "%s ದರ"), "hi": ("मेरा ज़िला", "बारिश की खबर", "%s का भाव"),
           "ta": ("என் மாவட்டம்", "மழை நிலவரம்", "%s விலை"),
           "te": ("నా జిల్లా", "వర్ష సమాచారం", "%s ధర"), "ml": ("എന്റെ ജില്ല", "മഴ വിവരം", "%s വില"),
           "mr": ("माझा जिल्हा", "पावसाची बातमी", "%s भाव"), "en": ("my district", "rain report", "%s rate")}[lang]
    full = {"kn": ("%s ಜಿಲ್ಲೆ", "%s ಜಿಲ್ಲೆಯಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", "%s ಜಿಲ್ಲೆಯಲ್ಲಿ %s ಬೆಲೆ ಎಷ್ಟು?"),
            "hi": ("%s ज़िला", "%s ज़िले में इस हफ़्ते बारिश होगी क्या?", "%s ज़िले में %s का भाव क्या है?"),
            "ta": ("%s மாவட்டம்", "%s மாவட்டத்தில் இந்த வாரம் மழை பெய்யுமா?", "%s மாவட்டத்தில் %s விலை என்ன?"),
            "te": ("%s జిల్లా", "%s జిల్లాలో ఈ వారం వర్షం పడుతుందా?", "%s జిల్లాలో %s ధర ఎంత?"),
            "ml": ("%s ജില്ല", "%s ജില്ലയിൽ ഈ ആഴ്ച മഴ പെയ്യുമോ?", "%s ജില്ലയിൽ %s വില എത്ര?"),
            "mr": ("%s जिल्हा", "%s जिल्ह्यात या आठवड्यात पाऊस पडेल का?", "%s जिल्ह्यात %s या पिकाचा भाव काय आहे?"),
            "en": ("%s district", "Will it rain in %s district this week?", "What is the price of %s in %s district?")}[lang]
    watch = {"kn": ("%s ವಿಡಿಯೋ", "%s ಬೆಳೆಯ ಕೃಷಿ ವಿಡಿಯೋ ತೋರಿಸಿ"), "hi": ("%s वीडियो", "%s की खेती के वीडियो दिखाइए"),
             "ta": ("%s வீடியோ", "%s சாகுபடி வீடியோ காட்டுங்கள்"), "te": ("%s వీడియో", "%s సాగు వీడియోలు చూపించండి"),
             "ml": ("%s വീഡിയോ", "%s കൃഷി വീഡിയോ കാണിക്കൂ"), "mr": ("%s व्हिडिओ", "%s शेतीचे व्हिडिओ दाखवा"),
             "en": ("%s video", "Show me %s farming videos")}[lang]
    out = [{"name": cue[0], "text": full[0] % place}, {"name": cue[1], "text": full[1] % place}]
    for crop in crops or cat.COMMON_CROPS:
        name = cat.CROPS[crop][lang]
        text = full[2] % ((name, place) if lang == "en" else (place, name))
        out.append({"name": cue[2] % name, "text": text})
    for crop in crops or cat.COMMON_CROPS:                # "tomato video": Flow types the full ask for videos
        name = cat.CROPS[crop][lang]
        out.append({"name": watch[0] % name, "text": watch[1] % name})
    return [s for s in out if len(s["name"]) <= 60]


def write_kit(folder: str, district: str = "kolar") -> List[str]:
    """Write the dictionary and snippet files. Returns the names written."""
    os.makedirs(folder, exist_ok=True)
    written = []
    for lang in CODES:
        name = "dictionary_%s.csv" % lang
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as f:
            f.write(dictionary_file(lang))
        written.append(name)
        name = "snippets_%s_%s.json" % (district, lang)
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            json.dump(snippets(lang, district), f, ensure_ascii=False, indent=1)
            f.write("\n")
        written.append(name)
    return written


if __name__ == "__main__":
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    place = sys.argv[1] if len(sys.argv) > 1 else "kolar"
    for item in write_kit(os.path.join(root, "flow"), place):
        print("flow/" + item)
