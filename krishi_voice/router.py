"""Reading one sentence: which service it is about, which district, which crop, yes or no.

This is plain word matching against the fixed lists in catalogue.py. There is no model
here, so the same sentence always gives the same reading, and the reading can be shown
on the test page. Mixed sentences are fine: "Kolar ನಲ್ಲಿ tomato rate" or "कोलार में tomato का
rate" is read word by word, and every list is tried whatever language the page is in.

Each script has its own way of matching, because the languages build words differently:

  Latin letters   whole words and phrases
  Kannada, Tamil  a keyword may be the start of a longer word form (ಮಳೆ in ಮಳೆಯ, மழை in மழையா),
                  because these languages add endings to words
  Hindi           whole words, plus the plural and oblique forms of a noun (कीड़ा, कीड़े, कीड़ों),
                  with spelling differences that do not change the word ironed out first
"""
from __future__ import annotations

import difflib
import functools
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple, Union

from . import catalogue as cat

_LATIN_WORD = re.compile(r"[a-z0-9]+")
# Devanagari without its two full-stop marks (the danda, U+0964 and U+0965).
_DEVANAGARI_WORD = re.compile("[ऀ-ॣ०-ॿ]+")
_TAMIL_WORD = re.compile("[஀-௿]+")
_TELUGU_WORD = re.compile("[ఀ-౿]+")
_MALAYALAM_WORD = re.compile("[ഀ-ൿ]+")
_ANY_WORD = re.compile("[A-Za-z0-9ऀ-ॣ०-ॿ஀-௿ఀ-౿ಀ-೿ഀ-ൿ]+")
_VIRAMA = "್"          # Kannada: joins two consonants; a keyword followed by it is part of another word
_JOINERS = ("‌", "‍")

# Scripts the app does not serve yet, to notice a sentence it cannot read.
_OTHER_SCRIPTS = {
    "Bengali": (0x0980, 0x09FF), "Gurmukhi": (0x0A00, 0x0A7F), "Gujarati": (0x0A80, 0x0AFF),
    "Odia": (0x0B00, 0x0B7F), "Arabic": (0x0600, 0x06FF),
}
# The scripts it does serve (besides Latin letters): Devanagari, Tamil, Telugu, Kannada, Malayalam.
_OUR_SCRIPTS = ((0x0900, 0x097F), (0x0B80, 0x0BFF), (0x0C00, 0x0C7F), (0x0C80, 0x0CFF), (0x0D00, 0x0D7F))

FUZZY_CUTOFF = 0.84         # how close a misheard district name must be to a known one
FUZZY_TIE = 0.06            # two districts closer than this to each other: ask which
FUZZY_MIN_LETTERS = 5       # shorter words are never taken for a misheard district
TAMIL_INSIDE = 4            # a Tamil, Telugu or Malayalam keyword longer than this may also sit inside a compound word


@dataclass
class Reading:
    """What the app took from one sentence."""
    text: str
    words: int = 0
    scores: Dict[str, int] = field(default_factory=dict)          # service -> score (only above 0)
    matched: Dict[str, List[str]] = field(default_factory=dict)   # service -> the words that counted
    district: Optional[str] = None
    district_choices: List[str] = field(default_factory=list)     # two districts, when unsure which
    crop: Optional[str] = None
    yes_no: Optional[str] = None                                  # "yes", "no" or None
    other_script: Optional[str] = None
    unsafe: bool = False                                          # asks for a chemical or a dose
    amount: bool = False                                          # has a plain word for "amount"
    tomorrow: bool = False
    later: bool = False                                           # names a later day: tomorrow, next week
    follow_up: bool = False
    spare: Optional[List[str]] = None                             # see spare_words(); worked out when needed
    held: Dict[str, List[str]] = field(default_factory=dict)      # service -> weak words held to a score of 1
    topic: Optional[str] = None                                   # a topic no service covers (catalogue.NOT_COVERED)
    set_aside: Dict[str, List[str]] = field(default_factory=dict)  # service -> words that matched, set aside

    def ranked(self) -> List[Tuple[str, int]]:
        """Services by score, highest first. Equal scores keep the catalogue order."""
        order = list(cat.SERVICES)
        return sorted(self.scores.items(), key=lambda kv: (-kv[1], order.index(kv[0])))


# Malayalam writes a consonant that closes a syllable either as one letter (a chillu, ൽ) or as the consonant,
# the virama and a zero-width joiner (ല്‍). Both are read as the consonant and the virama (ല്).
_CHILLU = str.maketrans({"ൺ": "ണ്", "ൻ": "ന്", "ർ": "ര്", "ൽ": "ല്", "ൾ": "ള്", "ൿ": "ക്", "ൔ": "മ്", "ൕ": "യ്",
                         "ൖ": "ഴ്"})


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text or "").lower().replace("-", " ").translate(_CHILLU)


# ------------------------------------------------------------------------------------------ Hindi
# Spelling differences that do not change a Hindi word are ironed out on both sides before
# matching: the nukta dot (ज़ and ज), the two nasal marks (हाँ and हां), a nasal letter written
# out before a consonant (हिन्दी and हिंदी), and the loan-word vowels (कॉल and काल; Marathi's टोमॅटो and टोमेटो).
_NASAL_LETTER = re.compile("[ङञणनम]्(?=[क-ह])")


def _hindi_norm(text: str) -> str:
    text = text.replace("़", "").replace("ँ", "ं").replace("ॉ", "ा")
    text = text.replace("ऑ", "आ").replace("ॅ", "े").replace("ऍ", "ए").replace("ॲ", "अ")
    for joiner in _JOINERS:
        text = text.replace(joiner, "")
    return _NASAL_LETTER.sub("ं", text)


@functools.lru_cache(maxsize=None)
def _hindi_forms(word: str) -> Tuple[str, ...]:
    """A Hindi keyword as it is looked for. One word: itself and its plural and oblique forms.
    A phrase: the phrase as it stands."""
    key = " ".join(_DEVANAGARI_WORD.findall(_hindi_norm(_norm(word))))
    if " " in key:
        return (key,)
    forms = [key, key + "ों", key + "ें", key + "ओं", key + "एं"]
    if key.endswith("ा"):                                  # कीड़ा: कीड़े, कीड़ों
        forms += [key[:-1] + "े", key[:-1] + "ों"]
    if key.endswith("ी"):                                  # पत्ती: पत्तियां, पत्तियों
        forms += [key[:-1] + "ियां", key[:-1] + "ियों"]
    if len(key) >= 3:                                      # Marathi writes "in", "of", "for" onto the word
        forms += [key + end for end in MARATHI_ENDS]       # कोलारमध्ये, टोमेटोचा, पिकावर
        if key.endswith("ा"):                              # कांदा: कांद्याचा, कांद्याला
            forms += [key[:-1] + "्या" + end for end in MARATHI_ENDS]
        elif key.endswith("ी"):                            # केळी: केळीचा, केळ्यांचा
            forms += [key[:-1] + "्यां" + end for end in MARATHI_ENDS]
        elif not key.endswith(("ू", "ो", "े", "ि", "ु")):      # भात: भाताचा; पीक takes पिकाचा as its own name
            forms += [key + "ा" + end for end in MARATHI_ENDS]
    return tuple(forms)


# Marathi's case endings, written onto the word they follow. ना is left out: भाव + ना is Hindi's भावना (feeling).
MARATHI_ENDS = ("मध्ये", "मधे", "मधील", "ला", "चा", "ची", "चे", "च्या", "ने", "नी", "त", "वर", "साठी", "ही",
                "च", "तील", "कडे", "पेक्षा", "ंचा", "ंची", "ंचे", "ंच्या", "ंना", "ंत", "ंमध्ये")


def _hindi_hit(word: str, padded: str) -> bool:
    return any((" " + form + " ") in padded for form in _hindi_forms(word))


# ------------------------------------------------------------------------------------------ Kannada
_KANNADA_REST = re.compile("[\u0c80-\u0cff]*")
# ಯಾಗ is the northern "in" after a name that ends in i: ಬೆಳಗಾವ್ಯಾಗ "in Belagavi".
_ENDINGS_AFTER_A_SILENT_LETTER = ("", "ನಲ್ಲಿ", "ನ", "ಗೆ", "ನಿಂದ", "ನಲ್ಲೂ", "ನಲ್ಲೇ", "ಯಾಗ", "ಯಾಗೆ")


def _kannada_hit(word: str, text: str, word_start: bool = False) -> bool:
    """True if a Kannada keyword occurs in the text as a word or the start of a longer word form.

    Two-letter keywords must start a word (ದರ "rate" must not match inside ಆದರೆ "but"), and so
    must any keyword when word_start is set (names of crops and districts).
    A keyword directly followed by a virama is part of a different word (ರೋಗ "disease"
    must not match inside ಆರೋಗ್ಯ "health"), unless it is a name and the word ends there.
    Words listed in catalogue.LOOKALIKES for this keyword are taken out first (ಇಲ್ಲಿ "here"
    is not ಇಲ್ಲ "no").
    """
    word = unicodedata.normalize("NFC", word)
    for other in cat.LOOKALIKES.get(word, ()):
        text = text.replace(other, " ")
    start = 0
    while True:
        i = text.find(word, start)
        if i < 0:
            return False
        end = i + len(word)
        after = text[end: end + 1]
        before = text[i - 1: i] if i > 0 else ""
        at_word_start = not before or not ("ಀ" <= before <= "೿")
        if after == _VIRAMA:
            # A name written with a silent ending is still the name: ಕೋಲಾರ್ for ಕೋಲಾರ (Kolar), and so is that
            # form with a case ending joined on: ಬೀದರ್ನಲ್ಲಿ "in Bidar", ಕೋಲಾರ್ಗೆ "to Kolar".
            rest = _KANNADA_REST.match(text, end + 1).group(0)
            fits_after = word_start and rest in _ENDINGS_AFTER_A_SILENT_LETTER
        else:
            fits_after = True
        if fits_after and (at_word_start or (len(word) > 2 and not word_start)):
            return True
        start = i + 1


# ------------------------------------------------------------------------------------------ Tamil
def _tamil_hit(word: str, padded: str, word_start: bool = False) -> bool:
    """True if a Tamil keyword occurs as a word or as the start of a longer word form.

    Tamil adds endings to a word (மழை, மழையா, மழைக்கு), so a keyword matches at the start of a
    word. A longer keyword, or a short one listed in catalogue.TAMIL_COMPOUNDS, may also sit
    inside a compound (காப்பீட in பயிர்க்காப்பீடு, மழை in கனமழை), unless word_start is set (names
    of crops and districts). Words listed in catalogue.LOOKALIKES for this keyword are taken
    out first (புழுதி "dust" is not புழு "worm").
    """
    word = " ".join(_TAMIL_WORD.findall(unicodedata.normalize("NFC", word)))
    for other in cat.LOOKALIKES.get(word, ()):
        padded = padded.replace(other, " ")
    start = 0
    while True:
        i = padded.find(word, start)
        if i < 0:
            return False
        if padded[i - 1] == " " or (not word_start and (len(word) > TAMIL_INSIDE or word in cat.TAMIL_COMPOUNDS)):
            return True
        start = i + 1


# ------------------------------------------------------------------------------------------ Telugu, Malayalam
_SOUTH = {"telugu": (_TELUGU_WORD, "్"), "malayalam": (_MALAYALAM_WORD, "്")}


def _south_key(word: str, script: str) -> str:
    """A Telugu or Malayalam keyword as it is looked for: its words in that script, without joiners."""
    pattern, _ = _SOUTH[script]
    plain = _norm(word)
    for joiner in _JOINERS:
        plain = plain.replace(joiner, "")
    return " ".join(pattern.findall(plain))


def _south_hit(word: str, padded: str, script: str, word_start: bool = False) -> bool:
    """True if a Telugu or Malayalam keyword occurs as a word or as the start of a longer word form.

    Both languages add endings to a word, as Tamil does (వర్షం, వర్షాలు; മഴ, മഴയ്ക്ക്), so a keyword is matched
    the way Tamil is: at the start of a word, and a longer keyword (or one in catalogue.TAMIL_COMPOUNDS) also
    inside a compound, unless word_start is set. A match that the text goes on to join to the next consonant
    with a virama is a different word: ఇల is not in ఇల్లు, nor ఇല ("leaf") in ഇല്ല ("no"). A virama that ends a
    word (മരുന്ന്) is only how Malayalam writes the end of the word, so that still counts.
    """
    pattern, virama = _SOUTH[script]
    word = _south_key(word, script)
    if not word:
        return False
    for other in cat.LOOKALIKES.get(word, ()):
        padded = padded.replace(_south_key(other, script), " ")
    start = 0
    while True:
        i = padded.find(word, start)
        if i < 0:
            return False
        end = i + len(word)
        joined = padded[end:end + 1] == virama and pattern.match(padded[end + 1:end + 2] or " ")
        inside = not word_start and (len(word) > TAMIL_INSIDE or word in cat.TAMIL_COMPOUNDS)
        if not joined and (padded[i - 1] == " " or inside):
            return True
        start = i + 1


# ------------------------------------------------------------------------------------------ one sentence, prepared
class _Sentence:
    """One sentence, laid out once for each way of matching."""

    def __init__(self, raw: str) -> None:
        self.raw = raw or ""
        self.text = _norm(self.raw)                                  # Kannada keywords are looked for in this
        self.latin = " " + " ".join(_LATIN_WORD.findall(self.text)) + " "
        hindi = _hindi_norm(self.text)
        self.hindi = " " + " ".join(_DEVANAGARI_WORD.findall(hindi)) + " "
        plain = self.text
        for joiner in _JOINERS:
            plain = plain.replace(joiner, "")
        self.tamil = " " + " ".join(_TAMIL_WORD.findall(plain)) + " "
        self.telugu = " " + " ".join(_TELUGU_WORD.findall(plain)) + " "
        self.malayalam = " " + " ".join(_MALAYALAM_WORD.findall(plain)) + " "
        self.mixed = " " + " ".join(_ANY_WORD.findall(hindi)) + " "  # every word in order, for mixed phrases


Text = Union[str, _Sentence]


def _sentence(text: Text) -> _Sentence:
    return text if isinstance(text, _Sentence) else _Sentence(text)


@functools.lru_cache(maxsize=None)
def _scripts(word: str) -> frozenset:
    found = set()
    for ch in word:
        code = ord(ch)
        if 0x0C80 <= code <= 0x0CFF:
            found.add("kannada")
        elif 0x0900 <= code <= 0x097F:
            found.add("hindi")
        elif 0x0B80 <= code <= 0x0BFF:
            found.add("tamil")
        elif 0x0C00 <= code <= 0x0C7F:
            found.add("telugu")
        elif 0x0D00 <= code <= 0x0D7F:
            found.add("malayalam")
        elif ch.isascii() and ch.isalnum():
            found.add("latin")
    return frozenset(found)


def _hit(word: str, s: _Sentence) -> bool:
    """Is this keyword in the sentence? The keyword's script decides how it is matched."""
    scripts = _scripts(word)
    if len(scripts) > 1:                                   # a mixed phrase such as "pm किसान": the words in order
        key = " ".join(_ANY_WORD.findall(_hindi_norm(_norm(word))))
        return (" " + key + " ") in s.mixed
    if "kannada" in scripts:
        return _kannada_hit(word, s.text)
    if "hindi" in scripts:
        return _hindi_hit(word, s.hindi)
    if "tamil" in scripts:
        return _tamil_hit(word, s.tamil)
    if "telugu" in scripts:
        return _south_hit(word, s.telugu, "telugu")
    if "malayalam" in scripts:
        return _south_hit(word, s.malayalam, "malayalam")
    latin = s.latin
    for other in cat.LOOKALIKES.get(word, ()):             # "seed rate" is not a price
        latin = latin.replace(" " + _norm(other) + " ", "  ")
    return (" " + _norm(word) + " ") in latin


def _any_hit(words: List[str], s: _Sentence) -> bool:
    return any(_hit(w, s) for w in words)


def _other_script(text: str) -> Optional[str]:
    """Name of a script the app does not serve, if most letters of the sentence are in it."""
    counts: Dict[str, int] = {}
    ours = 0
    for ch in text:
        code = ord(ch)
        if ch.isascii() and ch.isalpha() or any(lo <= code <= hi for lo, hi in _OUR_SCRIPTS):
            ours += 1
            continue
        for name, (lo, hi) in _OTHER_SCRIPTS.items():
            if lo <= code <= hi:
                counts[name] = counts.get(name, 0) + 1
    if not counts:
        return None
    name, n = max(counts.items(), key=lambda kv: kv[1])
    return name if n > ours else None


def _skip_for_fuzzy() -> set:
    """Words that must never be taken for a misheard district (for example "mandi" for Mandya)."""
    skip = set(cat.YES_WORDS) | set(cat.NO_WORDS) | set(cat.TOMORROW_WORDS)
    for service in cat.SERVICES.values():
        for word, _ in service["keywords"]:
            skip.update(_LATIN_WORD.findall(_norm(word)))
    for crop in cat.CROPS.values():
        for alias in crop["alias"]:
            skip.update(_LATIN_WORD.findall(alias))
    return skip


_SKIP = _skip_for_fuzzy()


def _district_hits(d: Dict[str, object], s: _Sentence) -> List[str]:
    """The names of one district that are in the sentence, each as it was looked for."""
    hits: List[str] = []
    for stem in [d["kn_stem"]] + d.get("kn_alt", []):
        if _kannada_hit(stem, s.text, word_start=True):
            hits.append(unicodedata.normalize("NFC", stem))
    for name in [d["hi"]] + d.get("hi_alt", []) + ([d["mr"]] if d.get("mr") else []) + d.get("mr_alt", []):
        if _hindi_hit(name, s.hindi):
            hits.append(" ".join(_DEVANAGARI_WORD.findall(_hindi_norm(_norm(name)))))
    for stem in d["ta_stem"]:
        if _tamil_hit(stem, s.tamil, word_start=True):
            hits.append(" ".join(_TAMIL_WORD.findall(unicodedata.normalize("NFC", stem))))
    hits += _south_names(d, s)
    for alias in d["alias"]:
        if (" " + alias + " ") in s.latin:
            hits.append(alias)
    return hits


def _south_names(item: Dict[str, object], s: _Sentence) -> List[str]:
    """The Telugu and Malayalam names of a district or a crop that are in the sentence (te_stem, ml_stem)."""
    hits: List[str] = []
    for script, field_name, padded in (("telugu", "te_stem", s.telugu), ("malayalam", "ml_stem", s.malayalam)):
        for stem in item.get(field_name, ()):
            if _south_hit(stem, padded, script, word_start=True):
                hits.append(_south_key(stem, script))
    return hits


def _inside(short: List[str], longer: List[str]) -> bool:
    """True if every name in the first list is a part of a longer name in the second."""
    return all(any(a != b and a in b for b in longer) for a in short)


def find_districts(text: Text) -> Tuple[Optional[str], List[str]]:
    """(district, []) when one district is clear, (None, [a, b]) when two are possible, else (None, [])."""
    s = _sentence(text)
    found: Dict[str, List[str]] = {}
    for key, d in cat.DISTRICTS.items():
        hits = _district_hits(d, s)
        if hits:
            found[key] = hits
    # A name that sits inside a longer name which was also heard is not a second district:
    # "Bengaluru North" is one district, not Bengaluru and Bengaluru North.
    exact = [key for key, hits in found.items()
             if not any(other != key and _inside(hits, found[other]) for other in found)]
    if len(exact) == 1:
        return exact[0], []
    if len(exact) >= 2:
        return None, exact[:2]
    # No exact name: look for a misheard one. Only names in Latin letters, only one-word names, and
    # only a word that starts with the same letter as the name, so that a place the app does not
    # know (Nellore) is not taken for one it does (Vellore would be the nearest spelling).
    best: Dict[str, float] = {}
    for tok in _LATIN_WORD.findall(s.text):
        if len(tok) < FUZZY_MIN_LETTERS or tok in _SKIP:
            continue
        for key, d in cat.DISTRICTS.items():
            for alias in d["alias"]:
                if " " in alias or alias[0] != tok[0]:
                    continue
                matcher = difflib.SequenceMatcher(None, tok, alias)
                if matcher.real_quick_ratio() < FUZZY_CUTOFF or matcher.quick_ratio() < FUZZY_CUTOFF:
                    continue
                ratio = matcher.ratio()
                if ratio >= FUZZY_CUTOFF and ratio > best.get(key, 0.0):
                    best[key] = ratio
    if not best:
        return None, []
    ranked = sorted(best.items(), key=lambda kv: -kv[1])
    if len(ranked) >= 2 and ranked[0][1] - ranked[1][1] < FUZZY_TIE:
        return None, [ranked[0][0], ranked[1][0]]
    return ranked[0][0], []


GUESS_CUTOFF = 0.72      # how alike a misheard reply and a district's Kannada name must be
GUESS_LEAD = 0.10        # and how far ahead of the next district it must be


def guess_district(text: str) -> Tuple[Optional[str], List[str]]:
    """The district a reply most likely names when no name was found in it as written.

    Only for a spoken reply to "Which district are you in?", and only because the app then says the
    district back and waits for a yes. In the voice test of 5 December 2026, Chrome wrote ಕೋಲಾ for ಕೋಲಾರ,
    ಚಿಕ್ಕಮಗಳೂ for ಚಿಕ್ಕಮಗಳೂರು and ಚಿತ್ರ ದೊರೆ for ಚಿತ್ರದುರ್ಗ. The reply is compared with each district's Kannada
    name, letter by letter. Returns (district, []) when one is clearly the nearest, (None, [a, b]) when two
    are close, else (None, []).
    """
    words = [w for w in _ANY_WORD.findall(_norm(text))
             if "kannada" in _scripts(w) and not w.startswith(tuple(cat.JOINING_STEMS)) and w not in _JOINING]
    said = "".join(words)
    if len(said) < 3:
        return None, []
    best: Dict[str, float] = {}
    for key, d in cat.DISTRICTS.items():
        for name in [d["kn"]] + d.get("kn_say", []):
            ratio = difflib.SequenceMatcher(None, said, unicodedata.normalize("NFC", name).replace(" ", "")).ratio()
            if ratio > best.get(key, 0.0):
                best[key] = ratio
    ranked = sorted(best.items(), key=lambda kv: -kv[1])
    if ranked[0][1] < GUESS_CUTOFF:
        return None, []
    if ranked[1][1] >= GUESS_CUTOFF and ranked[0][1] - ranked[1][1] < GUESS_LEAD:
        return None, [ranked[0][0], ranked[1][0]]
    return ranked[0][0], []


def _crop_hits(crop: Dict[str, object], s: _Sentence) -> List[str]:
    """The names of one crop that are in the sentence, each as it was looked for."""
    hits: List[str] = []
    for stem in [crop["kn"]] + crop.get("kn_alt", []):
        if _kannada_hit(stem, s.text, word_start=True):
            hits.append(unicodedata.normalize("NFC", stem))
    for name in [crop["hi"]] + crop.get("hi_alt", []) + ([crop["mr"]] if crop.get("mr") else []) + crop.get("mr_alt", []):
        if _hindi_hit(name, s.hindi):
            hits.append(" ".join(_DEVANAGARI_WORD.findall(_hindi_norm(_norm(name)))))
    for stem in crop["ta_stem"]:
        if _tamil_hit(stem, s.tamil, word_start=True):
            hits.append(" ".join(_TAMIL_WORD.findall(unicodedata.normalize("NFC", stem))))
    hits += _south_names(crop, s)
    for alias in crop["alias"]:
        # The English plural too, so "lemons" is lemon (Jeni, 12 Dec: it did not understand "lemons").
        for form in _plurals(alias):
            if (" " + form + " ") in s.latin:
                hits.append(form)
                break
    return hits


def _plurals(alias: str) -> List[str]:
    """An English name and its plural forms: lemon, lemons; mango, mangoes; chilli, chillies; berry, berries."""
    if len(alias) < 4 or not alias[-1].isalpha() or alias.endswith("s"):
        return [alias]
    forms = [alias, alias + "s", alias + "es"]
    if alias.endswith("y"):
        forms.append(alias[:-1] + "ies")
    return forms


def find_crops(text: Text, table: Optional[Dict[str, Dict[str, object]]] = None) -> List[str]:
    """Every crop the sentence names, in the catalogue order (or of another table of the same shape: plants.py).

    A name that sits inside a longer name which was also found is not a second crop: ಕಡಲೆಕಾಯಿ is groundnut,
    not Bengal gram (ಕಡಲೆ) and groundnut; ಮೆಕ್ಕೆ ಜೋಳ is maize, not maize and jowar (ಜೋಳ).
    """
    s = _sentence(text)
    found: Dict[str, List[str]] = {}
    for key, crop in (cat.CROPS if table is None else table).items():
        hits = _crop_hits(crop, s)
        if hits:
            found[key] = hits
    return [key for key, hits in found.items()
            if not any(other != key and _inside(hits, found[other]) for other in found)]


def find_topic(text: Text) -> Optional[str]:
    """The topic of catalogue.NOT_COVERED that the sentence names, or None. If it names two, the first of
    catalogue.TOPIC_ORDER. Words are matched at the start of a word, so ಯಂತ್ರ (machine) is not found inside
    ನಿಯಂತ್ರಣ (control)."""
    s = _sentence(text)
    for key in cat.TOPIC_ORDER:
        if _names_topic(s, key):
            return key
    return None


def names_topic(text: Text, key: str) -> bool:
    """Whether the text names that topic, of catalogue.NOT_COVERED or catalogue.VIDEO_TOPIC_WORDS, whatever other
    topics it names too."""
    return _names_topic(_sentence(text), key)


def find_video_topic(text: Text) -> Optional[str]:
    """The topic a video search is for (catalogue.VIDEO_TOPIC_ORDER), or None for a plain question on the crop."""
    s = _sentence(text)
    for key in cat.VIDEO_TOPIC_ORDER:
        if _names_topic(s, key):
            return key
    return None


def _names_topic(s: Any, key: str) -> bool:
    words = cat.NOT_COVERED[key]["words"] if key in cat.NOT_COVERED else cat.VIDEO_TOPIC_WORDS.get(key, [])
    for word in words:
        scripts = _scripts(word)
        if "kannada" in scripts:
            hit = _kannada_hit(word, s.text, word_start=True)
        elif "hindi" in scripts:
            hit = _hindi_hit(word, s.hindi)
        elif "tamil" in scripts:
            hit = _tamil_hit(word, s.tamil, word_start=True)
        elif "telugu" in scripts:
            hit = _south_hit(word, s.telugu, "telugu", word_start=True)
        elif "malayalam" in scripts:
            hit = _south_hit(word, s.malayalam, "malayalam", word_start=True)
        else:
            hit = (" " + _norm(word) + " ") in s.latin
        if hit:
            return True
    return False


def find_crop(text: Text) -> Optional[str]:
    crops = find_crops(text)
    return crops[0] if crops else None


def yes_or_no(text: Text) -> Optional[str]:
    """ "yes", "no", or None when the sentence says neither or both."""
    s = _sentence(text)
    negated = _any_hit(cat.NOT_YES, s)                     # "not right", ಸರಿಯಿಲ್ಲ, सही नहीं: a no, never a yes
    yes = _any_hit(cat.YES_WORDS, s) and not negated
    no = _any_hit(cat.NO_WORDS, s) or negated
    if yes == no:
        return None
    return "yes" if yes else "no"


def _follow_up_facts(s: _Sentence, also: Tuple[str, ...] = ()) -> Tuple:
    """What a follow-up can hold, word by word: the places, the crops, and every day word, follow-up phrase
    and "how much" word that is found. `also` adds more words to look for (see _asks_what_a_crop_needs)."""
    district, choices = find_districts(s)
    return (district, tuple(choices), tuple(find_crops(s)),
            tuple(w for w in cat.LATER_WORDS + cat.FOLLOW_UP_WORDS + cat.HOW_MUCH_WORDS + list(also) if _hit(w, s)))


_JOINING = {_hindi_norm(_norm(word)) for word in cat.JOINING_WORDS}
_JOINING_STEMS = tuple(_hindi_norm(_norm(stem)) for stem in cat.JOINING_STEMS)


def spare_words(text: str, also: Tuple[str, ...] = ()) -> List[str]:
    """The words of a sentence that say more than a follow-up does.

    A follow-up holds nothing but a district, a crop, a day, a follow-up phrase and small joining words:
    "And in Mandya?". Joining words (catalogue.JOINING_WORDS) are set aside. Each other word is taken out
    in turn. If what is read from the sentence stays the same, that word was not part of a name, a day or a
    follow-up phrase: it is a spare word. "How to cultivate ragi?" has two: to, cultivate. A sentence with
    a spare word is a full question, and nothing is carried over to it.
    """
    tokens = _ANY_WORD.findall(_norm(text))
    whole = _follow_up_facts(_Sentence(" ".join(tokens)), also)
    spare = []
    for i, token in enumerate(tokens):
        key = _hindi_norm(token)
        if key in _JOINING or key.startswith(_JOINING_STEMS):
            continue
        if _follow_up_facts(_Sentence(" ".join(tokens[:i] + tokens[i + 1:])), also) == whole:
            spare.append(token)
    return spare


_WEATHER_WORDS = tuple(word for word, _ in cat.SERVICES["weather"]["keywords"])


def _asks_what_a_crop_needs(raw: str, s: _Sentence, reading: Reading) -> bool:
    """True for "How much rain does ragi need?": a crop, "how much", a weather word, a word for "need",
    and nothing else but joining words. It asks about the crop. A sentence with a place, a day or any other
    word ("How much rain will we get? My ragi needs water") is left to the forecast.

    When no crop is found, one unknown word is allowed in the crop's place. Speech recognition wrote ರಾಗಿಗೆ
    (for ragi) as ರಾಜಿಗೆ in the voice test of 4 December 2026: the sentence still asks what something needs,
    and is still not a forecast question."""
    if reading.district or reading.district_choices or reading.later:
        return False
    if not (_any_hit(cat.NEED_WORDS, s) and _any_hit(cat.HOW_MUCH_WORDS, s)):
        return False
    spare = spare_words(raw, _WEATHER_WORDS + tuple(cat.NEED_WORDS) + tuple(cat.NEED_JOINING))
    return len(spare) <= (0 if reading.crop else 1)


def understand(text: str) -> Reading:
    """Read one sentence. Nothing is guessed: what is not in the lists is left empty."""
    raw = text or ""
    s = _Sentence(raw)
    reading = Reading(text=raw.strip(), words=len(_ANY_WORD.findall(raw)))
    reading.other_script = _other_script(raw)
    for key, service in cat.SERVICES.items():
        seen, score, strongest = [], 0, 0
        for word, weight in service["keywords"]:
            if _hit(word, s):
                seen.append(word)
                score += weight
                strongest = max(strongest, weight)
        if score:
            if service.get("needs_strong_word") and strongest < 2 and score > 1:
                reading.held[key] = list(seen)           # weak words only: ask, do not answer
                score = 1
            reading.scores[key] = score
            reading.matched[key] = seen
    reading.district, reading.district_choices = find_districts(s)
    reading.crop = find_crop(s)
    reading.yes_no = yes_or_no(s)
    reading.unsafe = _any_hit(cat.UNSAFE_WORDS, s)
    reading.amount = _any_hit(cat.AMOUNT_WORDS, s)
    reading.tomorrow = _any_hit(cat.TOMORROW_WORDS, s)
    reading.later = _any_hit(cat.LATER_WORDS, s)
    reading.follow_up = _any_hit(cat.FOLLOW_UP_WORDS, s)
    reading.topic = find_topic(s)
    if "weather" in reading.scores and _asks_what_a_crop_needs(raw, s, reading):
        reading.set_aside["weather"] = reading.matched.pop("weather")      # "How much rain does ragi need?"
        del reading.scores["weather"]
    if not reading.scores and reading.crop and not reading.unsafe:
        how_much = [w for w in cat.HOW_MUCH_WORDS if _hit(w, s)]
        if how_much and not spare_words(raw):              # "How much is tomato?": a weak hint of a price
            reading.scores["price"] = cat.HOW_MUCH_WEIGHT
            reading.matched["price"] = how_much[:1]
    return reading
