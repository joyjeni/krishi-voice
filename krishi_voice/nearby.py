"""Sellers nearby: a small business that sells fresh fruit, vegetables or flowers says what it is selling, and
buyers close by can see it.

Someone who grows or sells fresh produce is often not found by the people who would buy it, though they sit
fifty metres away. The seller cannot be asked to type a listing and keep it up to date. Here the seller says
one sentence, in Kannada, Hindi, Tamil or English, and that is the listing.

The rules
  1. Only a sentence that says, in the first person, "I am selling ..." is an offer. A question never is.
  2. The offer is said back, and it is listed only after a yes. Typed or spoken makes no difference here: a
     listing shows where the seller is, so the seller is always asked first.
  3. The place is the phone's own location at the moment of the yes. Without it nothing is listed.
  4. A listing holds the item, the price as it was said, the place and the time. It ends by itself after
     LISTING_HOURS, and the seller can end it sooner. Nothing else about the seller is kept: no name, no number.
  5. A buyer's place is used to work out the distance and is not kept.
  6. The app does not check the produce or the price. Every listing is shown as the seller's own words.

Picking it up, with no names and no numbers
  7. A buyer who wants an item asks for it and is given a four-digit code. The seller is told the code, and
     hands the item to whoever says it: the buyer, or someone the buyer has sent. Neither side gives a name
     or a phone number, and neither learns anything about the other but the item, the place the seller chose
     to show, and roughly how far away the buyer was.
  8. Whoever picks it up looks at the produce first and may refuse it. The buyer's page records "picked up" or
     "not taken: quality", and the seller is told which.
  9. The app does not book or pay a rider. For someone who is sent, it writes a note to hand them: the item,
     the place, the code, and that poor produce is to be refused.

Held in memory only: restarting the app clears every listing and every code.
"""
from __future__ import annotations

import datetime as dt
import math
import re
import secrets
import threading
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, NamedTuple, Optional, Tuple

from . import catalogue as cat
from . import router
from .languages import CODES, Line
from .strings import phrase

LISTING_HOURS = 4            # a listing ends by itself after this long
NEAR_KM = 2.0                # a buyer is shown sellers within this distance
MAX_LISTINGS = 2000          # held at once, across all sellers
MAX_PER_SELLER = 5           # live listings one seller may hold
MAX_PRICE = 100000           # a larger number is not taken for a price
ROUGH_PLACE_M = 150          # a place known less exactly than this is shown as rough
ASK_MINUTES = 45             # a request to keep an item, and its code, end by themselves after this long
MAX_ASKS_PER_LISTING = 20    # live requests one listing may hold
HOW = ("self", "sent")       # the buyer comes, or the buyer sends someone
ASK_STATES = ("asked", "agreed", "declined")     # a request waits for the seller's yes; the code comes with it
MAX_AMOUNT = 999             # the most a buyer may ask for, or a seller may say there is, in one unit
OUTCOMES = ("taken", "refused", "cancelled")

# Fresh fruit, vegetables and flowers that are not among the 55 crops of the price and pest services. Same shape as
# catalogue.CROPS, so the router's own matching reads them. They are for selling only: the mandi price and the
# pest advisory do not cover them.
EXTRA = {
    "pineapple": {
        "en": "pineapple", "kn": "ಅನಾನಸ್", "hi": "अनानास", "ta": "அன்னாசி",
        "alias": ["pineapple", "pineapples", "ananas", "anaanas", "annasi"],
        "kn_alt": ["ಅನಾನಸು", "ಅನಾನಸ"], "hi_alt": ["अनन्नास"], "ta_stem": ["அன்னாசி"],
        "te": "అనాస",
        "ml": "കൈതച്ചക്ക",
        "te_stem": ["అనాస", "అనాసపండు", "పైనాపిల్", "పైనాపిల"],
        "ml_stem": ["കൈതച്ചക്ക", "പൈനാപ്പിൾ", "പൈനാപ്പിള"],
        "mr": "अननस",
        "mr_alt": []},
    "orange": {
        "en": "orange", "kn": "ಕಿತ್ತಳೆ", "hi": "संतरा", "ta": "ஆரஞ்சு",
        "alias": ["orange", "oranges", "santra", "kittale"],
        "kn_alt": [], "hi_alt": ["संतरे"], "ta_stem": ["ஆரஞ்சு"],
        "te": "నారింజ",
        "ml": "ഓറഞ്ച്",
        "te_stem": ["నారింజ", "కమలా"],
        "ml_stem": ["ഓറഞ്ച്", "ഓറഞ്ച"],
        "mr": "संत्रे",
        "mr_alt": ["संत्रा", "संत्री"]},
    "apple": {
        "en": "apple", "kn": "ಸೇಬು", "hi": "सेब", "ta": "ஆப்பிள்",
        "alias": ["apple", "apples", "seb"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["ஆப்பிள்"],
        "te": "ఆపిల్",
        "ml": "ആപ്പിൾ",
        "te_stem": ["ఆపిల్", "ఆపిల", "యాపిల్", "యాపిల"],
        "ml_stem": ["ആപ്പിൾ", "ആപ്പിള"],
        "mr": "सफरचंद",
        "mr_alt": []},
    "jackfruit": {
        "en": "jackfruit", "kn": "ಹಲಸು", "hi": "कटहल", "ta": "பலாப்பழம்",
        "alias": ["jackfruit", "jackfruits", "kathal", "halasu"],
        "kn_alt": ["ಹಲಸಿನ"], "hi_alt": [], "ta_stem": ["பலாப்பழ", "பலா"],
        "te": "పనస",
        "ml": "ചക്ക",
        "te_stem": ["పనస", "పనసపండు"],
        "ml_stem": ["ചക്ക"],
        "mr": "फणस",
        "mr_alt": []},
    "sweetlime": {
        "en": "sweet lime", "kn": "ಮೂಸಂಬಿ", "hi": "मौसंबी", "ta": "சாத்துக்குடி",
        "alias": ["sweet lime", "sweet limes", "mosambi", "mousambi", "musambi"],
        "kn_alt": ["ಮೋಸಂಬಿ"], "hi_alt": ["मोसंबी", "मौसमी"], "ta_stem": ["சாத்துக்குடி"],
        "te": "బత్తాయి",
        "ml": "മുസംബി",
        "te_stem": ["బత్తాయి", "మోసంబి"],
        "ml_stem": ["മുസംബി", "മൊസമ്പി"],
        "mr": "मोसंबी",
        "mr_alt": []},
    "muskmelon": {
        "en": "muskmelon", "kn": "ಕರಬೂಜ", "hi": "खरबूजा", "ta": "முலாம்பழம்",
        "alias": ["muskmelon", "muskmelons", "kharbuja", "kharbooja"],
        "kn_alt": [], "hi_alt": ["खरबूजे"], "ta_stem": ["முலாம்பழ"],
        "te": "కర్బూజ",
        "ml": "ഷമാം",
        "te_stem": ["కర్బూజ"],
        "ml_stem": ["ഷമാം", "ഷമാ"],
        "mr": "खरबूज",
        "mr_alt": []},
    "custardapple": {
        "en": "custard apple", "kn": "ಸೀತಾಫಲ", "hi": "सीताफल", "ta": "சீத்தாப்பழம்",
        "alias": ["custard apple", "custard apples", "sitaphal", "seethaphal", "sitafal"],
        "kn_alt": [], "hi_alt": ["शरीफा"], "ta_stem": ["சீத்தாப்பழ", "சீதாப்பழ"],
        "te": "సీతాఫలం",
        "ml": "ആത്തച്ചക്ക",
        "te_stem": ["సీతాఫలం", "సీతాఫల"],
        "ml_stem": ["ആത്തച്ചക്ക", "സീതപ്പഴം", "സീതപ്പഴ"],
        "mr": "सीताफळ",
        "mr_alt": []},
    # Fruit of the villages and the season, seldom seen in a shop. Named for selling only: the app says nothing
    # about what any fruit does for health.
    "soursop": {
        "en": "soursop", "kn": "ಲಕ್ಷ್ಮಣ ಫಲ", "hi": "लक्ष्मण फल", "ta": "முள் சீத்தாப்பழம்",
        # "sour soup" is how a listener or a keyboard often writes the word
        "alias": ["soursop", "soursops", "sour sop", "sour soup", "laxman phal", "lakshman phal", "lakshmana phala",
                  "graviola", "mullu seetha"],
        "kn_alt": ["ಲಕ್ಷ್ಮಣಫಲ"], "hi_alt": ["लक्ष्मणफल"], "ta_stem": ["முள் சீத்தாப்பழ", "முள் சீத்தா", "முள்ளு சீத்தா"],
        "te": "లక్ష్మణ ఫలం",
        "ml": "മുള്ളാത്ത",
        "te_stem": ["లక్ష్మణ ఫలం", "లక్ష్మణ ఫల", "లక్ష్మణఫలం", "లక్ష్మణఫల"],
        "ml_stem": ["മുള്ളാത്ത", "മുള്ളൻചക്ക"],
        "mr": "लक्ष्मणफळ",
        "mr_alt": ["लक्ष्मण फळ"]},
    "starfruit": {
        "en": "star fruit", "kn": "ಕಮರಾಕ್ಷಿ", "hi": "कमरख", "ta": "நட்சத்திரப் பழம்",
        "alias": ["star fruit", "star fruits", "starfruit", "starfruits", "carambola", "kamrakh", "kamarakshi"],
        "kn_alt": ["ಧಾರೆ ಹುಳಿ", "ಧಾರೆಹುಳಿ"], "hi_alt": [], "ta_stem": ["நட்சத்திரப் பழ", "நட்சத்திர பழ", "தம்பரத்த"],
        "te": "స్టార్ ఫ్రూట్",
        "ml": "ചതുരപ്പുളി",
        "te_stem": ["స్టార్ ఫ్రూట్", "స్టార్ ఫ్రూట", "అంబాకం", "అంబాక"],
        "ml_stem": ["ചതുരപ്പുളി"],
        "mr": "कमरख",
        "mr_alt": []},
    "ber": {
        "en": "Indian plum (ber)", "kn": "ಎಲಚಿ ಹಣ್ಣು", "hi": "बेर", "ta": "இலந்தைப் பழம்",
        "alias": ["indian plum", "indian plums", "ber", "indian jujube", "jujube", "jujubes", "bore hannu",
                  "elachi hannu", "elanthai"],
        "kn_alt": ["ಬೋರೆ ಹಣ್ಣು", "ಬೋರೆಹಣ್ಣು", "ಎಲಚಿಹಣ್ಣು"], "hi_alt": [], "ta_stem": ["இலந்தை"],
        "te": "రేగు పండ్లు",
        "ml": "ഇലന്തപ്പഴം",
        "te_stem": ["రేగు పండ్లు", "రేగు పండ్ల", "రేగుపండ్లు", "రేగుపండ్ల", "రేగు", "రేగి"],
        "ml_stem": ["ഇലന്തപ്പഴം", "ഇലന്തപ്പഴ", "ഇലന്ത"],
        "mr": "बोरं",
        "mr_alt": []},
    "jamun": {
        "en": "jamun", "kn": "ನೇರಳೆ ಹಣ್ಣು", "hi": "जामुन", "ta": "நாவல் பழம்",
        "alias": ["jamun", "jamuns", "java plum", "nerale", "naval pazham"],
        "kn_alt": ["ನೇರಳೆಹಣ್ಣು"], "hi_alt": [], "ta_stem": ["நாவல் பழ", "நாவற்பழ", "நாவல்பழ"],
        "te": "నేరేడు",
        "ml": "ഞാവൽപ്പഴം",
        "te_stem": ["నేరేడు", "నేరేడుపండ్లు", "నేరేడుపండ్ల"],
        "ml_stem": ["ഞാവൽപ്പഴം", "ഞാവല്പ്പഴ", "ഞാവൽ", "ഞാവല"],
        "mr": "जांभूळ",
        "mr_alt": ["जांभळे"]},
    "amla": {
        "en": "amla", "kn": "ನೆಲ್ಲಿಕಾಯಿ", "hi": "आंवला", "ta": "நெல்லிக்காய்",
        "alias": ["amla", "amlas", "gooseberry", "gooseberries", "indian gooseberry", "nellikai", "nellikayi"],
        "kn_alt": ["ಬೆಟ್ಟದ ನೆಲ್ಲಿ"], "hi_alt": ["आँवला", "आंवले"], "ta_stem": ["நெல்லிக்கா"],
        "te": "ఉసిరి",
        "ml": "നെല്ലിക്ക",
        "te_stem": ["ఉసిరి", "ఉసిరికాయ"],
        "ml_stem": ["നെല്ലിക്ക"],
        "mr": "आवळा",
        "mr_alt": ["आवळे"]},
    "woodapple": {
        "en": "wood apple", "kn": "ಬೇಲದ ಹಣ್ಣು", "hi": "कैथ", "ta": "விளாம்பழம்",
        "alias": ["wood apple", "wood apples", "kaith", "belada hannu", "vilam pazham"],
        "kn_alt": ["ಬೇಲದಹಣ್ಣು"], "hi_alt": ["कैथा"], "ta_stem": ["விளாம்பழ"],
        "te": "వెలగపండు",
        "ml": "വിളാമ്പഴം",
        "te_stem": ["వెలగపండు", "వెలగ"],
        "ml_stem": ["വിളാമ്പഴം", "വിളാമ്പഴ"],
        "mr": "कवठ",
        "mr_alt": []},
    "iceapple": {
        "en": "ice apple", "kn": "ತಾಟಿನಿಂಗು", "hi": "ताड़गोला", "ta": "நுங்கு",
        "alias": ["ice apple", "ice apples", "tadgola", "nungu", "taati ningu", "palm fruit"],
        "kn_alt": ["ತಾಟಿ ನಿಂಗು", "ತಾಳೆ ಹಣ್ಣು"], "hi_alt": ["ताडगोला"], "ta_stem": ["நுங்கு"],
        "te": "తాటి ముంజలు",
        "ml": "നൊങ്ക്",
        "te_stem": ["తాటి ముంజలు", "తాటి ముంజల", "ముంజలు", "ముంజల", "ముంజెలు", "ముంజెల"],
        "ml_stem": ["നൊങ്ക്", "നൊങ്ക"],
        "mr": "ताडगोळा",
        "mr_alt": ["ताडगोळे"]},
    # ---- added 8 December 2026: vegetables and greens, more fruit, flowers and leaves. All are grown in
    # Karnataka, in a neighbouring state or elsewhere in India, and are sold fresh.
    "cucumber": {
        "en": "cucumber", "kn": "ಸೌತೆಕಾಯಿ", "hi": "खीरा", "ta": "வெள்ளரிக்காய்",
        "alias": ["cucumber", "cucumbers", "kheera", "khira", "southekai", "southekayi", "vellarikkai"],
        "kn_alt": ["ಸೌತೆಕಾಯ", "ಸೌತೆ"], "hi_alt": ["खीरे", "ककड़ी"], "ta_stem": ["வெள்ளரி"],
        "te": "దోసకాయ",
        "ml": "വെള്ളരിക്ക",
        "te_stem": ["దోసకాయ"],
        "ml_stem": ["വെള്ളരിക്ക", "വെള്ളരി", "കക്കിരി"],
        "mr": "काकडी",
        "mr_alt": []},
    "cauliflower": {
        "en": "cauliflower", "kn": "ಹೂಕೋಸು", "hi": "फूलगोभी", "ta": "காலிஃபிளவர்",
        "alias": ["cauliflower", "cauliflowers", "phool gobi", "phool gobhi", "gobi", "gobhi", "hookosu"],
        "kn_alt": ["ಹೂ ಕೋಸ", "ಹೂಕೋಸ", "ಕಾಲಿಫ್ಲವರ್"], "hi_alt": ["फूल गोभी", "गोभी"],
        "ta_stem": ["காலிஃபிளவர", "காலிபிளவர", "பூக்கோசு"],
        "te": "కాలీఫ్లవర్",
        "ml": "കോളിഫ്ലവർ",
        "te_stem": ["కాలీఫ్లవర్", "కాలీఫ్లవర", "కాలిఫ్లవర్", "కాలిఫ్లవర", "క్యాలీఫ్లవర్", "క్యాలీఫ్లవర"],
        "ml_stem": ["കോളിഫ്ലവർ", "കോളിഫ്ലവര", "കോളിഫ്ലവറ"],
        "mr": "फुलकोबी",
        "mr_alt": ["फ्लॉवर"]},
    "capsicum": {
        "en": "capsicum", "kn": "ದೊಣ್ಣೆ ಮೆಣಸಿನಕಾಯಿ", "hi": "शिमला मिर्च", "ta": "குடைமிளகாய்",
        "alias": ["capsicum", "capsicums", "bell pepper", "bell peppers", "shimla mirch"],
        "kn_alt": ["ದೊಣ್ಣೆ ಮೆಣಸಿನಕಾಯ", "ದಪ್ಪ ಮೆಣಸಿನಕಾಯಿ", "ದಪ್ಪ ಮೆಣಸಿನಕಾಯ", "ಕ್ಯಾಪ್ಸಿಕಂ", "ಕ್ಯಾಪ್ಸಿಕಮ್"],
        "hi_alt": ["शिमला मिर्ची"], "ta_stem": ["குடைமிளகாய", "குடை மிளகாய"],
        "te": "క్యాప్సికం",
        "ml": "കാപ്സിക്കം",
        "te_stem": ["క్యాప్సికం", "క్యాప్సిక", "సిమ్లా మిర్చి"],
        "ml_stem": ["കാപ്സിക്കം", "കാപ്സിക്ക"],
        "mr": "ढोबळी मिरची",
        "mr_alt": ["सिमला मिरची"]},
    "bittergourd": {
        "en": "bitter gourd", "kn": "ಹಾಗಲಕಾಯಿ", "hi": "करेला", "ta": "பாகற்காய்",
        "alias": ["bitter gourd", "bitter gourds", "bittergourd", "karela", "hagalakai", "pavakkai"],
        "kn_alt": ["ಹಾಗಲಕಾಯ", "ಹಾಗಲ"], "hi_alt": ["करेले"], "ta_stem": ["பாகற்கா", "பாவக்கா"],
        "te": "కాకరకాయ",
        "ml": "പാവയ്ക്ക",
        "te_stem": ["కాకరకాయ", "కాకర"],
        "ml_stem": ["പാവയ്ക്ക", "കയ്പക്ക"],
        "mr": "कारले",
        "mr_alt": ["कारली"]},
    "bottlegourd": {
        "en": "bottle gourd", "kn": "ಸೋರೆಕಾಯಿ", "hi": "लौकी", "ta": "சுரைக்காய்",
        "alias": ["bottle gourd", "bottle gourds", "lauki", "sorekai", "suraikkai"],
        "kn_alt": ["ಸೋರೆಕಾಯ"], "hi_alt": ["घिया"], "ta_stem": ["சுரைக்கா"],
        "te": "సొరకాయ",
        "ml": "ചുരയ്ക്ക",
        "te_stem": ["సొరకాయ", "ఆనపకాయ"],
        "ml_stem": ["ചുരയ്ക്ക"],
        "mr": "दुधी भोपळा",
        "mr_alt": ["दुधी"]},
    "ridgegourd": {
        "en": "ridge gourd", "kn": "ಹೀರೇಕಾಯಿ", "hi": "तोरई", "ta": "பீர்க்கங்காய்",
        "alias": ["ridge gourd", "ridge gourds", "turai", "torai", "heerekai", "peerkangai"],
        "kn_alt": ["ಹೀರೇಕಾಯ", "ಹೀರೆಕಾಯ"], "hi_alt": ["तुरई", "तोरी"], "ta_stem": ["பீர்க்கங்கா"],
        "te": "బీరకాయ",
        "ml": "പീച്ചിങ്ങ",
        "te_stem": ["బీరకాయ"],
        "ml_stem": ["പീച്ചിങ്ങ"],
        "mr": "दोडका",
        "mr_alt": []},
    "snakegourd": {
        "en": "snake gourd", "kn": "ಪಡವಲಕಾಯಿ", "hi": "चिचिंडा", "ta": "புடலங்காய்",
        "alias": ["snake gourd", "snake gourds", "chichinda", "padavalakai", "pudalangai"],
        "kn_alt": ["ಪಡವಲಕಾಯ", "ಪಡವಲ"], "hi_alt": ["चिचिण्डा"], "ta_stem": ["புடலங்கா"],
        "te": "పొట్లకాయ",
        "ml": "പടവലങ്ങ",
        "te_stem": ["పొట్లకాయ"],
        "ml_stem": ["പടവലങ്ങ"],
        "mr": "पडवळ",
        "mr_alt": []},
    "pumpkin": {
        "en": "pumpkin", "kn": "ಕುಂಬಳಕಾಯಿ", "hi": "कद्दू", "ta": "பூசணிக்காய்",
        "alias": ["pumpkin", "pumpkins", "kaddu", "kumbalakai"],
        "kn_alt": ["ಕುಂಬಳಕಾಯ", "ಸಿಹಿಗುಂಬಳ", "ಸಿಹಿ ಕುಂಬಳ"], "hi_alt": [], "ta_stem": ["பூசணி", "பரங்கிக்கா"],
        "te": "గుమ్మడికాయ",
        "ml": "മത്തങ്ങ",
        "te_stem": ["గుమ్మడికాయ"],
        "ml_stem": ["മത്തങ്ങ"],
        "mr": "लाल भोपळा",
        "mr_alt": ["भोपळा"]},
    "ivygourd": {
        "en": "ivy gourd", "kn": "ತೊಂಡೆಕಾಯಿ", "hi": "कुंदरू", "ta": "கோவைக்காய்",
        "alias": ["ivy gourd", "ivy gourds", "tindora", "kundru", "thondekai", "kovakkai"],
        "kn_alt": ["ತೊಂಡೆಕಾಯ"], "hi_alt": ["कुन्दरू", "टिंडोरा"], "ta_stem": ["கோவைக்கா"],
        "te": "దొండకాయ",
        "ml": "കോവയ്ക്ക",
        "te_stem": ["దొండకాయ"],
        "ml_stem": ["കോവയ്ക്ക", "കോവക്ക"],
        "mr": "तोंडली",
        "mr_alt": []},
    "radish": {
        "en": "radish", "kn": "ಮೂಲಂಗಿ", "hi": "मूली", "ta": "முள்ளங்கி",
        "alias": ["radish", "radishes", "mooli", "muli", "moolangi", "mullangi"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["முள்ளங்கி"],
        "te": "ముల్లంగి",
        "ml": "മുള്ളങ്കി",
        "te_stem": ["ముల్లంగి"],
        "ml_stem": ["മുള്ളങ്കി"],
        "mr": "मुळा",
        "mr_alt": []},
    "beetroot": {
        "en": "beetroot", "kn": "ಬೀಟ್ರೂಟ್", "hi": "चुकंदर", "ta": "பீட்ரூட்",
        "alias": ["beetroot", "beetroots", "beet root", "beet"],
        "kn_alt": ["ಬೀಟ್ ರೂಟ್"], "hi_alt": ["चुकन्दर"], "ta_stem": ["பீட்ரூட"],
        "te": "బీట్‌రూట్",
        "ml": "ബീറ്റ്റൂട്ട്",
        "te_stem": ["బీట్‌రూట్", "బీట్‌రూట"],
        "ml_stem": ["ബീറ്റ്റൂട്ട്", "ബീറ്റ്റൂട്ട"],
        "mr": "बीट",
        "mr_alt": ["बीटरूट"]},
    "spinach": {
        "en": "spinach", "kn": "ಪಾಲಕ್ ಸೊಪ್ಪು", "hi": "पालक", "ta": "பசலைக்கீரை",
        "alias": ["spinach", "palak"],
        "kn_alt": ["ಪಾಲಕ್", "ಪಾಲಕ ಸೊಪ್ಪ"], "hi_alt": [], "ta_stem": ["பசலை", "பாலக்"],
        "te": "పాలకూర",
        "ml": "പാലക്ക് ചീര",
        "te_stem": ["పాలకూర"],
        "ml_stem": ["പാലക്ക് ചീര", "പാലക്ക്", "പാലക്ക", "പാലക്ക് ചീറ"],
        "mr": "पालक",
        "mr_alt": []},
    "amaranth": {
        "en": "amaranth greens", "kn": "ದಂಟಿನ ಸೊಪ್ಪು", "hi": "चौलाई", "ta": "தண்டுக்கீரை",
        "alias": ["amaranth greens", "amaranth", "chaulai", "harive soppu", "dantina soppu", "thandu keerai"],
        "kn_alt": ["ದಂಟಿನ ಸೊಪ್ಪ", "ದಂಟು ಸೊಪ್ಪ", "ಹರಿವೆ ಸೊಪ್ಪ"], "hi_alt": [],
        "ta_stem": ["தண்டுக்கீரை", "தண்டு கீரை", "அரைக்கீரை", "முளைக்கீரை"],
        "te": "తోటకూర",
        "ml": "ചീര",
        "te_stem": ["తోటకూర"],
        "ml_stem": ["ചീര", "ചീറ"],
        "mr": "माठ",
        "mr_alt": ["तांदुळजा"]},
    "methi": {
        "en": "fenugreek leaves", "kn": "ಮೆಂತ್ಯ ಸೊಪ್ಪು", "hi": "मेथी", "ta": "வெந்தயக்கீரை",
        "alias": ["fenugreek leaves", "fenugreek", "methi", "menthya soppu"],
        "kn_alt": ["ಮೆಂತ್ಯ ಸೊಪ್ಪ", "ಮೆಂತೆ ಸೊಪ್ಪ", "ಮೆಂತ್ಯೆ ಸೊಪ್ಪ"], "hi_alt": [],
        "ta_stem": ["வெந்தயக்கீரை", "வெந்தய கீரை"],
        "te": "మెంతికూర",
        "ml": "ഉലുവയില",
        "te_stem": ["మెంతికూర"],
        "ml_stem": ["ഉലുവയില"],
        "mr": "मेथी",
        "mr_alt": []},
    "mint": {
        "en": "mint", "kn": "ಪುದೀನ", "hi": "पुदीना", "ta": "புதினா",
        "alias": ["mint", "mint leaves", "pudina"],
        "kn_alt": ["ಪುದಿನ"], "hi_alt": ["पोदीना"], "ta_stem": ["புதினா"],
        "te": "పుదీనా",
        "ml": "പുതിന",
        "te_stem": ["పుదీనా"],
        "ml_stem": ["പുതിന"],
        "mr": "पुदिना",
        "mr_alt": []},
    "curryleaf": {
        "en": "curry leaves", "kn": "ಕರಿಬೇವು", "hi": "करी पत्ता", "ta": "கறிவேப்பிலை",
        "alias": ["curry leaves", "curry leaf", "kadi patta", "karibevu", "karuveppilai"],
        "kn_alt": ["ಕರಿಬೇವಿನ"], "hi_alt": ["कढ़ी पत्ता", "कड़ी पत्ता"], "ta_stem": ["கறிவேப்பில", "கருவேப்பில"],
        "te": "కరివేపాకు",
        "ml": "കറിവേപ്പില",
        "te_stem": ["కరివేపాకు"],
        "ml_stem": ["കറിവേപ്പില"],
        "mr": "कढीपत्ता",
        "mr_alt": []},
    "peas": {
        "en": "green peas", "kn": "ಬಟಾಣಿ", "hi": "मटर", "ta": "பட்டாணி",
        "alias": ["green peas", "peas", "matar", "mutter", "batani", "pattani"],
        "kn_alt": ["ಹಸಿ ಬಟಾಣಿ"], "hi_alt": ["हरी मटर"], "ta_stem": ["பட்டாணி"],
        "te": "బఠానీ",
        "ml": "പട്ടാണി",
        "te_stem": ["బఠానీ", "పచ్చి బఠానీ"],
        "ml_stem": ["പട്ടാണി", "ഗ്രീൻപീസ്", "ഗ്രീന്പീസ"],
        "mr": "मटार",
        "mr_alt": ["वाटाणा"]},
    "sweetpotato": {
        "en": "sweet potato", "kn": "ಗೆಣಸು", "hi": "शकरकंद", "ta": "சர்க்கரைவள்ளிக்கிழங்கு",
        "alias": ["sweet potato", "sweet potatoes", "shakarkand", "genasu"],
        "kn_alt": ["ಸಿಹಿ ಗೆಣಸ", "ಸಿಹಿಗೆಣಸ", "ಗೆಣಸಿನ"], "hi_alt": ["शकरकंदी", "शकरकन्द"],
        "ta_stem": ["சர்க்கரைவள்ளி", "சர்க்கரை வள்ளி", "சக்கரவள்ளி"],
        "te": "చిలగడదుంప",
        "ml": "മധുരക്കിഴങ്ങ്",
        "te_stem": ["చిలగడదుంప"],
        "ml_stem": ["മധുരക്കിഴങ്ങ്", "മധുരക്കിഴങ്ങ"],
        "mr": "रताळे",
        "mr_alt": ["रताळी"]},
    "tapioca": {
        "en": "tapioca", "kn": "ಮರಗೆಣಸು", "hi": "टैपिओका", "ta": "மரவள்ளிக்கிழங்கு",
        "alias": ["tapioca", "cassava", "maragenasu", "maravalli"],
        "kn_alt": ["ಮರ ಗೆಣಸು", "ಮರಗೆಣಸಿನ"], "hi_alt": ["कसावा"], "ta_stem": ["மரவள்ளி"],
        "te": "కర్ర పెండలం",
        "ml": "കപ്പ",
        "te_stem": ["కర్ర పెండలం", "కర్ర పెండల", "కర్రపెండలం", "కర్రపెండల"],
        "ml_stem": ["കപ്പ", "മരച്ചീനി"],
        "mr": "टॅपिओका",
        "mr_alt": ["कसावा"]},
    "yam": {
        "en": "elephant foot yam", "kn": "ಸುವರ್ಣಗೆಡ್ಡೆ", "hi": "सूरन", "ta": "சேனைக்கிழங்கு",
        "alias": ["elephant foot yam", "elephant yam", "yam", "yams", "suran", "jimikand", "suvarna gedde"],
        "kn_alt": ["ಸುವರ್ಣ ಗೆಡ್ಡೆ", "ಸುವರ್ಣಗಡ್ಡೆ"], "hi_alt": ["जिमीकंद", "जिमीकन्द"],
        "ta_stem": ["சேனைக்கிழங்க", "சேனை கிழங்க"],
        "te": "కంద",
        "ml": "ചേന",
        "te_stem": ["కంద", "కందగడ్డ"],
        "ml_stem": ["ചേന"],
        "mr": "सुरण",
        "mr_alt": []},
    "mushroom": {
        "en": "mushroom", "kn": "ಅಣಬೆ", "hi": "मशरूम", "ta": "காளான்",
        "alias": ["mushroom", "mushrooms"],
        "kn_alt": [], "hi_alt": ["खुंभी"], "ta_stem": ["காளான"],
        "te": "పుట్టగొడుగులు",
        "ml": "കൂൺ",
        "te_stem": ["పుట్టగొడుగులు", "పుట్టగొడుగుల"],
        "ml_stem": ["കൂൺ", "കൂണ"],
        "mr": "मशरूम",
        "mr_alt": ["अळंबी"]},
    "avare": {
        "en": "field beans (avarekai)", "kn": "ಅವರೆಕಾಯಿ", "hi": "सेम फली", "ta": "அவரைக்காய்",
        "alias": ["field beans", "avarekai", "avarekalu", "hyacinth beans", "broad beans", "avarakkai"],
        "kn_alt": ["ಅವರೆಕಾಯ", "ಅವರೆ ಕಾಯ", "ಅವರೆಕಾಳ", "ಅವರೆ ಕಾಳ"], "hi_alt": ["सेम की फली"],
        "ta_stem": ["அவரைக்கா", "அவரக்கா"],
        "te": "చిక్కుడుకాయ",
        "ml": "അമരക്ക",
        "te_stem": ["చిక్కుడుకాయ", "చిక్కుడు"],
        "ml_stem": ["അമരക്ക", "അമരപ്പയർ", "അമരപ്പയര", "അമരപ്പയറ"],
        "mr": "वाल पापडी",
        "mr_alt": ["पावटा"]},
    "knolkhol": {
        "en": "knol khol", "kn": "ನವಿಲುಕೋಸು", "hi": "गांठ गोभी", "ta": "நூல்கோல்",
        "alias": ["knol khol", "knolkhol", "kohlrabi", "navilkosu", "noolkol"],
        "kn_alt": ["ನವಿಲುಕೋಸ", "ನವಿಲು ಕೋಸ", "ನವಿಲ್ ಕೋಸ"], "hi_alt": ["गाँठ गोभी"], "ta_stem": ["நூல்கோல", "நூக்கல"],
        "te": "నూల్‌కోల్",
        "ml": "നൂൽക്കോൽ",
        "te_stem": ["నూల్‌కోల్", "నూల్‌కోల"],
        "ml_stem": ["നൂൽക്കോൽ", "നൂല്ക്കോല"],
        "mr": "नवलकोल",
        "mr_alt": []},
    "tendercoconut": {
        "en": "tender coconut", "kn": "ಎಳನೀರು", "hi": "नारियल पानी", "ta": "இளநீர்",
        "alias": ["tender coconut", "tender coconuts", "coconut water", "elaneer", "ilaneer", "yelneer"],
        "kn_alt": ["ಎಳೆನೀರು", "ಎಳ ನೀರು", "ಸೀಯಾಳ"], "hi_alt": ["कच्चा नारियल", "डाब"], "ta_stem": ["இளநீர", "இளநி"],
        "te": "లేత కొబ్బరి",
        "ml": "ഇളനീർ",
        "te_stem": ["లేత కొబ్బరి", "కొబ్బరి బొండం", "కొబ్బరి బొండ", "బొండాలు", "బొండాల"],
        "ml_stem": ["ഇളനീർ", "ഇളനീര", "കരിക്ക്", "കരിക്ക", "ഇളനീറ"],
        "mr": "शहाळे",
        "mr_alt": ["शहाळं"]},
    "fig": {
        "en": "fig", "kn": "ಅಂಜೂರ", "hi": "अंजीर", "ta": "அத்திப்பழம்",
        "alias": ["fig", "figs", "anjeer", "anjir", "anjura", "athipazham"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["அத்திப்பழ", "அத்தி பழ"],
        "te": "అంజీర",
        "ml": "അത്തിപ്പഴം",
        "te_stem": ["అంజీర"],
        "ml_stem": ["അത്തിപ്പഴം", "അത്തിപ്പഴ"],
        "mr": "अंजीर",
        "mr_alt": []},
    "strawberry": {
        "en": "strawberry", "kn": "ಸ್ಟ್ರಾಬೆರಿ", "hi": "स्ट्रॉबेरी", "ta": "ஸ்ட்ராபெர்ரி",
        "alias": ["strawberry", "strawberries"],
        "kn_alt": ["ಸ್ಟ್ರಾಬೆರ್ರಿ"], "hi_alt": ["स्ट्राबेरी"], "ta_stem": ["ஸ்ட்ராபெர்ரி", "ஸ்ட்ராபெரி"],
        "te": "స్ట్రాబెర్రీ",
        "ml": "സ്ട്രോബെറി",
        "te_stem": ["స్ట్రాబెర్రీ"],
        "ml_stem": ["സ്ട്രോബെറി"],
        "mr": "स्ट्रॉबेरी",
        "mr_alt": []},
    "dragonfruit": {
        "en": "dragon fruit", "kn": "ಡ್ರ್ಯಾಗನ್ ಫ್ರೂಟ್", "hi": "ड्रैगन फ्रूट", "ta": "டிராகன் பழம்",
        "alias": ["dragon fruit", "dragon fruits", "dragonfruit", "pitaya"],
        "kn_alt": ["ಡ್ರ್ಯಾಗನ್ ಹಣ್ಣ", "ಡ್ರಾಗನ್ ಫ್ರೂಟ್", "ಡ್ರಾಗನ್ ಹಣ್ಣ"], "hi_alt": ["ड्रैगन फल"],
        "ta_stem": ["டிராகன் பழ", "டிராகன்"],
        "te": "డ్రాగన్ ఫ్రూట్",
        "ml": "ഡ്രാഗൺ ഫ്രൂട്ട്",
        "te_stem": ["డ్రాగన్ ఫ్రూట్", "డ్రాగన్ ఫ్రూట"],
        "ml_stem": ["ഡ്രാഗൺ ഫ്രൂട്ട്", "ഡ്രാഗണ് ഫ്രൂട്ട"],
        "mr": "ड्रॅगन फ्रूट",
        "mr_alt": []},
    "avocado": {
        "en": "avocado (butter fruit)", "kn": "ಬೆಣ್ಣೆ ಹಣ್ಣು", "hi": "एवोकाडो", "ta": "வெண்ணெய் பழம்",
        "alias": ["avocado", "avocados", "butter fruit", "butter fruits"],
        "kn_alt": ["ಬೆಣ್ಣೆ ಹಣ್ಣ", "ಬೆಣ್ಣೆಹಣ್ಣ", "ಅವಕಾಡೊ", "ಆವಕಾಡೊ"], "hi_alt": ["मक्खन फल", "एवोकैडो"],
        "ta_stem": ["வெண்ணெய் பழ", "வெண்ணெய்ப்பழ", "அவகாடோ"],
        "te": "అవకాడో",
        "ml": "അവക്കാഡോ",
        "te_stem": ["అవకాడో", "బటర్ ఫ్రూట్", "బటర్ ఫ్రూట"],
        "ml_stem": ["അവക്കാഡോ", "ബട്ടർ ഫ്രൂട്ട്", "ബട്ടര് ഫ്രൂട്ട"],
        "mr": "ॲव्होकॅडो",
        "mr_alt": ["अवोकॅडो"]},
    "litchi": {
        "en": "litchi", "kn": "ಲಿಚಿ", "hi": "लीची", "ta": "லிச்சி",
        "alias": ["litchi", "litchis", "lychee", "lychees", "lichi"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["லிச்சி"],
        "te": "లిచీ",
        "ml": "ലിച്ചി",
        "te_stem": ["లిచీ"],
        "ml_stem": ["ലിച്ചി"],
        "mr": "लिची",
        "mr_alt": []},
    "pomelo": {
        "en": "pomelo", "kn": "ಚಕ್ಕೋತ", "hi": "चकोतरा", "ta": "பம்பளிமாஸ்",
        "alias": ["pomelo", "pomelos", "chakkota", "chakotra", "pamplimas"],
        "kn_alt": ["ಚಕೋತ"], "hi_alt": [], "ta_stem": ["பம்பளிமாஸ", "பம்ப்ளிமாஸ"],
        "te": "పంపర పనస",
        "ml": "ബമ്പ്ലൂസ് നാരങ്ങ",
        "te_stem": ["పంపర పనస"],
        "ml_stem": ["ബമ്പ്ലൂസ് നാരങ്ങ", "ബമ്പ്ലിമൂസ്", "ബമ്പ്ലിമൂസ"],
        "mr": "पपनस",
        "mr_alt": []},
    "crossandra": {
        "en": "crossandra (kanakambara)", "kn": "ಕನಕಾಂಬರ", "hi": "अबोली", "ta": "கனகாம்பரம்",
        "alias": ["crossandra", "kanakambara", "kanakambaram", "aboli"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["கனகாம்பர"],
        "te": "కనకాంబరం",
        "ml": "കനകാംബരം",
        "te_stem": ["కనకాంబరం", "కనకాంబర"],
        "ml_stem": ["കനകാംബരം", "കനകാംബര", "കനകാംബറ"],
        "mr": "अबोली",
        "mr_alt": []},
    "tuberose": {
        "en": "tuberose", "kn": "ಸುಗಂಧರಾಜ", "hi": "रजनीगंधा", "ta": "சம்பங்கி",
        "alias": ["tuberose", "tuberoses", "rajnigandha", "sugandharaja", "sampangi"],
        "kn_alt": [], "hi_alt": ["रजनीगन्धा"], "ta_stem": ["சம்பங்கி"],
        "te": "నేలసంపంగి",
        "ml": "രജനീഗന്ധി",
        "te_stem": ["నేలసంపంగి", "సుగంధరాజ"],
        "ml_stem": ["രജനീഗന്ധി"],
        "mr": "निशिगंध",
        "mr_alt": []},
    "lotus": {
        "en": "lotus", "kn": "ತಾವರೆ", "hi": "कमल", "ta": "தாமரை",
        "alias": ["lotus", "lotuses", "kamal", "tavare", "thamarai"],
        "kn_alt": ["ಕಮಲದ ಹೂ"], "hi_alt": [], "ta_stem": ["தாமரை"],
        "te": "తామర",
        "ml": "താമര",
        "te_stem": ["తామర", "తామరపువ్వు"],
        "ml_stem": ["താമര", "താമറ"],
        "mr": "कमळ",
        "mr_alt": []},
    "hibiscus": {
        "en": "hibiscus", "kn": "ದಾಸವಾಳ", "hi": "गुड़हल", "ta": "செம்பருத்தி",
        "alias": ["hibiscus", "dasavala", "gudhal", "sembaruthi"],
        "kn_alt": [], "hi_alt": ["जवाकुसुम"], "ta_stem": ["செம்பருத்தி"],
        "te": "మందారం",
        "ml": "ചെമ്പരത്തി",
        "te_stem": ["మందారం", "మందార"],
        "ml_stem": ["ചെമ്പരത്തി"],
        "mr": "जास्वंद",
        "mr_alt": ["जास्वंदी"]},
    "champak": {
        "en": "champak (sampige)", "kn": "ಸಂಪಿಗೆ", "hi": "चंपा", "ta": "செண்பகம்",
        "alias": ["champak", "champa", "sampige", "shenbagam"],
        "kn_alt": [], "hi_alt": ["चम्पा"], "ta_stem": ["செண்பக"],
        "te": "సంపంగి",
        "ml": "ചെമ്പകം",
        "te_stem": ["సంపంగి"],
        "ml_stem": ["ചെമ്പകം", "ചെമ്പക"],
        "mr": "चाफा",
        "mr_alt": []},
    "tulsi": {
        "en": "tulsi", "kn": "ತುಳಸಿ", "hi": "तुलसी", "ta": "துளசி",
        "alias": ["tulsi", "tulasi", "holy basil"],
        "kn_alt": [], "hi_alt": [], "ta_stem": ["துளசி"],
        "te": "తులసి",
        "ml": "തുളസി",
        "te_stem": ["తులసి"],
        "ml_stem": ["തുളസി"],
        "mr": "तुळस",
        "mr_alt": ["तुळशी"]},
    "betelleaf": {
        "en": "betel leaves", "kn": "ವೀಳ್ಯದೆಲೆ", "hi": "पान का पत्ता", "ta": "வெற்றிலை",
        "alias": ["betel leaves", "betel leaf", "paan leaves", "paan leaf", "veelyadele", "vetrilai"],
        "kn_alt": ["ವೀಳ್ಯದ ಎಲೆ", "ವೀಳೆಯದೆಲೆ"], "hi_alt": ["पान के पत्ते", "पान पत्ता"], "ta_stem": ["வெற்றில"],
        "te": "తమలపాకు",
        "ml": "വെറ്റില",
        "te_stem": ["తమలపాకు", "తమలపాకులు", "తమలపాకుల"],
        "ml_stem": ["വെറ്റില"],
        "mr": "विड्याचे पान",
        "mr_alt": ["नागवेलीचे पान", "खायचे पान"]},
}
ITEMS: Dict[str, Dict[str, Any]] = dict(cat.CROPS)
ITEMS.update(EXTRA)
# The price service does not take the bare word "rose" for the flower ("the price rose"). A seller's own
# sentence does: "I am selling rose".
ITEMS["rose"] = dict(cat.CROPS["rose"], alias=cat.CROPS["rose"]["alias"] + ["rose"])

# What is sold fresh, by kind: the fruit, vegetables and flowers among the 55 crops and all of EXTRA. The other
# crops of the price service (grain, pulses, oilseeds, cotton and so on) can still be named in a listing.
FRESH = {
    "fruit": ["banana", "mango", "grapes", "pomegranate", "papaya", "sapota", "watermelon", "lemon", "guava",
              "coconut", "pineapple", "orange", "apple", "jackfruit", "sweetlime", "muskmelon", "custardapple",
              "soursop", "starfruit", "ber", "jamun", "amla", "woodapple", "iceapple", "tendercoconut", "fig",
              "strawberry", "dragonfruit", "avocado", "litchi", "pomelo"],
    "vegetable": ["tomato", "onion", "potato", "brinjal", "cabbage", "beans", "okra", "garlic", "carrot",
                  "coriander", "drumstick", "chilli", "ginger", "cucumber", "cauliflower", "capsicum",
                  "bittergourd", "bottlegourd", "ridgegourd", "snakegourd", "pumpkin", "ivygourd", "radish",
                  "beetroot", "spinach", "amaranth", "methi", "mint", "curryleaf", "peas", "sweetpotato",
                  "tapioca", "yam", "mushroom", "avare", "knolkhol"],
    "flower": ["marigold", "chrysanthemum", "jasmine", "rose", "crossandra", "tuberose", "lotus", "hibiscus",
               "champak", "tulsi", "betelleaf"],
}

# "I am selling", in the first person only. "Selling price of onion" and "where can I sell" are not offers.
SELLING = ["i am selling", "i m selling", "im selling", "we are selling", "we re selling", "am selling",
           "ಮಾರುತ್ತಿದ್ದೇನೆ", "ಮಾರುತ್ತಿದ್ದೇವೆ", "ಮಾರುತ್ತಿದ್ದೀನಿ", "ಮಾರ್ತಿದ್ದೀನಿ", "ಮಾರ್ತಿದೀನಿ", "ಮಾರ್ತಾ ಇದ್ದೀನಿ",
           "ಮಾರಾಟ ಮಾಡುತ್ತಿದ್ದೇನೆ", "ಮಾರಾಟ ಮಾಡುತ್ತಿದ್ದೇವೆ",
           "बेच रहा", "बेच रही", "बेच रहे", "bech raha", "bech rahi", "bech rahe",
           "விற்கிறேன்", "விற்கிறோம்", "விக்கிறேன்", "விக்கறேன்", "விக்குறேன்", "விற்குறேன்", "விக்கிறோம்",
           "விக்குறோம்", "விற்பனை செய்கிறேன்", "விற்பனை செய்கிறோம்",
           "అమ్ముతున్నాను", "అమ్ముతున్నాం", "అమ్ముతున్నాము", "అమ్ముతున్నా", "అమ్మేస్తున్నా",
           "വിൽക്കുന്നു", "വിൽക്കുകയാണ്", "വിൽക്കുന്നുണ്ട്", "വിൽപ്പന നടത്തുന്നു", "विकत आहे", "विकत आहोत", "विकतो आहे", "विकते आहे", "विकतोय", "विकतेय", "विक्री करत आहे", "विकायला आहे"]

# A sentence with one of these is a question, and a question is never an offer.
ASKING = ["what", "how", "where", "which", "when", "why", "who", "kya", "kitna", "kitne", "kitni", "kahan",
          "kaise", "eshtu", "yeshtu", "yenu", "elli", "enna", "evvalavu", "evlo", "enge",
          "ಎಷ್ಟು", "ಏನು", "ಯಾವ", "ಎಲ್ಲಿ", "ಹೇಗೆ", "ಯಾರು",
          "क्या", "कितना", "कितने", "कितनी", "कहाँ", "कहां", "कैसे", "कौन",
          "என்ன", "எவ்வளவு", "எங்கே", "எப்படி", "யார்",
          "ఏమిటి", "ఏంటి", "ఎంత", "ఎక్కడ", "ఎలా", "ఎవరు", "ఎప్పుడు", "എന്ത്", "എത്ര", "എവിടെ", "എങ്ങനെ",
          "ഏത്", "ആര്", "എപ്പോൾ", "काय", "किती", "कुठे", "कसा", "कसे", "कशी", "कोण", "कधी", "कोणता", "कोणते"]

KG = ["kg", "kgs", "kilo", "kilos", "kilogram", "kilograms", "ಕೆಜಿ", "ಕೇಜಿ", "ಕಿಲೋ", "किलो", "கிலோ", "కిలో", "కేజీ", "കിലോ"]
DOZEN = ["dozen", "dozens", "ಡಜನ್", "दर्जन", "டஜன்", "డజన్", "ഡസൻ", "डझन"]
EACH = ["each", "per piece", "a piece", "apiece", "one piece", "for one", "per fruit",
        "ಒಂದಕ್ಕೆ", "ಒಂದು", "एक का", "एक के", "प्रति नग", "एक", "ஒன்று", "ஒன்றுக்கு", "ஒண்ணு",
        "ఒక్కటి", "ఒక్కొక్కటి", "ఒకటికి", "ഒന്നിന്", "ഒരെണ്ണം", "ഒന്ന്", "एकाला", "नगाला", "प्रत्येकी", "एक नग"]

_NATIVE_DIGITS = {start + i: str(i) for start in (0x0CE6, 0x0966, 0x0BE6, 0x0C66, 0x0D66) for i in range(10)}
_NUMBER = r"\d{1,3}(?:,\d{3})+|\d+"
_RUPEE = r"(?:₹|rs\.?|inr|rupees?|ರೂಪಾಯಿಗಳು|ರೂಪಾಯಿ|ರೂ\.?|रुपयांना|रुपयाला|रुपयांत|रुपये|रुपए|रुपया|रूपये|रु\.?|ரூபாய்|ரூ\.?|రూపాయలు|రూపాయి|రూ\.?|രൂപ|രൂ\.?)"
_RUPEE_BEFORE = re.compile(_RUPEE + r"\s*(" + _NUMBER + ")")
_RUPEE_AFTER = re.compile("(" + _NUMBER + r")\s*(?:/-)?\s*" + _RUPEE)
_UNIT = "(?:" + "|".join(re.escape(w) for w in sorted(KG + DOZEN, key=len, reverse=True)) + ")"
_ONE_OF_A_UNIT = re.compile(r"(?<!\d)1\s*(?=" + _UNIT + ")")
# "2 kg for 50", "three dozen for a hundred": a price for several. It cannot be said as a price for one.
_QUANTITY = re.compile(r"(?<![\d.,])(\d{1,3})\s*(" + _UNIT + ")")
_SEVERAL = re.compile(r"(?<![\d.,])(?!1\s*" + _UNIT + r")\d+\s*" + _UNIT
                      + r"|\b(?:two|three|four|five|six|seven|eight|nine|ten|half)\s+(?:a\s+)?" + _UNIT)
_ONES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_TEENS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
          "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
         "eighty": 80, "ninety": 90}


class Offer(NamedTuple):
    items: Tuple[str, ...]       # every item the sentence names, as keys of ITEMS
    price: Optional[int]         # rupees, as said; None when no price could be read
    unit: Optional[str]          # "kg", "dozen" or "each"; None when no unit was said
    stock: Optional[int] = None        # how much the seller says there is ("20 kilos"), counted in stock_unit
    stock_unit: Optional[str] = None   # "kg" or "dozen"

    @property
    def item(self) -> Optional[str]:
        """The one item, or None when none or several were named."""
        return self.items[0] if len(self.items) == 1 else None


class Place(NamedTuple):
    lat: float
    lon: float
    accuracy: Optional[float]    # metres, as the phone gave it


@dataclass
class Listing:
    id: str
    seller: str                  # the conversation that made it, so that the same conversation can end it
    item: str
    price: Optional[int]
    unit: Optional[str]
    place: Place
    at: dt.datetime
    until: dt.datetime
    stock: Optional[int] = None  # how much the seller said there is, as said; the app does not count it down
    stock_unit: Optional[str] = None


@dataclass
class Ask:
    """One buyer's request for one listing. It holds no name, no number and no place."""
    key: str                     # the buyer's own secret for this request; the seller never sees it
    code: str                    # four digits, said to the seller by whoever picks the item up
    listing: str
    how: str                     # one of HOW
    metres: Optional[int]        # how far away the buyer was, to the nearest ten metres; the place is not kept
    at: dt.datetime
    until: dt.datetime
    outcome: Optional[str] = None      # one of OUTCOMES, once the buyer's page has said what happened
    amount: Optional[int] = None       # how much the buyer asks for, counted in unit; None when no amount was given
    unit: Optional[str] = None         # "kg" or "dozen"; None for a plain count
    state: str = "asked"               # one of ASK_STATES: the code is given to the buyer only once agreed


# ------------------------------------------------------------------ reading the seller's sentence
def find_items(text: str) -> List[str]:
    """Every item the sentence names. A name inside a longer name that was also found is not a second item:
    "custard apple" is not custard apple and apple."""
    s = router._sentence(text)
    found: Dict[str, List[str]] = {}
    for key, item in ITEMS.items():
        hits = router._crop_hits(item, s)
        if hits:
            found[key] = hits
    return [key for key, hits in found.items()
            if not any(other != key and router._inside(hits, found[other]) for other in found)]


def _spoken_numbers(words: List[str]) -> List[int]:
    """English number words from ten to nine hundred and ninety-nine. "One" alone is never a price."""
    out, i = [], 0
    while i < len(words):
        value, j = 0, i
        if words[j] in _ONES and j + 1 < len(words) and words[j + 1] == "hundred":
            value, j = _ONES[words[j]] * 100, j + 2
        elif words[j] == "hundred":
            value, j = 100, j + 1
        if value and j + 1 < len(words) and words[j] == "and" and (words[j + 1] in _TENS or words[j + 1] in _TEENS
                                                                    or words[j + 1] in _ONES):
            j += 1
        if j < len(words) and words[j] in _TENS:
            value, j = value + _TENS[words[j]], j + 1
            if j < len(words) and words[j] in _ONES:
                value, j = value + _ONES[words[j]], j + 1
        elif j < len(words) and words[j] in _TEENS:
            value, j = value + _TEENS[words[j]], j + 1
        elif value and j < len(words) and words[j] in _ONES:
            value, j = value + _ONES[words[j]], j + 1
        if value:
            out.append(value)
            i = j
        else:
            i += 1
    return out


def _digits(plain: str) -> str:
    """English number words written as digits, as a voice keyboard may write either: "twenty kilos, thirty-five
    rupees a kilo" becomes "20 kilos, 35 rupees a kilo". From two to nine hundred and ninety-nine. "One" and
    "a" stay words, because "30 rupees for one" and "a kilo" are not amounts."""
    parts = re.findall(r"[a-z]+|[^a-z]+", plain)

    def after(k: int) -> Optional[int]:
        """The next word after word k, when only spaces or a hyphen lie between."""
        if k + 2 < len(parts) and parts[k + 1].strip(" -") == "":
            return k + 2
        return None

    def word(k: Optional[int]) -> str:
        return parts[k] if k is not None and k < len(parts) else ""

    out: List[str] = []
    i = 0
    while i < len(parts):
        value, j, last = 0, i, i
        if word(j) in _ONES and word(after(j)) == "hundred":
            value, last = _ONES[word(j)] * 100, after(j)
            j = after(last)
        elif word(j) == "hundred":
            value, last = 100, j
            j = after(j)
        if value and word(j) == "and" and (word(after(j)) in _TENS or word(after(j)) in _TEENS
                                           or word(after(j)) in _ONES):
            j = after(j)
        if word(j) in _TENS:
            value, last = value + _TENS[word(j)], j
            j = after(j)
            if word(j) in _ONES:
                value, last = value + _ONES[word(j)], j
        elif word(j) in _TEENS:
            value, last = value + _TEENS[word(j)], j
        elif word(j) in _ONES and (value or word(j) != "one"):
            value, last = value + _ONES[word(j)], j
        if value:
            out.append(str(value))
            i = last + 1
        else:
            out.append(parts[i])
            i += 1
    return "".join(out)


def find_price(text: str) -> Optional[int]:
    """The price in rupees, or None when the sentence gives none or more than one that could be it.

    A number next to a rupee word is the price. With no rupee word, a sentence with exactly one number means
    that number. Digits may be in Kannada, Devanagari or Tamil. Number words are read in English only, and
    are read as if written in digits ("thirty rupees" is "30 rupees").
    A price for several ("2 kg for 50") is not read: the listing then goes without a price, and the say-back
    tells the seller so. An amount beside a price for one ("20 kilos, 30 rupees a kilo") is how much there is,
    not part of the price: see find_stock.
    """
    plain = _digits(text.translate(_NATIVE_DIGITS).lower())
    if _SEVERAL.search(plain):
        stock = find_stock(text)
        if stock is None:
            return None
        plain = stock[2]
    value = lambda number: int(number.replace(",", ""))
    marked = [value(n) for n in _RUPEE_BEFORE.findall(plain) + _RUPEE_AFTER.findall(plain)]
    if marked:
        found = sorted(set(marked))
    else:
        found = [value(n) for n in re.findall(_NUMBER, _ONE_OF_A_UNIT.sub(" ", plain))]
        if not found:
            found = _spoken_numbers(router._sentence(text).latin.split())
    if len(found) != 1 or not 1 <= found[0] <= MAX_PRICE:
        return None
    return found[0]


def find_stock(text: str) -> Optional[Tuple[int, str, str]]:
    """How much the seller says there is, when the sentence gives that and a price for one: "20 kilos, 30
    rupees a kilo". Returns the amount, its unit, and the sentence without those words.

    None when no amount is given, and None for a price for several ("2 kg for 50 rupees"): there the amount is
    part of the price. The two are told apart by what is left once the amount is taken out. If that still
    names a kilo, a dozen or "each", and holds exactly one number beside a rupee word, the amount stood alone.
    """
    plain = _digits(text.translate(_NATIVE_DIGITS).lower())
    amounts = [m for m in _QUANTITY.finditer(plain) if int(m.group(1)) > 1]
    if len(amounts) != 1:
        return None
    m = amounts[0]
    rest = plain[:m.start()] + " " + plain[m.end():]
    if _SEVERAL.search(rest):
        return None
    marked = set(_RUPEE_BEFORE.findall(rest) + _RUPEE_AFTER.findall(rest))
    for_one = re.search(_UNIT, rest) or router._any_hit(EACH, router._sentence(rest))
    if len(marked) != 1 or not for_one or not 1 < int(m.group(1)) <= MAX_AMOUNT:
        return None
    return int(m.group(1)), "kg" if m.group(2) in KG else "dozen", rest


def read_amount(text: str, listed_unit: Optional[str]) -> Tuple[Optional[int], Optional[str]]:
    """How much a buyer asks for: the first number in what was typed or dictated ("5", "5 kilos", "೫ ಕೆಜಿ",
    "five"), from 1 to MAX_AMOUNT. Number words are read in English only. The unit is the one the buyer said,
    else the one the seller's price is in, when that is a kilo or a dozen. No number: no amount, and the
    request goes without one."""
    plain = (text or "").translate(_NATIVE_DIGITS).lower()[:60]
    found = re.search(r"(?<![\d.,])\d{1,4}(?![\d.,]*\d)", plain)
    if found:
        amount = int(found.group(0))
    else:
        words = router._sentence(plain).latin.split()
        spoken = _spoken_numbers(words) or [_ONES[w] for w in words if w in _ONES]
        amount = spoken[0] if spoken else 0
    if not 1 <= amount <= MAX_AMOUNT:
        return None, None
    said = find_unit(plain)
    unit = said if said in ("kg", "dozen") else listed_unit if listed_unit in ("kg", "dozen") else None
    return amount, unit


def find_unit(text: str) -> Optional[str]:
    s = router._sentence(text)
    for unit, words in (("kg", KG), ("dozen", DOZEN), ("each", EACH)):
        if router._any_hit(words, s):
            return unit
    return None


def read_offer(text: str) -> Optional[Offer]:
    """The offer in a sentence, or None when the sentence is not an offer."""
    text = (text or "").strip()
    if not text or "?" in text:
        return None
    s = router._sentence(text)
    if not router._any_hit(SELLING, s) or router._any_hit(ASKING, s):
        return None
    price = find_price(text)
    if price is None:
        return Offer(tuple(find_items(text)), None, None)
    stock = find_stock(text)
    if stock is None:
        return Offer(tuple(find_items(text)), price, find_unit(text))
    return Offer(tuple(find_items(text)), price, find_unit(stock[2]), stock[0], stock[1])


def read_place(given: Any) -> Optional[Place]:
    """The place a phone sent, or None when it is missing or not a place on the earth."""
    if not isinstance(given, dict):
        return None
    try:
        lat, lon = float(given.get("lat")), float(given.get("lon"))
        accuracy = given.get("accuracy")
        accuracy = float(accuracy) if accuracy is not None else None
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    if accuracy is not None and not (math.isfinite(accuracy) and accuracy >= 0):
        accuracy = None
    return Place(round(lat, 5), round(lon, 5), accuracy)


# ------------------------------------------------------------------ words
def item_name(key: str) -> Line:
    return {lang: ITEMS[key][lang] for lang in CODES}


def price_words(price: Optional[int], unit: Optional[str]) -> Line:
    if price is None:
        return phrase("sell_price_none")
    return phrase({"kg": "sell_price_kg", "dozen": "sell_price_dozen", "each": "sell_price_each"}
                  .get(unit or "", "sell_price_plain"), n=price)


def amount_words(amount: int, unit: Optional[str]) -> Line:
    """5 kg; 2 dozen; 3. A plain count is the number alone, the same in every language."""
    if unit not in ("kg", "dozen"):
        return {lang: "%d" % amount for lang in CODES}
    return phrase("amount_" + unit, n=amount)


def offer_words(price: Optional[int], unit: Optional[str], stock: Optional[int] = None,
                stock_unit: Optional[str] = None) -> Line:
    """The price as said and, when the seller said how much there is, that too: 30 rupees a kilo, 20 kg in all."""
    words = price_words(price, unit)
    return phrase("sell_with_stock", price=words, amount=amount_words(stock, stock_unit)) if stock else words


def clock_words(when: dt.datetime) -> Line:
    """The time of day on the 24-hour clock, as the rest of the app writes it."""
    return {lang: when.strftime("%H:%M") for lang in CODES}


def metres_between(a: Place, b: Place) -> float:
    lat1, lat2 = math.radians(a.lat), math.radians(b.lat)
    half = (math.sin((lat2 - lat1) / 2) ** 2
            + math.cos(lat1) * math.cos(lat2) * math.sin(math.radians(b.lon - a.lon) / 2) ** 2)
    return 2 * 6371000 * math.asin(min(1.0, math.sqrt(half)))


def distance_words(metres: float) -> Line:
    """About 50 m; about 1.2 km. Never more exact than a phone's own fix."""
    if metres < 1000:
        return phrase("near_m", n=max(10, int(round(metres / 10.0)) * 10))
    return phrase("near_km", n="%.1f" % (metres / 1000.0))


def map_link(place: Place) -> str:
    """A link that opens walking directions to the seller in the buyer's own maps app."""
    return "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=%.5f,%.5f" % (place.lat, place.lon)


# ------------------------------------------------------------------ the listings
class Stall:
    """Every live listing. One lock, so a seller and a buyer may come at the same moment."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._listings: Dict[str, Listing] = {}
        self._asks: Dict[str, Ask] = {}

    def _prune(self, now: dt.datetime) -> None:
        for key in [k for k, listing in self._listings.items() if listing.until <= now]:
            del self._listings[key]
        for key in [k for k, ask in self._asks.items() if ask.until <= now or ask.listing not in self._listings]:
            del self._asks[key]

    def add(self, seller: str, offer: Offer, place: Place, now: dt.datetime) -> Listing:
        """List one item. The same seller saying the same item again replaces the earlier listing."""
        if offer.item is None:
            raise ValueError("an offer must name one item")
        with self._lock:
            self._prune(now)
            mine = sorted((x for x in self._listings.values() if x.seller == seller), key=lambda x: x.at)
            replaced = set()
            for old in [x for x in mine if x.item == offer.item]:
                replaced.add(old.id)
                del self._listings[old.id]
                mine.remove(old)
            while len(mine) >= MAX_PER_SELLER:                 # the oldest makes room
                del self._listings[mine.pop(0).id]
            while len(self._listings) >= MAX_LISTINGS:
                del self._listings[min(self._listings.values(), key=lambda x: x.at).id]
            listing = Listing(uuid.uuid4().hex[:12], seller, offer.item, offer.price, offer.unit, place, now,
                              now + dt.timedelta(hours=LISTING_HOURS), offer.stock, offer.stock_unit)
            self._listings[listing.id] = listing
            for ask in self._asks.values():                    # a buyer on the way keeps the code already given
                if ask.listing in replaced:
                    ask.listing = listing.id
            self._prune(now)
            return listing

    # ---- picking it up
    def ask(self, listing_id: str, how: str, now: dt.datetime, metres: Optional[float] = None,
            amount: Optional[int] = None, unit: Optional[str] = None) -> Ask:
        """A buyer asks for one listing. The request waits for the seller's yes, and its code is given to the
        buyer only then (see answer). LookupError: the listing is gone, or full."""
        if how not in HOW:
            raise ValueError("how must be one of: " + ", ".join(HOW))
        with self._lock:
            self._prune(now)
            if listing_id not in self._listings:
                raise LookupError("gone")
            taken = {a.code for a in self._asks.values() if a.listing == listing_id}
            if len([a for a in self._asks.values() if a.listing == listing_id and not a.outcome
                    and a.state != "declined"]) >= MAX_ASKS_PER_LISTING:
                raise LookupError("full")
            code = "%04d" % secrets.randbelow(10000)
            while code in taken:
                code = "%04d" % secrets.randbelow(10000)
            near = None if metres is None else max(10, int(round(metres / 10.0)) * 10)
            ask = Ask(secrets.token_urlsafe(16), code, listing_id, how, near, now,
                      min(now + dt.timedelta(minutes=ASK_MINUTES), self._listings[listing_id].until),
                      amount=amount, unit=unit if amount else None)
            self._asks[ask.key] = ask
            return ask

    def answer(self, seller: str, yes: bool, now: dt.datetime, code: Optional[str] = None
               ) -> Optional[Tuple[Ask, Listing]]:
        """The seller says yes or no to a buyer's request: the one with this code, else the oldest one still
        waiting. None: no such request is waiting. Said once: a second word does not change the first."""
        with self._lock:
            self._prune(now)
            waiting = sorted((a for a in self._asks.values() if a.state == "asked" and not a.outcome
                              and self._listings[a.listing].seller == seller and code in (None, a.code)),
                             key=lambda a: a.at)
            if not waiting:
                return None
            waiting[0].state = "agreed" if yes else "declined"
            return waiting[0], self._listings[waiting[0].listing]

    def waiting_of(self, seller: str, now: dt.datetime) -> List[Tuple[Ask, Listing]]:
        """The requests a seller has not yet said yes or no to, oldest first."""
        return [(ask, listing) for ask, listing in self.asks_of(seller, now)
                if ask.state == "asked" and not ask.outcome]

    def look(self, key: str, now: dt.datetime) -> Tuple[Ask, Listing]:
        """A buyer's own request, by its secret. LookupError: it has ended, or the listing has."""
        with self._lock:
            self._prune(now)
            ask = self._asks.get(key)
            if ask is None:
                raise LookupError("gone")
            return ask, self._listings[ask.listing]

    def settle(self, key: str, outcome: str, now: dt.datetime) -> Tuple[Ask, Listing]:
        """The buyer's page says what happened. Said once: a second word does not change the first."""
        if outcome not in OUTCOMES:
            raise ValueError("outcome must be one of: " + ", ".join(OUTCOMES))
        with self._lock:
            self._prune(now)
            ask = self._asks.get(key)
            if ask is None:
                raise LookupError("gone")
            if ask.outcome is None:
                ask.outcome = outcome
            return ask, self._listings[ask.listing]

    def asks_of(self, seller: str, now: dt.datetime) -> List[Tuple[Ask, Listing]]:
        """Every request on a seller's live listings, oldest first, settled ones too until they end."""
        with self._lock:
            self._prune(now)
            mine = [(ask, self._listings[ask.listing]) for ask in self._asks.values()
                    if self._listings[ask.listing].seller == seller]
            return sorted(mine, key=lambda pair: pair[0].at)

    def listings_of(self, seller: str, now: dt.datetime) -> List[Listing]:
        return [listing for listing in self.live(now) if listing.seller == seller]

    def stop(self, seller: str) -> int:
        """End every listing of one seller, and every code given for them. Returns how many listings there were."""
        with self._lock:
            mine = [k for k, listing in self._listings.items() if listing.seller == seller]
            for key in mine:
                del self._listings[key]
            for key in [k for k, ask in self._asks.items() if ask.listing in mine]:
                del self._asks[key]
            return len(mine)

    def live(self, now: dt.datetime) -> List[Listing]:
        with self._lock:
            self._prune(now)
            return sorted(self._listings.values(), key=lambda x: x.at)

    def near(self, place: Place, now: dt.datetime, item: Optional[str] = None, km: float = NEAR_KM
             ) -> List[Tuple[Listing, float]]:
        """Live listings within km of a place, nearest first, each with its distance in metres."""
        found = [(listing, metres_between(place, listing.place)) for listing in self.live(now)
                 if item is None or listing.item == item]
        return sorted([pair for pair in found if pair[1] <= km * 1000], key=lambda pair: pair[1])


def seller_view(listing: Listing, metres: float) -> Dict[str, Any]:
    """One listing as a buyer sees it. Only what the seller agreed to show."""
    rough = listing.place.accuracy is not None and listing.place.accuracy > ROUGH_PLACE_M
    return {"id": listing.id, "item": item_name(listing.item),
            "price": offer_words(listing.price, listing.unit, listing.stock, listing.stock_unit),
            "unit": amount_words(1, listing.unit) if listing.unit in ("kg", "dozen") else None,
            "metres": int(round(metres)), "away": phrase("near_away", distance=distance_words(metres)),
            "listed": phrase("near_listed", time=clock_words(listing.at), until=clock_words(listing.until)),
            "rough": rough, "walk": map_link(listing.place)}


def spoken_code(code: str) -> str:
    """4 8 2 1: each digit on its own, so that a voice reads four digits and not a number."""
    return " ".join(code)


def ask_for_buyer(ask: Ask, listing: Listing) -> Dict[str, Any]:
    """What the buyer's page is given. While the seller has not said yes there is no code in it. Once agreed:
    the code, and for someone who is sent, a note to hand them."""
    name = item_name(listing.item)
    wants = amount_words(ask.amount, ask.unit) if ask.amount else None
    agreed = ask.state == "agreed"
    if agreed:
        told = phrase("ask_code", code=ask.code)
    elif ask.state == "declined":
        told = phrase("ask_declined", item=name)
    else:
        told = phrase("ask_wait", item=name, amount=wants) if wants else phrase("ask_wait_plain", item=name)
    return {"ok": True, "key": ask.key, "state": ask.state, "code": ask.code if agreed else None, "how": ask.how,
            "listing": listing.id, "item": name, "wants": wants,
            "price": offer_words(listing.price, listing.unit, listing.stock, listing.stock_unit),
            "until": clock_words(ask.until)["en"], "told": told, "outcome": ask.outcome,
            "note": phrase("ask_note", item=name, code=ask.code, link=map_link(listing.place))
            if agreed and ask.how == "sent" else None}


def ask_for_seller(ask: Ask, listing: Listing) -> Dict[str, Any]:
    """What the seller's page is given. Nothing in it can lead back to the buyer."""
    name, code = item_name(listing.item), spoken_code(ask.code)
    wants = amount_words(ask.amount, ask.unit) if ask.amount else None
    if ask.outcome:
        say = phrase({"taken": "sell_ask_taken", "refused": "sell_ask_refused",
                      "cancelled": "sell_ask_cancelled"}[ask.outcome], item=name, code=code)
    elif ask.state == "asked":
        say = phrase("sell_ask_request", item=name, amount=wants) if wants \
            else phrase("sell_ask_request_plain", item=name)
    elif ask.state == "declined":
        say = phrase("sell_ask_declined", item=name)
    else:
        say = phrase("sell_ask_" + ask.how, item=name, code=code)
    return {"code": ask.code, "state": ask.state, "how": ask.how, "item": name, "wants": wants,
            "time": clock_words(ask.at)["en"],
            "away": phrase("sell_ask_away", distance=distance_words(ask.metres)) if ask.metres is not None else None,
            "outcome": ask.outcome, "say": say}
