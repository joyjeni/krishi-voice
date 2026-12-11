"""The languages the app listens and speaks in.

To add a language: add it here, give every line in strings.py its wording, give every service,
district and crop in catalogue.py its name and the words to listen for, and add its sentences
to examples.py. tests/test_strings.py and tests/test_examples.py then say what is still missing.
"""
from __future__ import annotations

from typing import Dict

# code -> its own name, its English name, and the tag the browser's speech tools use for it.
LANGUAGES = {
    "kn": {"name": "ಕನ್ನಡ", "english": "Kannada", "speech": "kn-IN"},
    "hi": {"name": "हिंदी", "english": "Hindi", "speech": "hi-IN"},
    "ta": {"name": "தமிழ்", "english": "Tamil", "speech": "ta-IN"},
    "te": {"name": "తెలుగు", "english": "Telugu", "speech": "te-IN"},
    "ml": {"name": "മലയാളം", "english": "Malayalam", "speech": "ml-IN"},
    "en": {"name": "English", "english": "English", "speech": "en-IN"},
}

CODES = tuple(LANGUAGES)      # also the order of the language buttons on the page
DEFAULT = "kn"                # the page opens in this language unless the browser or the farmer says otherwise

Line = Dict[str, str]         # one line in every language: {"kn": ..., "hi": ..., "ta": ..., "te": ..., "ml": ..., "en": ...}
