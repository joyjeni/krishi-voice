"""A Karnataka-wide set of spoken test questions, in Kannada.

The 36 questions of tests/kannada_kcc_questions.json are too few to stand for a whole state. This set is
built from hand-written parts so that every district, every crop of the catalogue and every kind of
question is asked many times:

  weather      each of the 31 districts, in five wordings, with the district's name in the case forms
               farmers use (ಕೋಲಾರದಲ್ಲಿ, ಮೈಸೂರಿನ, ಕೊಡಗಿನಲ್ಲಿ); old and second names (Belgaum, Gulbarga,
               Bijapur, Ramanagara, Mangaluru); every English spelling of the catalogue; the district given
               in a second turn; towns that are not districts
  price        every crop, in four wordings, each time in another district; the crop or the district
               given in a second turn
  pest         every field crop, in three of five wordings, one of which asks for a chemical
  PM-KISAN, crop insurance, helpline
               the wordings of the Kisan Call Centre records
  not covered  fertilizer, seed and sowing, how to grow a crop, how much rain a crop needs, farm animals,
               loans, relief, irrigation, machines, soil, other schemes, and questions that are not about
               farming. The right result is no answer from any service.
  one word     a service word, a district or a crop said alone. The right result is a question, not an answer.
  regional     everyday and north Karnataka speech (ಮಳಿ, ಜ್ವಾಳ, ಐತಿ, ಧಾರವಾಡದಾಗ). A probe: asking or saying "I
               cannot answer" is accepted, saying back a different question is not
  heard        what Chrome's Kannada speech recognition wrote, hearing errors included
               (tests/kannada_heard_by_chrome.json): the 36 Kisan Call Centre questions in two runs on
               4 December 2026; and on 5 December 2026 each district's name said alone and said with ಜಿಲ್ಲೆ
               ("district") after it, in reply to "Which district are you in?", and nine sentences of this set

Each question is spoken to a new conversation (it arrives by microphone, confidence 0.85). run_case() gives
one of these results:

  right     the app said back the right question (service, district, crop and day), and after a yes the
            answer came from that service
  asked     the app asked a question instead of answering ("Is this about ...?", "Which of the two?")
  refused   the app said it cannot answer and gave the helpline
  wrong     the app said back a different question from the one that was asked. The farmer hears it and can
            say no; nothing is answered before that. It is still counted as a failure of this set.
  unchecked the app answered a spoken question without saying it back first. This must never happen.

The Kannada here was written for this test and has not been reviewed by a Kannada speaker. The wordings
follow the question types of the Kisan Call Centre records of data.gov.in (tests/kcc_karnataka_sample.tsv).
"""
from __future__ import annotations

import json
import os
import unicodedata
from typing import Any, Dict, List, Optional

from krishi_voice import catalogue as cat
from krishi_voice.dialogue import Dialogue, Sessions
from krishi_voice.router import understand
from krishi_voice.strings import phrase

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIDENCE = 0.85
YES = "ಹೌದು"

# District: the name, "in the district", "of the district".
PLACES = {
    "tumakuru": ("ತುಮಕೂರು", "ತುಮಕೂರಿನಲ್ಲಿ", "ತುಮಕೂರಿನ"),
    "kolar": ("ಕೋಲಾರ", "ಕೋಲಾರದಲ್ಲಿ", "ಕೋಲಾರದ"),
    "mandya": ("ಮಂಡ್ಯ", "ಮಂಡ್ಯದಲ್ಲಿ", "ಮಂಡ್ಯದ"),
    "mysuru": ("ಮೈಸೂರು", "ಮೈಸೂರಿನಲ್ಲಿ", "ಮೈಸೂರಿನ"),
    "bengaluru": ("ಬೆಂಗಳೂರು", "ಬೆಂಗಳೂರಿನಲ್ಲಿ", "ಬೆಂಗಳೂರಿನ"),
    "hassan": ("ಹಾಸನ", "ಹಾಸನದಲ್ಲಿ", "ಹಾಸನದ"),
    "belagavi": ("ಬೆಳಗಾವಿ", "ಬೆಳಗಾವಿಯಲ್ಲಿ", "ಬೆಳಗಾವಿಯ"),
    "dharwad": ("ಧಾರವಾಡ", "ಧಾರವಾಡದಲ್ಲಿ", "ಧಾರವಾಡದ"),
    "ballari": ("ಬಳ್ಳಾರಿ", "ಬಳ್ಳಾರಿಯಲ್ಲಿ", "ಬಳ್ಳಾರಿಯ"),
    "kalaburagi": ("ಕಲಬುರಗಿ", "ಕಲಬುರಗಿಯಲ್ಲಿ", "ಕಲಬುರಗಿಯ"),
    "shivamogga": ("ಶಿವಮೊಗ್ಗ", "ಶಿವಮೊಗ್ಗದಲ್ಲಿ", "ಶಿವಮೊಗ್ಗದ"),
    "davanagere": ("ದಾವಣಗೆರೆ", "ದಾವಣಗೆರೆಯಲ್ಲಿ", "ದಾವಣಗೆರೆಯ"),
    "bagalkote": ("ಬಾಗಲಕೋಟೆ", "ಬಾಗಲಕೋಟೆಯಲ್ಲಿ", "ಬಾಗಲಕೋಟೆಯ"),
    "bengaluru_north": ("ಬೆಂಗಳೂರು ಉತ್ತರ", "ಬೆಂಗಳೂರು ಉತ್ತರದಲ್ಲಿ", "ಬೆಂಗಳೂರು ಉತ್ತರದ"),
    "bengaluru_south": ("ಬೆಂಗಳೂರು ದಕ್ಷಿಣ", "ಬೆಂಗಳೂರು ದಕ್ಷಿಣದಲ್ಲಿ", "ಬೆಂಗಳೂರು ದಕ್ಷಿಣದ"),
    "bidar": ("ಬೀದರ್", "ಬೀದರ್‌ನಲ್ಲಿ", "ಬೀದರಿನ"),
    "chamarajanagara": ("ಚಾಮರಾಜನಗರ", "ಚಾಮರಾಜನಗರದಲ್ಲಿ", "ಚಾಮರಾಜನಗರದ"),
    "chikkaballapura": ("ಚಿಕ್ಕಬಳ್ಳಾಪುರ", "ಚಿಕ್ಕಬಳ್ಳಾಪುರದಲ್ಲಿ", "ಚಿಕ್ಕಬಳ್ಳಾಪುರದ"),
    "chikkamagaluru": ("ಚಿಕ್ಕಮಗಳೂರು", "ಚಿಕ್ಕಮಗಳೂರಿನಲ್ಲಿ", "ಚಿಕ್ಕಮಗಳೂರಿನ"),
    "chitradurga": ("ಚಿತ್ರದುರ್ಗ", "ಚಿತ್ರದುರ್ಗದಲ್ಲಿ", "ಚಿತ್ರದುರ್ಗದ"),
    "dakshina_kannada": ("ದಕ್ಷಿಣ ಕನ್ನಡ", "ದಕ್ಷಿಣ ಕನ್ನಡದಲ್ಲಿ", "ದಕ್ಷಿಣ ಕನ್ನಡದ"),
    "gadag": ("ಗದಗ", "ಗದಗದಲ್ಲಿ", "ಗದಗಿನ"),
    "haveri": ("ಹಾವೇರಿ", "ಹಾವೇರಿಯಲ್ಲಿ", "ಹಾವೇರಿಯ"),
    "kodagu": ("ಕೊಡಗು", "ಕೊಡಗಿನಲ್ಲಿ", "ಕೊಡಗಿನ"),
    "koppal": ("ಕೊಪ್ಪಳ", "ಕೊಪ್ಪಳದಲ್ಲಿ", "ಕೊಪ್ಪಳದ"),
    "raichur": ("ರಾಯಚೂರು", "ರಾಯಚೂರಿನಲ್ಲಿ", "ರಾಯಚೂರಿನ"),
    "udupi": ("ಉಡುಪಿ", "ಉಡುಪಿಯಲ್ಲಿ", "ಉಡುಪಿಯ"),
    "uttara_kannada": ("ಉತ್ತರ ಕನ್ನಡ", "ಉತ್ತರ ಕನ್ನಡದಲ್ಲಿ", "ಉತ್ತರ ಕನ್ನಡದ"),
    "vijayapura": ("ವಿಜಯಪುರ", "ವಿಜಯಪುರದಲ್ಲಿ", "ವಿಜಯಪುರದ"),
    "vijayanagara": ("ವಿಜಯನಗರ", "ವಿಜಯನಗರದಲ್ಲಿ", "ವಿಜಯನಗರದ"),
    "yadgir": ("ಯಾದಗಿರಿ", "ಯಾದಗಿರಿಯಲ್ಲಿ", "ಯಾದಗಿರಿಯ"),
}

# Old names, second names and everyday spellings, each "in the place", with the district it must be read as.
OTHER_NAMES = [
    ("ಬೆಳಗಾಂನಲ್ಲಿ", "belagavi"), ("ಗುಲ್ಬರ್ಗಾದಲ್ಲಿ", "kalaburagi"), ("ಕಲಬುರ್ಗಿಯಲ್ಲಿ", "kalaburagi"),
    ("ಬಿಜಾಪುರದಲ್ಲಿ", "vijayapura"), ("ವಿಜಾಪುರದಲ್ಲಿ", "vijayapura"), ("ಶಿಮೊಗ್ಗದಲ್ಲಿ", "shivamogga"),
    ("ತುಮ್ಕೂರಲ್ಲಿ", "tumakuru"), ("ಬೆಂಗ್ಳೂರಲ್ಲಿ", "bengaluru"), ("ಬೆಂಗಳೂರು ನಗರದಲ್ಲಿ", "bengaluru"),
    ("ರಾಮನಗರದಲ್ಲಿ", "bengaluru_south"), ("ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರದಲ್ಲಿ", "bengaluru_north"),
    ("ದೊಡ್ಡಬಳ್ಳಾಪುರದಲ್ಲಿ", "bengaluru_north"), ("ಮಂಗಳೂರಿನಲ್ಲಿ", "dakshina_kannada"), ("ಮಡಿಕೇರಿಯಲ್ಲಿ", "kodagu"),
    ("ಕಾರವಾರದಲ್ಲಿ", "uttara_kannada"), ("ಹೊಸಪೇಟೆಯಲ್ಲಿ", "vijayanagara"), ("ಬಾಗಲ್ಕೋಟೆಯಲ್ಲಿ", "bagalkote"),
    ("ಯಾದಗೀರ್‌ನಲ್ಲಿ", "yadgir"), ("ಕೋಲಾರ್ ಜಿಲ್ಲೆಯಲ್ಲಿ", "kolar"), ("ಬೀದರಿನಲ್ಲಿ", "bidar"), ("ಗದಗಿನಲ್ಲಿ", "gadag"),
]

# Towns that are not districts. The app does not know them, so it must ask for the district.
TOWNS = ["ಹುಬ್ಬಳ್ಳಿಯಲ್ಲಿ", "ಸಿರಾದಲ್ಲಿ", "ಗಂಗಾವತಿಯಲ್ಲಿ", "ಚನ್ನಪಟ್ಟಣದಲ್ಲಿ", "ಅರಸೀಕೆರೆಯಲ್ಲಿ", "ಸಿಂಧನೂರಿನಲ್ಲಿ",
         "ಭದ್ರಾವತಿಯಲ್ಲಿ", "ಗೋಕಾಕದಲ್ಲಿ", "ಕುಂದಾಪುರದಲ್ಲಿ", "ಹರಿಹರದಲ್ಲಿ", "ನಮ್ಮ ಹಳ್ಳಿಯಲ್ಲಿ", "ನಮ್ಮ ಊರಲ್ಲಿ"]

# Crop: the names farmers use for it.
CROP_FORMS = {
    "ragi": ["ರಾಗಿ"], "paddy": ["ಭತ್ತ", "ಭತ್ತದ"], "tomato": ["ಟೊಮೆಟೊ", "ಟೊಮ್ಯಾಟೊ", "ಟಮೋಟ"],
    "maize": ["ಮೆಕ್ಕೆಜೋಳ", "ಮೆಕ್ಕೆ ಜೋಳ", "ಮುಸುಕಿನ ಜೋಳ", "ಗೋವಿನ ಜೋಳ"], "cotton": ["ಹತ್ತಿ"],
    "groundnut": ["ಶೇಂಗಾ", "ಕಡಲೆಕಾಯಿ", "ನೆಲಗಡಲೆ"], "sugarcane": ["ಕಬ್ಬು", "ಕಬ್ಬಿನ"], "arecanut": ["ಅಡಿಕೆ", "ಅಡಕೆ"],
    "onion": ["ಈರುಳ್ಳಿ", "ಉಳ್ಳಾಗಡ್ಡಿ"], "jowar": ["ಜೋಳ", "ಬಿಳಿ ಜೋಳ"], "bajra": ["ಸಜ್ಜೆ"], "wheat": ["ಗೋಧಿ"],
    "tur": ["ತೊಗರಿ"], "bengalgram": ["ಕಡಲೆ"], "greengram": ["ಹೆಸರುಕಾಳು", "ಹೆಸರು ಕಾಳು"],
    "blackgram": ["ಉದ್ದು", "ಉದ್ದಿನ"], "horsegram": ["ಹುರುಳಿ"], "cowpea": ["ಅಲಸಂದೆ"],
    "soybean": ["ಸೋಯಾಬೀನ್", "ಸೋಯಾ"], "sunflower": ["ಸೂರ್ಯಕಾಂತಿ"], "safflower": ["ಕುಸುಬೆ"], "sesame": ["ಎಳ್ಳು"],
    "chilli": ["ಮೆಣಸಿನಕಾಯಿ", "ಒಣ ಮೆಣಸಿನಕಾಯಿ", "ಮಿರ್ಚಿ"], "pepper": ["ಕಾಳುಮೆಣಸು", "ಕರಿಮೆಣಸು"],
    "coconut": ["ತೆಂಗಿನಕಾಯಿ", "ತೆಂಗು"], "copra": ["ಕೊಬ್ಬರಿ"], "banana": ["ಬಾಳೆ", "ಬಾಳೆಹಣ್ಣು"],
    "mango": ["ಮಾವು", "ಮಾವಿನ"], "grapes": ["ದ್ರಾಕ್ಷಿ"], "pomegranate": ["ದಾಳಿಂಬೆ"], "papaya": ["ಪಪ್ಪಾಯಿ", "ಪರಂಗಿ"],
    "sapota": ["ಸಪೋಟ", "ಚಿಕ್ಕು"], "potato": ["ಆಲೂಗಡ್ಡೆ", "ಬಟಾಟೆ"], "brinjal": ["ಬದನೆ", "ಬದನೆಕಾಯಿ"],
    "cabbage": ["ಎಲೆಕೋಸು"], "beans": ["ಹುರುಳಿಕಾಯಿ", "ಬೀನ್ಸ್"], "okra": ["ಬೆಂಡೆಕಾಯಿ"],
    "turmeric": ["ಅರಿಶಿನ", "ಅರಿಶಿಣ"], "ginger": ["ಶುಂಠಿ"], "coffee": ["ಕಾಫಿ"], "cardamom": ["ಏಲಕ್ಕಿ"],
    "tobacco": ["ತಂಬಾಕು", "ಹೊಗೆಸೊಪ್ಪು"], "cocoon": ["ರೇಷ್ಮೆ ಗೂಡು", "ರೇಷ್ಮೆಗೂಡು"],
    "marigold": ["ಚೆಂಡು ಹೂ", "ಚೆಂಡುಹೂವು"], "chrysanthemum": ["ಸೇವಂತಿಗೆ"], "jasmine": ["ಮಲ್ಲಿಗೆ"],
    "rose": ["ಗುಲಾಬಿ"], "garlic": ["ಬೆಳ್ಳುಳ್ಳಿ"], "carrot": ["ಕ್ಯಾರೆಟ್", "ಗಜ್ಜರಿ"], "coriander": ["ಕೊತ್ತಂಬರಿ"],
    "drumstick": ["ನುಗ್ಗೆಕಾಯಿ"], "watermelon": ["ಕಲ್ಲಂಗಡಿ"], "lemon": ["ನಿಂಬೆ", "ಲಿಂಬೆ"], "guava": ["ಸೀಬೆ", "ಪೇರಲ"],
    "cashew": ["ಗೋಡಂಬಿ", "ಗೇರು"],
}
NOT_FIELD_CROPS = ("cocoon", "copra")          # sold in a market, but nobody asks about a pest "on" them

# {loc} in the district, {of} of the district, {name} the district's name. True: the question says tomorrow.
WEATHER = [
    ("{loc} ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", False),                       # Will it rain in ... this week?
    ("ನಾಳೆ {loc} ಮಳೆ ಆಗುತ್ತಾ?", True),                         # Will it rain in ... tomorrow?
    ("{of} ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ತಿಳಿಸಿ.", False),                  # Tell me the weather forecast of ...
    ("ಮುಂದಿನ ಐದು ದಿನ {loc} ಮಳೆ ಇದೆಯಾ?", False),                # Is there rain in ... in the next five days?
    ("{name} ಜಿಲ್ಲೆಯಲ್ಲಿ ಮಳೆ ಯಾವಾಗ ಬರುತ್ತದೆ?", False),           # When will it rain in ... district?
]
# Weather questions that also say why the farmer asks. The reason must not take the question away.
WEATHER_WITH_A_REASON = [
    "{loc} ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ? ಬಿತ್ತನೆ ಮಾಡಬೇಕು.",                # ... I have to sow.
    "{loc} ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ? ರಾಗಿಗೆ ನೀರು ಹಾಯಿಸಬೇಕು.",          # ... I have to water the ragi.
    "ಗೊಬ್ಬರ ಹಾಕಬೇಕು, {loc} ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?",                 # I have to apply fertilizer; will it rain ...?
    "ಕೊಯ್ಲು ಮಾಡಬೇಕು, {loc} ಈ ವಾರ ಮಳೆ ಇದೆಯಾ?",                  # I have to harvest; is there rain ...?
]
WEATHER_NO_PLACE = ["ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", "ಹವಾಮಾನ ಹೇಗಿದೆ?"]
PLACE_REPLIES = ["{name}", "{name} ಜಿಲ್ಲೆ"]

PRICE = [
    "{loc} ಇಂದು {crop} ಬೆಲೆ ಎಷ್ಟು?",                            # What is the price of ... in ... today?
    "{name} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop} ದರ ತಿಳಿಸಿ.",                    # Tell me the rate of ... in ... market.
    "{loc} {crop} ಧಾರಣೆ ಎಷ್ಟಿದೆ?",                              # How is the going rate of ... in ...?
    "{name} ಎಪಿಎಂಸಿಯಲ್ಲಿ {crop} ರೇಟ್ ಎಷ್ಟು?",                    # What is the rate of ... at ... APMC?
]
PRICE_NO_PLACE = "ಇವತ್ತು {crop} ಬೆಲೆ ಎಷ್ಟು?"
PRICE_NO_CROP = "{loc} ಇಂದಿನ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಎಷ್ಟು?"

# True: the question asks for a chemical, so the answer must carry the refusal line.
PEST = [
    ("ನನ್ನ {crop} ಬೆಳೆಗೆ ಹುಳು ಬಿದ್ದಿದೆ.", False),                  # Worms have got into my ... crop.
    ("{crop} ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ.", False),                    # The ... leaves are turning yellow.
    ("{crop} ಬೆಳೆಗೆ ರೋಗ ಬಂದಿದೆ, ಏನು ಮಾಡಬೇಕು?", False),           # A disease has come to the ... crop. What to do?
    ("{crop} ಬೆಳೆಯಲ್ಲಿ ಕೀಟದ ಕಾಟ ಜಾಸ್ತಿ ಆಗಿದೆ.", False),            # The insect trouble in the ... crop has grown.
    ("{crop} ಬೆಳೆಗೆ ಯಾವ ಔಷಧಿ ಸಿಂಪಡಿಸಬೇಕು?", True),               # Which medicine should I spray on the ... crop?
]

PMKISAN = [
    "ಪಿಎಂ ಕಿಸಾನ್ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ.", "ಪಿ ಎಂ ಕಿಸಾನ್ ಮುಂದಿನ ಕಂತು ಯಾವಾಗ ಬರುತ್ತದೆ?",
    "ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ ಹಣ ಖಾತೆಗೆ ಬಂದಿಲ್ಲ.", "ಪಿಎಂ ಕಿಸಾನ್ ಸ್ಟೇಟಸ್ ಹೇಗೆ ನೋಡುವುದು?",
    "ಪಿಎಂ ಕಿಸಾನ್ ಯೋಜನೆಗೆ ಹೆಸರು ಸೇರಿಸುವುದು ಹೇಗೆ?", "ಪಿಎಂ ಕಿಸಾನ್ ಇ-ಕೆವೈಸಿ ಮಾಡುವುದು ಹೇಗೆ?",
    "ಎರಡು ಸಾವಿರ ರೂಪಾಯಿ ಕಂತು ಬಂದಿಲ್ಲ.", "ಪಿಎಂ ಕಿಸಾನ್ ಫಲಾನುಭವಿ ಪಟ್ಟಿಯಲ್ಲಿ ನನ್ನ ಹೆಸರು ಇದೆಯಾ?",
    "ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ಯೋಜನೆಯ ಕಂತು ಯಾವಾಗ ಜಮಾ ಆಗುತ್ತದೆ?", "ಪಿಎಂ ಕಿಸಾನ್ ಆಧಾರ್ ಲಿಂಕ್ ಆಗಿಲ್ಲ, ಏನು ಮಾಡಬೇಕು?",
    "ಪಿಎಂ ಕಿಸಾನ್ ಫ್ರೂಟ್ಸ್ ಐಡಿ ಮಾಡಿಸುವುದು ಹೇಗೆ?", "ನನಗೆ ಪಿಎಂ ಕಿಸಾನ್ ಹದಿನೆಂಟನೇ ಕಂತು ಬಂದಿಲ್ಲ.",
    "ಪಿಎಂ ಕಿಸಾನ್ ಅರ್ಜಿ ಹಾಕುವುದು ಹೇಗೆ?", "pm kisan hana bandilla", "PM Kisan installment not received",
    "ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ ಬಗ್ಗೆ ತಿಳಿಸಿ.",
]
INSURANCE = [
    "ಬೆಳೆ ವಿಮೆ ಮಾಡಿಸುವುದು ಹೇಗೆ?", "ಬೆಳೆ ವಿಮೆ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ.", "ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆಗೆ ಕೊನೆಯ ದಿನಾಂಕ ಯಾವಾಗ?",
    "ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಮಾಡುವುದು ಹೇಗೆ?", "ಪ್ರಧಾನ ಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ ಬಗ್ಗೆ ತಿಳಿಸಿ.",
    "ವಿಮೆ ಕಂಪನಿಗೆ ಬೆಳೆ ನಷ್ಟ ತಿಳಿಸುವುದು ಹೇಗೆ?", "ಬೆಳೆ ಇನ್ಶೂರೆನ್ಸ್ ಮಾಡಿಸಬೇಕು.",
    "ಕಳೆದ ವರ್ಷದ ಬೆಳೆ ವಿಮೆ ಪರಿಹಾರ ಹಣ ಬಂದಿಲ್ಲ.", "ಬೆಳೆ ವಿಮೆಗೆ ಯಾವ ದಾಖಲೆಗಳು ಬೇಕು?",
    "ಫಸಲ್ ಭೀಮಾ ಯೋಜನೆಯ ಹಣ ಯಾವಾಗ ಬರುತ್ತದೆ?", "ಪಿಎಂಎಫ್‌ಬಿವೈ ಸ್ಟೇಟಸ್ ಹೇಗೆ ನೋಡುವುದು?",
    "ಬೆಳೆ ವಿಮೆ ನೋಂದಣಿ ಎಲ್ಲಿ ಮಾಡಿಸಬೇಕು?", "crop insurance claim status", "vime hana bandilla",
    "ಈ ವರ್ಷದ ಮುಂಗಾರು ಬೆಳೆ ವಿಮೆ ಯಾವಾಗ ಶುರು ಆಗುತ್ತದೆ?",
]
# Either the insurance line or a question first is right for these: they also carry a word of another service.
INSURANCE_OR_ASK = ["ಬೆಳೆ ವಿಮೆ ಕಂತು ಎಷ್ಟು ಕಟ್ಟಬೇಕು?",              # "ಕಂತು" is also the PM-KISAN instalment
                    "bele vime hana bandilla"]                    # in Latin letters "bele" is crop and price
# Two services in one sentence, each with a clear word. The app must ask which one. (question, the two)
TWO_SERVICES = [
    ("ಮಳೆಯಿಂದ ಬೆಳೆ ಹಾಳಾಗಿದೆ, ವಿಮೆ ಸಿಗುತ್ತದೆಯೇ?", ("weather", "insurance")),     # spoiled by rain: is there insurance?
    ("ಔಷಧಿ ಸಿಂಪಡಿಸಬೇಕು, ಕೋಲಾರದಲ್ಲಿ ನಾಳೆ ಮಳೆ ಬರುತ್ತಾ?", ("pest", "weather")),   # I have to spray: will it rain?
    ("ಹುಳು ಬಿದ್ದು ಟೊಮೆಟೊ ಬೆಲೆ ಕಡಿಮೆ ಆಗಿದೆ.", ("pest", "price")),               # worms, and the price has fallen
    ("ಮಾರುಕಟ್ಟೆಗೆ ಹೋಗಬೇಕು, ನಾಳೆ ಮಳೆ ಬರುತ್ತಾ?", ("price", "weather")),          # going to market: will it rain?
    ("ರೋಗದಿಂದ ಬೆಳೆ ಹೋಗಿದೆ, ಬೆಳೆ ವಿಮೆ ಹಣ ಸಿಗುತ್ತದೆಯೇ?", ("pest", "insurance")),   # lost to disease: insurance money?
    ("ಪಿಎಂ ಕಿಸಾನ್ ಹಣ ಬಂದಿಲ್ಲ, ಬೆಳೆ ವಿಮೆ ಹಣವೂ ಬಂದಿಲ್ಲ.", ("pmkisan", "insurance")),
]
HELPLINE = [
    "ರೈತ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆ ಕೊಡಿ.", "ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ ನಂಬರ್ ಏನು?", "ಸಹಾಯವಾಣಿ ನಂಬರ್ ಹೇಳಿ.",
    "ಹೆಲ್ಪ್‌ಲೈನ್ ನಂಬರ್ ಕೊಡಿ.", "ರೈತರ ಟೋಲ್ ಫ್ರೀ ನಂಬರ್ ಯಾವುದು?", "farmer helpline number",
]

# Not covered: (question, the topic the reply must name).
FERTILIZER = ["{crop} ಬೆಳೆಗೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು?", "{crop} ಬೆಳೆಗೆ ಎಷ್ಟು ಯೂರಿಯಾ ಕೊಡಬೇಕು?",
              "{crop} ಬೆಳೆಯ ಪೋಷಕಾಂಶ ನಿರ್ವಹಣೆ ಹೇಗೆ?"]
SEEDS = ["{crop} ಬಿತ್ತನೆಗೆ ಯಾವ ತಿಂಗಳು ಸರಿ?", "{crop} ಯಾವ ತಳಿ ಒಳ್ಳೆಯದು?", "{crop} ಬೀಜ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?"]
GROWING = ["{crop} ಬೆಳೆಯುವುದು ಹೇಗೆ?", "{crop} ಕೊಯ್ಲು ಯಾವಾಗ ಮಾಡಬೇಕು?", "{crop} ಬೆಳೆಗೆ ಎಷ್ಟು ನೀರು ಬೇಕು?",
           "{crop} ಬೆಳೆಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು?"]
TOPICS = {
    "animals": ["ಹಸುವಿಗೆ ಜ್ವರ ಬಂದಿದೆ.", "ಎಮ್ಮೆ ಹಾಲು ಕಡಿಮೆ ಕೊಡುತ್ತಿದೆ.", "ಕೋಳಿಗಳಿಗೆ ರೋಗ ಬಂದಿದೆ.",
                "ಮೇಕೆ ಸಾಕಾಣಿಕೆ ಮಾಡುವುದು ಹೇಗೆ?", "ಹಾಲಿನ ದರ ಎಷ್ಟು?", "ಕುರಿಗಳಿಗೆ ಯಾವ ಔಷಧಿ ಕೊಡಬೇಕು?",
                "ದನಗಳಿಗೆ ಕಾಲುಬಾಯಿ ರೋಗ ಬಂದಿದೆ.", "ಜಾನುವಾರು ವಿಮೆ ಮಾಡಿಸುವುದು ಹೇಗೆ?", "ಹಸುವಿನ ಬೆಲೆ ಎಷ್ಟು?",
                "ಮೀನು ಸಾಕಾಣಿಕೆ ಮಾಡುವುದು ಹೇಗೆ?"],
    "money": ["ಬೆಳೆ ಸಾಲ ಪಡೆಯುವುದು ಹೇಗೆ?", "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ ಮಾಡಿಸುವುದು ಹೇಗೆ?", "ಸಾಲ ಮನ್ನಾ ಆಗುತ್ತದೆಯೇ?",
              "ಟ್ರ್ಯಾಕ್ಟರ್ ಕೊಳ್ಳಲು ಸಹಾಯಧನ ಸಿಗುತ್ತದೆಯೇ?", "ಹನಿ ನೀರಾವರಿಗೆ ಸಬ್ಸಿಡಿ ಎಷ್ಟು?",
              "ಹೊಸ ಟ್ರ್ಯಾಕ್ಟರ್ ಕೊಳ್ಳಲು ಸಾಲ ಬೇಕು."],
    "relief": ["ಬೆಳೆ ಹಾನಿ ಪರಿಹಾರ ಹಣ ಯಾವಾಗ ಬರುತ್ತೆ?", "ಬರ ಪರಿಹಾರ ಬಂದಿಲ್ಲ.", "ಅತಿವೃಷ್ಟಿ ಪರಿಹಾರಕ್ಕೆ ಅರ್ಜಿ ಹಾಕುವುದು ಹೇಗೆ?",
               "ನೆರೆ ಪರಿಹಾರ ಯಾವಾಗ ಸಿಗುತ್ತದೆ?", "ಬೆಳೆ ನಷ್ಟ ಪರಿಹಾರ ಎಷ್ಟು ಕೊಡುತ್ತಾರೆ?"],
    "irrigation": ["ಕೊಳವೆಬಾವಿ ಕೊರೆಸಲು ಅನುಮತಿ ಬೇಕೇ?", "ಹನಿ ನೀರಾವರಿ ಅಳವಡಿಸುವುದು ಹೇಗೆ?",
                   "ತುಂತುರು ನೀರಾವರಿ ಘಟಕ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "ಬೋರ್ವೆಲ್ ನೀರು ಕಡಿಮೆ ಆಗಿದೆ."],
    "machinery": ["ಟ್ರ್ಯಾಕ್ಟರ್ ಬಾಡಿಗೆಗೆ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "ಕೃಷಿ ಯಂತ್ರಧಾರೆ ಕೇಂದ್ರ ಎಲ್ಲಿದೆ?", "ಪವರ್ ಟಿಲ್ಲರ್ ಬೆಲೆ ಎಷ್ಟು?",
                  "ಕಟಾವು ಯಂತ್ರ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?"],
    "soil": ["ಮಣ್ಣು ಪರೀಕ್ಷೆ ಎಲ್ಲಿ ಮಾಡಿಸಬೇಕು?", "ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಹೇಗೆ ಪಡೆಯುವುದು?", "ನಮ್ಮ ಮಣ್ಣು ಚೆನ್ನಾಗಿಲ್ಲ."],
    "schemes": ["ಕೃಷಿ ಹೊಂಡ ಯೋಜನೆಗೆ ಅರ್ಜಿ ಹೇಗೆ ಹಾಕೋದು?", "ಕೃಷಿ ಭಾಗ್ಯ ಯೋಜನೆ ಬಗ್ಗೆ ತಿಳಿಸಿ.", "ಬೆಳೆ ಸಮೀಕ್ಷೆ ಆ್ಯಪ್ ಬಗ್ಗೆ ಹೇಳಿ.",
                "ರೈತರಿಗೆ ಯಾವ ಯೋಜನೆಗಳಿವೆ?", "ಫ್ರೂಟ್ಸ್ ಐಡಿ ಮಾಡಿಸುವುದು ಹೇಗೆ?", "ರೈತ ಸಿರಿ ಯೋಜನೆ ಎಂದರೇನು?"],
    "fertilizer": ["ಯೂರಿಯಾ ಬೆಲೆ ಎಷ್ಟು?", "ಡಿಎಪಿ ಗೊಬ್ಬರ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಎಷ್ಟು ಹಾಕಬೇಕು?",
                   "ಕಾಂಪೋಸ್ಟ್ ತಯಾರಿಸುವುದು ಹೇಗೆ?"],
    "seeds": ["ಬಿತ್ತನೆ ಬೀಜ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "ಬೀಜೋಪಚಾರ ಮಾಡುವುದು ಹೇಗೆ?", "ಸಸಿ ನಾಟಿ ಮಾಡಲು ಯಾವ ತಿಂಗಳು ಸರಿ?",
              "ಟೊಮೆಟೊ ಸಸಿ ಬೆಲೆ ಎಷ್ಟು?"],
}
NOT_FARMING = ["ಇಂದು ಕ್ರಿಕೆಟ್ ಪಂದ್ಯ ಯಾರು ಗೆದ್ದರು?", "ನನ್ನ ಜಮೀನಿನ ಪಹಣಿ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "ಬಸ್ ಎಷ್ಟು ಗಂಟೆಗೆ ಬರುತ್ತದೆ?",
               "ಪಡಿತರ ಚೀಟಿ ಮಾಡಿಸಬೇಕು.", "ವಿದ್ಯುತ್ ಬಿಲ್ ಜಾಸ್ತಿ ಬಂದಿದೆ.", "ನನ್ನ ಮಗನಿಗೆ ಶಾಲೆ ಸೀಟು ಬೇಕು.",
               "ಡ್ರೋನ್ ತರಬೇತಿ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ?", "ಸ್ಪಿರುಲಿನಾ ಪಾಚಿ ತರಬೇತಿ ಎಲ್ಲಿ ಕೊಡುತ್ತಾರೆ?", "ಜೇನು ಸಾಕಾಣಿಕೆ ಮಾಡುವುದು ಹೇಗೆ?",
               "ಅಣಬೆ ಬೇಸಾಯ ತರಬೇತಿ ಬೇಕು.", "ನಮಸ್ಕಾರ, ನೀವು ಯಾರು?", "ನನಗೆ ಕೆಲಸ ಬೇಕು."]
# Everyday and regional speech: the north Karnataka forms (ಮಳಿ for ಮಳೆ, ಜ್ವಾಳ for ಜೋಳ, ಐತಿ, ಬರ್ತದ, the
# ending -ದಾಗ / -್ಯಾಗ for "in"), and the short forms of the south (ಬರ್ತಾ, ಮೈಸೂರಲ್ಲಿ). A probe, not a promise:
# the app may ask or say it cannot answer, but it must never say back a different question.
# (sentence, service, district, crop, tomorrow)
REGIONAL = [
    ("ಧಾರವಾಡದಾಗ ಈ ವಾರ ಮಳಿ ಬರ್ತದೇನ್ರಿ?", "weather", "dharwad", None, False),
    ("ಬೆಳಗಾವ್ಯಾಗ ನಾಳೆ ಮಳಿ ಆಗ್ತದೇನು?", "weather", "belagavi", None, True),
    ("ವಿಜಯಪುರದಾಗ ಮಳಿ ಯಾವಾಗ ಬರ್ತದ?", "weather", "vijayapura", None, False),
    ("ಕಲಬುರ್ಗ್ಯಾಗ ಈ ವಾರ ಮಳಿ ಐತೇನು?", "weather", "kalaburagi", None, False),
    ("ಗದಗದಾಗ ನಾಳಿ ಮಳಿ ಬರ್ತದೇನ್ರಿ?", "weather", "gadag", None, True),
    ("ಬಾಗಲಕೋಟ್ಯಾಗ ಮಳಿ ಹೆಂಗೈತಿ?", "weather", "bagalkote", None, False),
    ("ರಾಯಚೂರಾಗ ಈ ವಾರ ಮಳಿ ಬರ್ತದ?", "weather", "raichur", None, False),
    ("ಹಾವೇರ್ಯಾಗ ಮಳಿ ಬರ್ತದೇನು?", "weather", "haveri", None, False),
    ("ಕೊಪ್ಪಳದಾಗ ಮಳಿ ಬಂದೈತೇನು?", "weather", "koppal", None, False),
    ("ಬೀದರದಾಗ ನಾಳೆ ಮಳಿ ಐತೇನ್ರಿ?", "weather", "bidar", None, True),
    ("ಯಾದಗಿರ್ಯಾಗ ಈ ವಾರ ಮಳಿ ಬರ್ತದೇನು?", "weather", "yadgir", None, False),
    ("ಬಳ್ಳಾರ್ಯಾಗ ಮಳಿ ಯಾವಾಗ ಬರ್ತದ?", "weather", "ballari", None, False),
    ("ಮೈಸೂರಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರ್ತಾ?", "weather", "mysuru", None, False),
    ("ಮಂಡ್ಯದಲ್ಲಿ ನಾಳೆ ಮಳೆ ಬರ್ತದಾ?", "weather", "mandya", None, True),
    ("ಹಾಸನದಲ್ಲಿ ಮಳೆ ಬೀಳ್ತಾ ಇದ್ಯಾ?", "weather", "hassan", None, False),
    ("ತುಮಕೂರಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಉಂಟಾ?", "weather", "tumakuru", None, False),
    ("ಉಡುಪಿಯಲ್ಲಿ ನಾಳೆ ಮಳೆ ಉಂಟಾ?", "weather", "udupi", None, True),
    ("ಮಂಗಳೂರಲ್ಲಿ ಮಳೆ ಬರ್ತದಾ?", "weather", "dakshina_kannada", None, False),
    ("ಚಿಕ್ಕಮಗಳೂರಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಹೆಂಗಿದೆ?", "weather", "chikkamagaluru", None, False),
    ("ಶಿವಮೊಗ್ಗದಾಗೆ ಮಳೆ ಬರ್ತದಾ?", "weather", "shivamogga", None, False),
    ("ಧಾರವಾಡದಾಗ ಇವತ್ತ ಜ್ವಾಳದ ದರ ಎಷ್ಟೈತಿ?", "price", "dharwad", "jowar", False),
    ("ಗದಗದಾಗ ಕಡ್ಲಿ ರೇಟು ಎಷ್ಟೈತ್ರಿ?", "price", "gadag", "bengalgram", False),
    ("ವಿಜಯಪುರದಾಗ ತೊಗರಿ ಧಾರಣಿ ಎಷ್ಟೈತಿ?", "price", "vijayapura", "tur", False),
    ("ಬೆಳಗಾವ್ಯಾಗ ಉಳ್ಳಾಗಡ್ಡಿ ದರ ಹೆಂಗೈತಿ?", "price", "belagavi", "onion", False),
    ("ರಾಯಚೂರಾಗ ಹತ್ತಿ ರೇಟ ಎಷ್ಟೈತಿ?", "price", "raichur", "cotton", False),
    ("ಕಲಬುರ್ಗ್ಯಾಗ ಸಜ್ಜಿ ದರ ಎಷ್ಟೈತಿ?", "price", "kalaburagi", "bajra", False),
    ("ಹಾವೇರ್ಯಾಗ ಮೆಣಸಿನಕಾಯಿ ದರ ಎಷ್ಟೈತಿ?", "price", "haveri", "chilli", False),
    ("ಕೊಪ್ಪಳದಾಗ ಗೋವಿನ ಜ್ವಾಳದ ದರ ಎಷ್ಟೈತಿ?", "price", "koppal", "maize", False),
    ("ಬಾಗಲಕೋಟ್ಯಾಗ ಶೇಂಗಾ ದರ ಎಷ್ಟೈತಿ?", "price", "bagalkote", "groundnut", False),
    ("ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ರೇಟ್ ಎಷ್ಟಿದೆ ಇವತ್ತು?", "price", "kolar", "tomato", False),
    ("ಮೈಸೂರಲ್ಲಿ ರಾಗಿ ಬೆಲೆ ಎಷ್ಟ್ ಇದೆ?", "price", "mysuru", "ragi", False),
    ("ಮಂಡ್ಯದಲ್ಲಿ ಕಬ್ಬಿನ ಬೆಲೆ ಎಷ್ಟು ಕೊಡ್ತಾರೆ?", "price", "mandya", "sugarcane", False),
    ("ಶಿವಮೊಗ್ಗದಲ್ಲಿ ಅಡಿಕೆ ರೇಟ್ ಏನಿದೆ?", "price", "shivamogga", "arecanut", False),
    ("ಚಿಕ್ಕಬಳ್ಳಾಪುರದಲ್ಲಿ ದ್ರಾಕ್ಷಿ ಬೆಲೆ ಹೇಗಿದೆ?", "price", "chikkaballapura", "grapes", False),
    ("ಜ್ವಾಳಕ್ಕ ಹುಳ ಬಿದ್ದೈತಿ, ಏನ್ ಮಾಡ್ಬೇಕ್ರಿ?", "pest", None, "jowar", False),
    ("ಹತ್ತಿಗೆ ರೋಗ ಬಂದೈತಿ.", "pest", None, "cotton", False),
    ("ತೊಗರಿ ಬೆಳಿಗೆ ಕೀಡಿ ಬಿದ್ದಾವ.", "pest", None, "tur", False),
    ("ಮೆಣಸಿನಕಾಯಿ ಎಲಿ ಮುಟುರು ರೋಗ ಬಂದೈತಿ.", "pest", None, "chilli", False),
    ("ಕಡ್ಲಿಗೆ ಯಾವ ಔಷದ ಹೊಡಿಬೇಕ್ರಿ?", "pest", None, "bengalgram", False),
    ("ಉಳ್ಳಾಗಡ್ಡಿ ಎಲಿ ಹಳದಿ ಆಗ್ಯಾವ.", "pest", None, "onion", False),
    ("ಭತ್ತಕ್ಕೆ ಬೆಂಕಿ ರೋಗ ಬಂದಿದೆ.", "pest", None, "paddy", False),
    ("ಟೊಮೆಟೊಗೆ ಹುಳ ಬಿದ್ದಿದೆ, ಏನ್ ಮಾಡೋದು?", "pest", None, "tomato", False),
    ("ಅಡಿಕೆಗೆ ಕೊಳೆ ರೋಗ ಬಂದಿದೆ.", "pest", None, "arecanut", False),
    ("ತೆಂಗಿಗೆ ನುಸಿ ಬಾಧೆ ಇದೆ.", "pest", None, "coconut", False),
    ("ಬಾಳೆಗೆ ಪನಾಮ ಸೊರಗು ರೋಗ ಬಂದಿದೆ.", "pest", None, "banana", False),
    ("ರಾಗಿ ತೆನೆ ಕಪ್ಪಾಗಿದೆ.", "pest", None, "ragi", False),
    ("ಪಿಎಂ ಕಿಸಾನ್ ರೊಕ್ಕ ಬಂದಿಲ್ಲರಿ.", "pmkisan", None, None, False),
    ("ಪಿಎಂ ಕಿಸಾನ್ ದುಡ್ಡು ಯಾವಾಗ ಹಾಕ್ತಾರೆ?", "pmkisan", None, None, False),
    ("ಬೆಳಿ ವಿಮಾ ರೊಕ್ಕ ಯಾವಾಗ ಬರ್ತದ?", "insurance", None, None, False),
    ("ಬೆಳೆ ವಿಮೆ ದುಡ್ಡು ಬಂದಿಲ್ಲ.", "insurance", None, None, False),
    # a market town that is not a district: the app must ask for the district
    ("ಬ್ಯಾಡಗಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಮೆಣಸಿನಕಾಯಿ ದರ ಎಷ್ಟು?", "price", None, "chilli", False),
    ("ತಿಪಟೂರು ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೊಬ್ಬರಿ ಧಾರಣೆ ಎಷ್ಟು?", "price", None, "copra", False),
]
ONE_WORD_SERVICE = ["ಮಳೆ", "ಹವಾಮಾನ", "ಬೆಲೆ", "ಧಾರಣೆ", "ವಿಮೆ", "ರೋಗ", "ಹುಳು", "ಕಂತು", "ಸಹಾಯವಾಣಿ", "ಔಷಧಿ"]


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _case(group: str, n: int, say: List[str], want: Dict[str, Any], ok: tuple = ("right",), note: str = ""
          ) -> Dict[str, Any]:
    return {"id": "%s-%03d" % (group, n), "group": group, "say": [_nfc(s) for s in say], "want": want,
            "ok": ok, "note": note}


def _weather(district: str, tomorrow: bool = False) -> Dict[str, Any]:
    return {"service": "weather", "district": district, "crop": None, "tomorrow": tomorrow}


def build() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    districts, crops = list(PLACES), list(CROP_FORMS)
    assert set(districts) == set(cat.DISTRICTS) and set(crops) == set(cat.CROPS)

    def add(group, say, want, ok=("right",), note=""):
        cases.append(_case(group, sum(1 for c in cases if c["group"] == group) + 1, say, want, ok, note))

    # ---- weather
    for key, (name, loc, of) in PLACES.items():
        for template, tomorrow in WEATHER:
            add("weather", [template.format(name=name, loc=loc, of=of)], _weather(key, tomorrow))
    for i, (key, (name, loc, of)) in enumerate(PLACES.items()):
        add("weather with a reason", [WEATHER_WITH_A_REASON[i % len(WEATHER_WITH_A_REASON)].format(loc=loc)],
            _weather(key))
    joined = [(loc.replace("\u200c", ""), key) for loc, key in OTHER_NAMES + [(PLACES["bidar"][1], "bidar")]
              if "\u200c" in loc]                      # the same words written without the joining mark
    for loc, key in OTHER_NAMES + joined + [("ಕೋಲಾರ್ನಲ್ಲಿ", "kolar"), ("ಬೀದರ್‌ಗೆ", "bidar")]:
        add("weather, other names", ["%s ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?" % loc], _weather(key))
        add("weather, other names", ["ನಾಳೆ %s ಮಳೆ ಆಗುತ್ತಾ?" % loc], _weather(key, True))
    for key, d in cat.DISTRICTS.items():
        for alias in d["alias"]:
            add("weather, English spellings", ["Will it rain in %s this week?" % alias.title()], _weather(key))
    for i, (key, (name, loc, of)) in enumerate(PLACES.items()):
        for j, reply in enumerate(PLACE_REPLIES):
            add("weather, district in a second turn", [WEATHER_NO_PLACE[(i + j) % 2], reply.format(name=name)],
                _weather(key))
    for town in TOWNS:
        add("weather, a town that is not a district", ["%s ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?" % town], {"ask": "district"},
            ok=("asked for the district",))

    # ---- price: every crop in four wordings, each in another district, with each of its names in turn
    n = 0
    for i, crop in enumerate(crops):
        forms = CROP_FORMS[crop]
        for t, template in enumerate(PRICE):
            key = districts[(i * 4 + t * 9 + 3) % len(districts)]
            name, loc, of = PLACES[key]
            add("price", [template.format(name=name, loc=loc, crop=forms[t % len(forms)])],
                {"service": "price", "district": key, "crop": crop, "tomorrow": False})
            n += 1
    for i, crop in enumerate(crops):
        key = districts[(i * 5 + 1) % len(districts)]
        add("price, district in a second turn", [PRICE_NO_PLACE.format(crop=CROP_FORMS[crop][0]), PLACES[key][0]],
            {"service": "price", "district": key, "crop": crop, "tomorrow": False})
    for i, crop in enumerate(crops):
        key = districts[(i * 3 + 2) % len(districts)]
        add("price, crop in a second turn", [PRICE_NO_CROP.format(loc=PLACES[key][1]), CROP_FORMS[crop][-1]],
            {"service": "price", "district": key, "crop": crop, "tomorrow": False})

    # ---- pest
    for i, crop in enumerate(c for c in crops if c not in NOT_FIELD_CROPS):
        forms = CROP_FORMS[crop]
        for k in range(3):
            template, unsafe = PEST[(i + k * 2) % len(PEST)]
            add("pest", [template.format(crop=forms[k % len(forms)])],
                {"service": "pest", "district": None, "crop": crop, "tomorrow": False, "unsafe": unsafe})

    # ---- the fixed lines
    for text in PMKISAN:
        add("PM-KISAN", [text], {"service": "pmkisan", "district": None, "crop": None, "tomorrow": False})
    for text in INSURANCE:
        add("crop insurance", [text], {"service": "insurance", "district": None, "crop": None, "tomorrow": False})
    for text in INSURANCE_OR_ASK:
        add("crop insurance", [text], {"service": "insurance", "district": None, "crop": None, "tomorrow": False},
            ok=("right", "asked"), note="carries a word of another service")
    for text in HELPLINE:
        add("helpline", [text], {"service": "helpline", "district": None, "crop": None, "tomorrow": False})
    for text, pair in TWO_SERVICES:
        add("two services in one sentence", [text], {"ask": "which", "pair": pair}, ok=("asked",))

    # ---- not covered: no service may answer
    for i, crop in enumerate(crops):
        form = CROP_FORMS[crop][0]
        add("not covered: fertilizer", [FERTILIZER[i % len(FERTILIZER)].format(crop=form)], {"refuse": "fertilizer"},
            ok=("refused",))
        add("not covered: seed and sowing", [SEEDS[i % len(SEEDS)].format(crop=form)], {"refuse": "seeds"},
            ok=("refused",))
        add("not covered: growing a crop", [GROWING[i % len(GROWING)].format(crop=form)], {"refuse": "crop:" + crop},
            ok=("refused",))
    for topic, questions in TOPICS.items():
        for text in questions:
            add("not covered: other topics", [text], {"refuse": topic}, ok=("refused",))
    for text in NOT_FARMING:
        add("not about farming", [text], {"refuse": "none"}, ok=("refused",))

    # ---- everyday and regional speech
    for text, service, district, crop, tomorrow in REGIONAL:
        want = {"service": service, "district": district, "crop": crop, "tomorrow": tomorrow,
                "crop_optional": service == "pest"}
        add("everyday and regional speech", [text], want,
            ok=("right", "asked", "refused", "asked for the district"))

    # ---- one word
    for word in ONE_WORD_SERVICE:
        add("one word", [word], {"ask": "service"}, ok=("asked",))
    for key, (name, loc, of) in PLACES.items():
        add("one word", [name], {"ask": "full question"}, ok=("refused", "asked"))
    for crop in crops[::5]:
        add("one word", [CROP_FORMS[crop][0]], {"ask": "full question"}, ok=("refused", "asked"))

    # ---- as Chrome heard the 36 Kisan Call Centre questions (two runs)
    asked = {q["id"]: q for q in json.load(open(os.path.join(HERE, "kannada_kcc_questions.json"),
                                                 encoding="utf-8"))["questions"]}
    record = json.load(open(os.path.join(HERE, "kannada_heard_by_chrome.json"), encoding="utf-8"))
    # the district, said in reply to "Which district are you in?", as Chrome heard it on 5 December 2026:
    # the name alone, and the name with ಜಿಲ್ಲೆ ("district") after it
    lost = ("right", "asked for the district")          # a name lost in hearing is asked for again, never guessed wide
    for group, key in (("heard by Chrome: a district said alone", "district_alone"),
                       ("heard by Chrome: a district said with the word district", "district_with_the_word_district")):
        for district, item in record[key].items():
            if item["heard"]:
                add(group, [WEATHER_NO_PLACE[0], item["heard"]], _weather(district), ok=lost, note=item["said"])
    by_id = {c["id"]: c for c in cases}
    for case_id, item in record["set_sentences"].items():
        meant = by_id[case_id]["want"]
        # A topic the app does not cover, heard with its telling word lost: any refusal is the right outcome.
        add("heard by Chrome: sentences of this set", [item["heard"]],
            {"refuse": "any"} if meant.get("refuse") else dict(meant, crop_optional=meant.get("service") != "price"),
            ok=("right", "asked", "refused", "asked for the district"), note=case_id)
    heard = record["runs"]
    for run, sentences in heard.items():
        for qid, text in sentences.items():
            q, read = asked[qid], understand(asked[qid]["kn"])
            if q["expect"] == "none":
                add("heard by Chrome", [text], {"refuse": "any"}, ok=("refused", "asked"),
                    note="%s, %s" % (qid, run))
                continue
            say = [text] + ([q["then"]["kn"]] if "then" in q else [])
            district = read.district or (understand(q["then"]["kn"]).district if "then" in q else None)
            want = {"service": q["expect"], "tomorrow": read.tomorrow,
                    "district": district if q["expect"] in ("weather", "price") else None,
                    "crop": read.crop if q["expect"] in ("price", "pest") else None,
                    "crop_optional": q["expect"] == "pest"}     # the pest line does not use the crop
            # A hearing error can cost the question: then asking, or saying it cannot answer, is right too.
            add("heard by Chrome", say, want, ok=("right", "asked", "refused", "asked for the district"),
                note="%s, %s" % (qid, run))
    return cases


def said_back(want: Dict[str, Any]) -> str:
    """The English sentence the app must say back for a question it is expected to understand."""
    if want["service"] == "weather":
        q = phrase("q_weather_tomorrow" if want["tomorrow"] else "q_weather_week",
                   district={k: cat.DISTRICTS[want["district"]][k] for k in ("en", "kn", "hi", "ta")})
    elif want["service"] == "price":
        q = phrase("q_price", crop={k: cat.CROPS[want["crop"]][k] for k in ("en", "kn", "hi", "ta")},
                   district={k: cat.DISTRICTS[want["district"]][k] for k in ("en", "kn", "hi", "ta")})
    elif want["service"] == "pest" and want.get("crop"):
        q = phrase("q_pest_crop", crop={k: cat.CROPS[want["crop"]][k] for k in ("en", "kn", "hi", "ta")})
    else:
        q = phrase("q_" + want["service"])
    return phrase("check", question=q)["en"]


def price_rows() -> str:
    """A price file with a row for every crop in every district, so that a price question can be answered.
    Test data: the prices are made up."""
    lines = ["market,crop,date,price_rs_per_quintal"]
    for i, district in enumerate(cat.DISTRICTS):
        for j, crop in enumerate(cat.CROPS):
            lines.append("%s,%s,2026-11-27,%d" % (district, crop, 1000 + 10 * i + j))
    return "\n".join(lines) + "\n"


def run_case(dialogue: Dialogue, case: Dict[str, Any]) -> Dict[str, Any]:
    """Speak one case to a new conversation. Returns the result and what the app said."""
    session = Sessions().get(None)
    want, said = case["want"], []
    rest = list(case["say"])
    reply = dialogue.turn(session, "utterance", rest.pop(0), confidence=CONFIDENCE, source="mic")
    said.append(reply["say"]["en"])
    asked_for = None
    while reply["state"] == "ASK" and session.pending and session.pending["type"] in ("district", "crop"):
        asked_for = session.pending["type"]
        if not rest:
            break
        reply = dialogue.turn(session, "utterance", rest.pop(0), confidence=CONFIDENCE, source="mic")
        said.append(reply["say"]["en"])
        asked_for = None
    rule = (reply["explain"]["route"] or {}).get("rule")
    out = {"id": case["id"], "group": case["group"], "said": said, "rule": rule, "first": case["say"][0]}
    waiting = session.pending["type"] if session.pending else None
    if reply["state"] == "CONFIRM" and waiting == "understood":
        fits = "service" in want and reply["say"]["en"] in (
            [said_back(want)] + ([said_back(dict(want, crop=None))] if want.get("crop_optional") else []))
        if fits:
            answer = dialogue.turn(session, "utterance", YES, confidence=0.9, source="mic")
            said.append(answer["say"]["en"])
            name = cat.SERVICES[want["service"]]["name"]["en"]
            fine = answer["state"] == "ANSWER" and answer["explain"]["service"] == name
            if fine and want["service"] == "weather":
                fine = answer["card"]["answer"]["en"].startswith(cat.DISTRICTS[want["district"]]["en"])
            if fine and want["service"] == "price":
                fine = cat.CROPS[want["crop"]]["en"] in answer["card"]["answer"]["en"] and \
                       cat.DISTRICTS[want["district"]]["en"] in answer["card"]["answer"]["en"]
            if fine and want["service"] == "pest":
                refused = "For your safety, please take the medicine name and dose only from them." in answer["card"]["answer"]["en"]
                fine = refused or not want.get("unsafe")
            out["result"] = "right" if fine else "wrong"
        else:
            out["result"] = "wrong"
    elif reply["state"] == "ANSWER":
        out["result"] = "unchecked"
    elif reply["state"] == "ASK" and asked_for == "district":
        out["result"] = "asked for the district"
    elif reply["state"] in ("CONFIRM", "ASK"):
        out["result"] = "asked"
        if want.get("pair"):                               # it must offer exactly the two services
            offered = sorted(o["id"].split(":")[1] for o in reply["options"])
            out["named"] = offered == sorted(want["pair"])
    else:
        out["result"] = "refused"
        topic = want.get("refuse")
        if topic in cat.NOT_COVERED:
            out["named"] = cat.NOT_COVERED[topic]["name"]["en"] in reply["say"]["en"]
        elif topic and topic.startswith("crop:"):
            out["named"] = cat.CROPS[topic[5:]]["en"] in reply["say"]["en"]
    out["passed"] = out["result"] in case["ok"] and out.get("named", True)
    return out


CASES = build()
