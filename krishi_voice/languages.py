"""The languages the app listens and speaks in.

To add a language: add it here, give every line in strings.py its wording, give every service,
district and crop in catalogue.py its name and the words to listen for, and add its sentences
to examples.py. tests/test_strings.py and tests/test_examples.py then say what is still missing.
"""
from __future__ import annotations

import re
from typing import Dict

# code -> its own name, its English name, and the tag the browser's speech tools use for it.
LANGUAGES = {
    "kn": {"name": "ಕನ್ನಡ", "english": "Kannada", "speech": "kn-IN"},
    "hi": {"name": "हिंदी", "english": "Hindi", "speech": "hi-IN"},
    "ta": {"name": "தமிழ்", "english": "Tamil", "speech": "ta-IN"},
    "te": {"name": "తెలుగు", "english": "Telugu", "speech": "te-IN"},
    "ml": {"name": "മലയാളം", "english": "Malayalam", "speech": "ml-IN"},
    "mr": {"name": "मराठी", "english": "Marathi", "speech": "mr-IN"},
    "en": {"name": "English", "english": "English", "speech": "en-IN"},
}

CODES = tuple(LANGUAGES)      # also the order of the language buttons on the page
DEFAULT = "kn"                # the page opens in this language unless the browser or the farmer says otherwise

Line = Dict[str, str]         # one line in every language: {"kn": ..., "hi": ..., "ta": ..., "te": ..., "ml": ..., "mr": ..., "en": ...}


# ------------------------------------------------------------------------------------------ Hindi or Marathi
# Hindi and Marathi are both written in Devanagari, so the letters alone cannot tell them apart. The small words
# around the names can (a word both languages use, such as भाव, is on neither list): a sentence with more of Marathi's own words than of Hindi's is Marathi. Static/app.js
# keeps the same lists, so the page and the server agree. When the count is even the sentence is taken as Hindi.
MARATHI_WORDS = (
    "आहे", "आहेत", "नाही", "नाहीत", "माझा", "माझी", "माझे", "माझ्या", "मला", "आम्हाला", "तुम्ही", "कसा", "कशी",
    "कसे", "काय", "किती", "कोणता", "कोणती", "कोणते", "होईल", "होणार", "पाहिजे", "हवा", "हवी", "हवे", "आणि",
    "सांगा", "दाखवा", "पाऊस", "पावसाचा", "उद्या", "शेतकरी", "बाजारभाव", "करू", "करा", "द्या", "कधी", "केव्हा",
    "येईल", "मिळेल", "पडेल", "झाला", "झाली", "झाले", "आली", "आला", "लागली", "मध्ये", "साठी", "होय", "नको", "कांदा", "बटाटा", "शेती", "पीक", "पिकाचा", "पिकावर", "जिल्हा", "जिल्ह्यात",
    "कीड", "विमा", "हप्ता", "विकत", "विकतो", "विकते", "रुपयांना", "व्हिडिओ", "लागवड",
)
HINDI_WORDS = (
    "है", "हैं", "था", "थी", "क्या", "का", "की", "के", "में", "नहीं", "मेरा", "मेरी", "मेरे", "मुझे", "हमें", "आप",
    "कैसे", "कैसा", "कितना", "कितनी", "कितने", "कौन", "कौनसा", "होगा", "होगी", "चाहिए", "और", "बताओ", "बताइए",
    "बताइये", "दिखाओ", "दिखाइए", "बारिश", "कल", "मंडी", "को", "से", "पर", "हाँ", "हां", "जी", "प्याज", "आलू",
    "खेती", "फसल", "ज़िला", "जिला", "बीमा", "किस्त", "बेच", "बेचना", "रहा", "रही", "रहे", "करें", "दो", "दीजिए",
)
# Endings only Marathi puts on a word: टोमॅटोचा, कोलारमध्ये, पिकासाठी, कांद्याच्या.
MARATHI_ENDINGS = ("मध्ये", "साठी", "च्या", "ाचा", "ाची", "ाचे", "ांचा", "ांची", "ांचे", "ावर", "ातील", "ाला")
_DEVANAGARI_WORDS = re.compile("[\u0900-\u0963\u0966-\u097F]+")
_HINDI_SET = set(HINDI_WORDS)
_MARATHI_SET = set(MARATHI_WORDS)
_NOT_MARATHI_ENDING = {"वाला", "वाली", "वाले", "मसाला", "काला", "ताला", "पाला", "नाला", "बाला", "माला"}


def devanagari_language(text: str) -> str:
    """'mr' if a Devanagari sentence reads as Marathi, else 'hi'. A word counts once for one side.
    ळ (a letter Hindi does not use) and ॅ (Marathi's short e, as in टोमॅटो) count for Marathi too."""
    marathi = hindi = 0
    for word in _DEVANAGARI_WORDS.findall(str(text or "")):
        word = word.replace("\u093c", "")                    # the nukta dot
        if word in _MARATHI_SET:
            marathi += 1
        elif word in _HINDI_SET:
            hindi += 1
        elif word not in _NOT_MARATHI_ENDING and len(word) > 3 and word.endswith(MARATHI_ENDINGS):
            marathi += 1
        elif "ळ" in word or "\u0945" in word:
            marathi += 1
    return "mr" if marathi > hindi else "hi"
