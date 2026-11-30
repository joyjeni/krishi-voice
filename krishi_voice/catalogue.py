"""The fixed lists the app works from: services, districts, crops and the words that point to them.

Nothing here is learned or generated. Every answer the app gives comes from this file,
from the strings file, from a live weather forecast, or from a price file the owner supplies.

How a word in these lists is matched depends on its script (the rules are in router.py):

  Latin letters   whole words or phrases
  Kannada         word forms: the word, or the start of a longer form, so endings do not matter
  Tamil           the same: the word, or the start of a longer form
  Hindi           whole words, with their plural and oblique forms (कीड़ा also matches कीड़े, कीड़ों)

So Kannada and Tamil words are written here as stems where the last vowel changes (ತುಮಕೂರ for
ತುಮಕೂರು, மருந்த for மருந்து), and Hindi words are written as a speaker would write them.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------------------
# Services. "mode" says how the app can answer:
#   live       a free public source is called at the time of the question
#   file       answered only from a file the owner supplies (data/prices.csv)
#   fixed      a fixed safety line; the app does not diagnose
#   directory  the app cannot see this service's data; it says who handles it and where to go
# Keywords: (word, weight). A strong word counts 2 and a weak word counts 1.
# ---------------------------------------------------------------------------------------
SERVICES = {
    "weather": {
        "mode": "live",
        "name": {"en": "Weather and rain", "kn": "ಹವಾಮಾನ ಮತ್ತು ಮಳೆ", "hi": "मौसम और बारिश", "ta": "வானிலை மற்றும் மழை"},
        "keywords": [("rain", 2), ("rains", 2), ("raining", 2), ("rainfall", 2), ("weather", 2), ("forecast", 2),
                     ("monsoon", 2), ("barish", 2), ("baarish", 2), ("mausam", 2), ("male", 2), ("havamana", 2),
                     ("mazhai", 2), ("barsaat", 2), ("barsat", 2), ("barsega", 2), ("barsegi", 2),
                     ("ಮಳೆ", 2), ("ಹವಾಮಾನ", 2), ("ಮುನ್ಸೂಚನೆ", 2), ("ವೆದರ್", 2),
                     ("बारिश", 2), ("बरसात", 2), ("वर्षा", 2), ("मौसम", 2), ("पूर्वानुमान", 2), ("मानसून", 2),
                     ("बरसेगा", 2), ("बरसेगी", 2), ("वेदर", 2),
                     ("மழை", 2), ("வானிலை", 2), ("முன்னறிவிப்", 2), ("வெதர்", 2)],
    },
    "pest": {
        "mode": "fixed",
        "name": {"en": "Pest and disease advisory", "kn": "ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ", "hi": "कीट और रोग सलाह",
                 "ta": "பூச்சி மற்றும் நோய் ஆலோசனை"},
        "keywords": [("pest", 2), ("pests", 2), ("insect", 2), ("insects", 2), ("worm", 2), ("worms", 2),
                     ("armyworm", 2), ("disease", 2), ("fungus", 2), ("spray", 2), ("pesticide", 2),
                     ("yellow", 1), ("yellowing", 1), ("leaves", 1), ("leaf", 1), ("spots", 1), ("patches", 1),
                     ("eating", 1), ("wilting", 1), ("damage", 1), ("damaged", 1),
                     ("keeta", 2), ("roga", 2), ("hula", 2), ("hulu", 2), ("keeda", 2), ("poochi", 2),
                     # Hindi in Latin letters, as a voice keyboard set to Hinglish writes it
                     ("keede", 2), ("keedon", 2), ("kida", 2), ("kide", 2), ("keet", 2), ("keetnashak", 2),
                     ("rog", 2), ("bimari", 2), ("beemari", 2), ("sundi", 2), ("dawa", 2), ("dawai", 2),
                     ("davai", 2), ("chhidkav", 2), ("chidkav", 2),
                     ("peela", 1), ("peele", 1), ("peeli", 1), ("pila", 1), ("pili", 1), ("patte", 1),
                     ("pattiyan", 1), ("patton", 1), ("dhabba", 1), ("dhabbe", 1), ("sookh", 1), ("sookha", 1),
                     ("sookhi", 1), ("murjha", 1), ("nuksan", 1), ("nuksaan", 1), ("kharab", 1), ("kharaab", 1),
                     ("barbad", 1), ("barbaad", 1),
                     ("ಕೀಟ", 2), ("ರೋಗ", 2), ("ಹುಳ", 2), ("ಸಿಂಪಡ", 2), ("ಔಷಧ", 2), ("ಮದ್ದು", 2),
                     ("ಸ್ಪ್ರೇ", 2), ("ಫಂಗಸ್", 2),
                     ("ಹಳದಿ", 1), ("ಎಲೆ", 1), ("ಚುಕ್ಕೆ", 1), ("ಒಣಗ", 1), ("ಹಾನಿ", 1), ("ಹಾಳ", 1),
                     ("कीट", 2), ("कीड़ा", 2), ("रोग", 2), ("बीमारी", 2), ("इल्ली", 2), ("सुंडी", 2), ("फफूंद", 2),
                     ("कीटनाशक", 2), ("छिड़काव", 2), ("छिड़कना", 2), ("छिड़कूँ", 2), ("छिड़कें", 2), ("दवा", 2),
                     ("दवाई", 2), ("स्प्रे", 2),
                     ("पीला", 1), ("पीली", 1), ("पीलापन", 1), ("पत्ता", 1), ("पत्ती", 1), ("धब्बा", 1), ("सूख", 1),
                     ("सूखा", 1), ("सूखी", 1), ("मुरझा", 1), ("नुकसान", 1), ("खराब", 1), ("बर्बाद", 1), ("नष्ट", 1),
                     ("பூச்சி", 2), ("புழு", 2), ("நோய்", 2), ("மருந்த", 2), ("தெளி", 2),
                     ("பூஞ்ச", 2), ("ஸ்ப்ரே", 2),
                     ("மஞ்சள", 1), ("இலை", 1), ("புள்ளி", 1), ("வாடு", 1), ("வாடி", 1), ("காய்ந்", 1), ("கருகி", 1),
                     ("சேத", 1), ("பாதிப்", 1), ("பாதிக்க", 1), ("நாச", 1), ("அழிந்", 1)],
    },
    "price": {
        "mode": "file",
        "name": {"en": "Mandi price", "kn": "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ", "hi": "मंडी भाव", "ta": "சந்தை விலை"},
        "keywords": [("price", 2), ("prices", 2), ("rate", 2), ("rates", 2), ("mandi", 2), ("market", 2),
                     ("sell", 1), ("selling", 1), ("cost", 1), ("costs", 1), ("bele", 2), ("dara", 2), ("bhav", 2), ("bhaav", 2), ("daam", 2),
                     ("keemat", 2), ("vilai", 2), ("kimat", 2), ("bazaar", 2), ("bazar", 2),
                     ("bechna", 1), ("bechne", 1), ("bechni", 1), ("bechun", 1), ("bech", 1), ("bikri", 1),
                     ("ಬೆಲೆ", 2), ("ದರ", 2), ("ಮಾರುಕಟ್ಟೆ", 2), ("ಮಂಡಿ", 2), ("ರೇಟ್", 2), ("ರೇಟು", 2),
                     ("ಮಾರ್ಕೆಟ್", 2), ("ಮಾರ", 1),
                     ("भाव", 2), ("दाम", 2), ("कीमत", 2), ("रेट", 2), ("मंडी", 2), ("बाज़ार", 2), ("मूल्य", 2),
                     ("दर", 2), ("बेचना", 1), ("बेचने", 1), ("बेचूँ", 1), ("बेचनी", 1), ("बेच", 1), ("बिक्री", 1),
                     ("விலை", 2), ("சந்தை", 2), ("மண்டி", 2), ("மார்க்கெட்", 2), ("ரேட்", 2),
                     ("விற்க", 1), ("விற்பனை", 1), ("விக்கணும்", 1)],
    },
    "insurance": {
        "mode": "directory",
        "name": {"en": "Crop insurance", "kn": "ಬೆಳೆ ವಿಮೆ", "hi": "फसल बीमा", "ta": "பயிர் காப்பீடு"},
        "keywords": [("insurance", 2), ("insured", 2), ("pmfby", 2), ("bima", 2), ("beema", 2), ("vime", 2),
                     ("kaapeedu", 2),
                     ("claim", 1), ("compensation", 1), ("damage", 1), ("damaged", 1), ("loss", 1),
                     ("muavza", 1), ("muawza", 1), ("muaavza", 1), ("nuksan", 1), ("nuksaan", 1), ("kharab", 1),
                     ("kharaab", 1), ("barbad", 1), ("barbaad", 1),
                     ("ವಿಮೆ", 2), ("ಇನ್ಶೂರೆನ್ಸ್", 2), ("ಇನ್ಸೂರೆನ್ಸ್", 2), ("ಇನ್ಶುರೆನ್ಸ್", 2),
                     ("ಕ್ಲೈಮ್", 1), ("ಕ್ಲೇಮ್", 1), ("ಪರಿಹಾರ", 1), ("ಹಾನಿ", 1), ("ಹಾಳ", 1), ("ನಷ್ಟ", 1),
                     ("बीमा", 2), ("इंश्योरेंस", 2), ("इंशुरेंस", 2), ("इन्शुरन्स", 2),
                     ("क्लेम", 1), ("दावा", 1), ("मुआवज़ा", 1), ("नुकसान", 1), ("खराब", 1), ("बर्बाद", 1),
                     ("नष्ट", 1), ("हानि", 1), ("घाटा", 1),
                     ("காப்பீட", 2), ("இன்சூரன்ஸ்", 2), ("இன்ஷூரன்ஸ்", 2), ("இன்சுரன்ஸ்", 2),
                     ("கிளைம்", 1), ("க்ளைம்", 1), ("கிளெய்ம்", 1), ("இழப்பீட", 1), ("இழப்ப", 1), ("நஷ்ட", 1),
                     ("சேத", 1), ("பாதிப்", 1), ("பாதிக்க", 1), ("நாச", 1), ("அழிந்", 1)],
    },
    "pmkisan": {
        "mode": "directory",
        "name": {"en": "PM-KISAN payments", "kn": "ಪಿಎಂ ಕಿಸಾನ್ ಹಣ", "hi": "पीएम किसान का पैसा", "ta": "பிஎம் கிசான் பணம்"},
        "keywords": [("pmkisan", 2), ("pm kisan", 2), ("pm-kisan", 2), ("kisan samman", 2), ("installment", 2),
                     ("instalment", 2), ("kantu", 2), ("kist", 2), ("kisht", 2), ("samman nidhi", 2),
                     ("ಪಿಎಂ ಕಿಸಾನ್", 2), ("ಕಿಸಾನ್ ಸಮ್ಮಾನ್", 2), ("ಕಂತು", 2), ("pm ಕಿಸಾನ್", 2),
                     ("पीएम किसान", 2), ("पी एम किसान", 2), ("पीएमकिसान", 2), ("pm किसान", 2),
                     ("किसान सम्मान", 2), ("सम्मान निधि", 2), ("किस्त", 2), ("किश्त", 2),
                     ("பிஎம் கிசான்", 2), ("பி எம் கிசான்", 2), ("பிஎம்கிசான்", 2), ("pm கிசான்", 2),
                     ("கிசான் சம்மான்", 2), ("தவணை", 2)],
    },
    "helpline": {
        "mode": "directory",
        "name": {"en": "Farmer helpline", "kn": "ರೈತ ಸಹಾಯವಾಣಿ", "hi": "किसान हेल्पलाइन", "ta": "விவசாயி உதவி எண்"},
        "keywords": [("helpline", 2), ("call centre", 2), ("call center", 2), ("ಸಹಾಯವಾಣಿ", 2),
                     ("हेल्पलाइन", 2), ("हेल्पलाईन", 2), ("कॉल सेंटर", 2), ("सहायता नंबर", 2),
                     ("உதவி எண்", 2), ("ஹெல்ப்லைன்", 2), ("ஹெல்ப் லைன்", 2), ("கால் சென்டர்", 2), ("உதவி மைய", 2)],
    },
}

# The four large buttons shown when voice keeps failing.
BUTTON_SERVICES = ["weather", "pest", "price", "insurance"]

# Kisan Call Centre toll-free number, as published by ICAR and on mkisan.gov.in.
HELPLINE_NUMBER = "1800-180-1551"

# Words that ask for something the app must never give: the name of a chemical, or a dose.
UNSAFE_WORDS = ["dose", "dosage", "how much to spray", "which pesticide", "which medicine", "ml per",
                "kaun si dawa", "kaunsi dawa", "kaun si dawai", "kaunsi dawai", "kaun sa keetnashak",
                "kaunsa keetnashak", "kitni dawa", "kitni dawai", "kitna chhidkav", "khurak", "khuraak",
                "ಯಾವ ಔಷಧ", "ಎಷ್ಟು ಸಿಂಪಡ", "ಯಾವ ಮದ್ದು", "ಯಾವ ಕೀಟನಾಶಕ", "ಡೋಸ್",
                "खुराक", "डोज़", "कौन सी दवा", "कौनसी दवा", "कौन सी दवाई", "कौन सा कीटनाशक", "कितनी दवा",
                "कितना छिड़काव",
                "டோஸ்", "எந்த மருந்த", "என்ன மருந்த", "எவ்வளவு மருந்த", "எந்த பூச்சிக்கொல்லி",
                "எந்தப் பூச்சிக்கொல்லி"]
# Plain words for "amount". Inside a pest question they also bring the refusal line. On their own
# they prove nothing ("how much water?"), so they never choose a service.
AMOUNT_WORDS = ["ಪ್ರಮಾಣ", "मात्रा", "அளவு", "matra", "maatra"]

# Kannada and Tamil words that start like a keyword but mean something else, and English phrases
# that hold a keyword but mean something else ("seed rate" is not a price). They are taken out
# of the sentence before that keyword is looked for. (Hindi words are matched whole, so they
# need no such list.)
LOOKALIKES = {
    "ಹತ್ತಿ": ["ಹತ್ತಿರ", "ಹತ್ತಿದ", "ಹತ್ತಿತು", "ಹತ್ತಿಸ", "ಹತ್ತಿಕೊ"],   # "near", "has caught", "climbed": not cotton
    "ಹುಳ": ["ಹುಳಿ"],                                                # "sour": not a worm
    "ಇಲ್ಲ": ["ಇಲ್ಲಿ"],                                               # "here": not "no"
    "ಅಲ್ಲ": ["ಅಲ್ಲಿ"],                                               # "there": not "no"
    "ಬೇಡ": ["ಬೇಡಿಕೆ"],                                              # "demand": not "no"
    "rate": ["seed rate", "seeding rate", "interest rate", "growth rate"],   # not a price
    "rates": ["seed rates", "interest rates"],
    "ಉಡುಪಿ": ["ಉಡುಪಿನ"],                                            # "of clothing": not Udupi
    "ಕೊಡಗ": ["ಕೊಡಗಳ"],                                              # "pots": not Kodagu
    "உடுப்பி": ["உடுப்பில", "உடுப்பின"],                              # "in the dress": not Udupi
    "கொப்பள": ["கொப்பளம", "கொப்பளங்", "கொப்பளிக்", "கொப்பளித்"],        # "blister", "to gargle": not Koppal
    "மண்டி": ["மண்டியா"],                                           # the district Mandya: not a mandi
    "புழு": ["புழுதி", "புழுக்கம", "மண்புழு"],                          # "dust", "sultry heat", earthworm: not a pest
    "சேத": ["சேதி"],                                                # "news": not damage
    "தெளி": ["தெளிவ"],                                              # "clear, clearly": not spraying
    "வாடி": ["வாடிக்கை"],                                            # "customer, habit": not wilting
    "நெல்": ["நெல்லிக்க"],                                           # gooseberry: not paddy
    "பாக்கு": ["பாக்குற", "பாக்குது", "பாக்குவ"],                       # spoken forms of "to look": not arecanut
    "இல்ல": ["இல்லம", "இல்லத்"],                                     # "home": not "no"
}

# Short Tamil keywords that also count at the end of a compound word, because Tamil joins words:
# கனமழை ("heavy rain"), தண்டுப்புழு ("stem borer"), வாடல்நோய் ("wilt disease"), சந்தைவிலை ("market price").
# Other short Tamil keywords must start a word, so that ரேட் ("rate") is not found in கார்ப்பரேட் ("corporate").
TAMIL_COMPOUNDS = {"மழை", "புழு", "நோய்", "விலை"}

# ---------------------------------------------------------------------------------------
# Districts: all 31 districts of Karnataka. The first twelve were in the Round 1 prototype; the
# rest follow in alphabetical order. The names follow the State's current list: Ramanagara
# district was renamed Bengaluru South in May 2025 and Bengaluru Rural was renamed Bengaluru
# North in July 2025, and the older names are still understood.
# Coordinates are of each district's headquarters town, to two decimal places (about a
# kilometre), which is finer than the forecast grid.
#   kn_stem, kn_alt  the Kannada name without its last vowel sign, and other spellings and older
#                    names, also as stems, so that ತುಮಕೂರಿನಲ್ಲಿ ("in Tumakuru") still matches
#   hi, hi_alt       the Hindi name and other spellings (whole words)
#   ta, ta_stem      the Tamil name, and the stems it is recognised by (தும்கூர also matches தும்கூரில்)
#   alias            names in Latin letters; where the district is not named after its
#                    headquarters town, the town is listed too (Mangaluru, Karwar, Madikeri)
# A Kannada or Tamil district name is matched only at the start of a word. When one name sits
# inside another ("Bengaluru" in "Bengaluru North"), the longer name wins (router.py).
# ---------------------------------------------------------------------------------------
DISTRICTS = {
    "tumakuru": {
        "en": "Tumakuru", "kn": "ತುಮಕೂರು", "hi": "तुमकुरु", "ta": "தும்கூர்", "lat": 13.34, "lon": 77.10,
        "alias": ["tumkur", "tumakuru"], "kn_stem": "ತುಮಕೂರ", "kn_alt": ["ತುಮ್ಕೂರ"],
        "hi_alt": ["तुमकूरु", "तुमकुरू", "तुमकुर", "तुमकूर", "टुमकुर", "तुम्कुर"],
        "ta_stem": ["தும்கூர", "துமகூர", "தும்குர", "துமகுர", "டும்கூர"]},
    "kolar": {
        "en": "Kolar", "kn": "ಕೋಲಾರ", "hi": "कोलार", "ta": "கோலார்", "lat": 13.14, "lon": 78.13,
        "alias": ["kolar", "kolara"], "kn_stem": "ಕೋಲಾರ",
        "hi_alt": ["कोलर"],
        "ta_stem": ["கோலார"]},
    "mandya": {
        "en": "Mandya", "kn": "ಮಂಡ್ಯ", "hi": "मंड्या", "ta": "மண்டியா", "lat": 12.52, "lon": 76.90,
        "alias": ["mandya"], "kn_stem": "ಮಂಡ್ಯ",
        "hi_alt": ["मांड्या", "मंडया", "मांडया"],
        "ta_stem": ["மண்டியா", "மாண்டியா", "மண்ட்யா", "மாண்ட்யா"]},
    "mysuru": {
        "en": "Mysuru", "kn": "ಮೈಸೂರು", "hi": "मैसूरु", "ta": "மைசூர்", "lat": 12.30, "lon": 76.64,
        "alias": ["mysore", "mysuru"], "kn_stem": "ಮೈಸೂರ",
        "hi_alt": ["मैसूर", "मैसुरु", "मैसुर", "मैसूरू"],
        "ta_stem": ["மைசூர", "மைசுர"]},
    "bengaluru": {                       # Bengaluru Urban district; plain "Bengaluru" means this one
        "en": "Bengaluru Urban", "kn": "ಬೆಂಗಳೂರು ನಗರ", "hi": "बेंगलुरु शहरी", "ta": "பெங்களூரு நகரம்",
        "lat": 12.97, "lon": 77.59,
        "alias": ["bangalore", "bengaluru"], "kn_stem": "ಬೆಂಗಳೂರ", "kn_alt": ["ಬೆಂಗ್ಳೂರ"],
        "hi_alt": ["बेंगलुरु", "बेंगलूरु", "बेंगलुरू", "बेंगलूर", "बैंगलोर", "बेंगलोर", "बंगलौर", "बंगलोर", "बैंगलुरु",
                   "बंगलुरु"],
        "ta_stem": ["பெங்களூர", "பெங்களுர", "பங்களூர"]},
    "hassan": {
        "en": "Hassan", "kn": "ಹಾಸನ", "hi": "हासन", "ta": "ஹாசன்", "lat": 13.01, "lon": 76.10,
        "alias": ["hassan"], "kn_stem": "ಹಾಸನ",
        "hi_alt": ["हसन", "हस्सन"],
        "ta_stem": ["ஹாசன", "ஹாஸன", "ஹசன"]},
    "belagavi": {
        "en": "Belagavi", "kn": "ಬೆಳಗಾವಿ", "hi": "बेलगावी", "ta": "பெலகாவி", "lat": 15.85, "lon": 74.50,
        "alias": ["belgaum", "belagavi"], "kn_stem": "ಬೆಳಗಾವ", "kn_alt": ["ಬೆಳಗಾಂ", "ಬೆಳಗಾಮ"],
        "hi_alt": ["बेलगाम", "बेलगांव", "बेळगावी", "बेलगावि"],
        "ta_stem": ["பெலகாவி", "பெல்காவி", "பெளகாவி", "பெல்காம", "பெலகாம"]},
    "dharwad": {
        "en": "Dharwad", "kn": "ಧಾರವಾಡ", "hi": "धारवाड़", "ta": "தார்வாட்", "lat": 15.46, "lon": 75.01,
        "alias": ["dharwad", "dharwar"], "kn_stem": "ಧಾರವಾಡ",
        "hi_alt": ["धारवार"],
        "ta_stem": ["தார்வாட", "தார்வார", "தாரவாட"]},
    "ballari": {
        "en": "Ballari", "kn": "ಬಳ್ಳಾರಿ", "hi": "बल्लारी", "ta": "பல்லாரி", "lat": 15.14, "lon": 76.92,
        "alias": ["bellary", "ballari"], "kn_stem": "ಬಳ್ಳಾರ",
        "hi_alt": ["बेल्लारी", "बेलारी", "बलारी", "बळ्ळारी"],
        "ta_stem": ["பல்லாரி", "பெல்லாரி", "பள்ளாரி", "பெள்ளாரி"]},
    "kalaburagi": {
        "en": "Kalaburagi", "kn": "ಕಲಬುರಗಿ", "hi": "कलबुर्गी", "ta": "கலபுரகி", "lat": 17.33, "lon": 76.83,
        "alias": ["gulbarga", "kalaburagi"], "kn_stem": "ಕಲಬುರ", "kn_alt": ["ಕಲಬುರ್ಗ", "ಗುಲ್ಬರ್ಗ", "ಗುಲಬರ್ಗ"],
        "hi_alt": ["कलबुरगी", "कलबुरागी", "कलबुर्गि", "गुलबर्गा", "गुलबर्ग"],
        "ta_stem": ["கலபுரகி", "கலபுர்கி", "கல்புர்கி", "கலபுராகி", "குல்பர்க"]},
    "shivamogga": {
        "en": "Shivamogga", "kn": "ಶಿವಮೊಗ್ಗ", "hi": "शिवमोग्गा", "ta": "சிவமொக்கா", "lat": 13.93, "lon": 75.57,
        "alias": ["shimoga", "shivamogga"], "kn_stem": "ಶಿವಮೊಗ್ಗ", "kn_alt": ["ಶಿಮೊಗ್ಗ"],
        "hi_alt": ["शिवमोगा", "शिमोगा", "शिवमोग्ग", "शिमोग्गा"],
        "ta_stem": ["சிவமொக்க", "ஷிவமொக்க", "சிவமோக்க", "ஷிவமோக்க", "ஷிமோக", "சிமோக", "ஷிவமோக", "சிவமோக"]},
    "davanagere": {
        "en": "Davanagere", "kn": "ದಾವಣಗೆರೆ", "hi": "दावणगेरे", "ta": "தாவணகெரே", "lat": 14.46, "lon": 75.92,
        "alias": ["davangere", "davanagere"], "kn_stem": "ದಾವಣಗೆರ",
        "hi_alt": ["दावनगेरे", "दावणगेरा", "दावनगेरा", "दावणगिरी", "दावनगिरी", "दावणगेरी"],
        "ta_stem": ["தாவணகெர", "தாவணகர", "தாவண்கெர", "தாவண்கர", "தாவங்கெர", "தாவணகிரி"]},
    "bagalkote": {
        "en": "Bagalkote", "kn": "ಬಾಗಲಕೋಟೆ", "hi": "बागलकोट", "ta": "பாகல்கோட்", "lat": 16.18, "lon": 75.70,
        "alias": ["bagalkote", "bagalkot"], "kn_stem": "ಬಾಗಲಕೋಟ", "kn_alt": ["ಬಾಗಲ್ಕೋಟ"],
        "hi_alt": ["बागलकोटे", "बगलकोट"],
        "ta_stem": ["பாகல்கோட", "பகல்கோட"]},
    "bengaluru_north": {                 # Bengaluru Rural until July 2025; headquarters Doddaballapura
        "en": "Bengaluru North", "kn": "ಬೆಂಗಳೂರು ಉತ್ತರ", "hi": "बेंगलुरु उत्तर", "ta": "பெங்களூரு வடக்கு",
        "lat": 13.29, "lon": 77.54,
        "alias": ["bengaluru north", "bangalore north", "bengaluru rural", "bangalore rural", "doddaballapura",
                  "doddaballapur"],
        "kn_stem": "ಬೆಂಗಳೂರು ಉತ್ತರ", "kn_alt": ["ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ", "ಬೆಂಗಳೂರು ಗ್ರಾಮೀಣ", "ದೊಡ್ಡಬಳ್ಳಾಪುರ"],
        "hi_alt": ["बेंगलुरू उत्तर", "बैंगलोर उत्तर", "बेंगलुरु ग्रामीण", "बेंगलुरू ग्रामीण", "बैंगलोर ग्रामीण",
                   "बेंगलुरु रूरल", "बैंगलोर रूरल", "दोड्डबल्लापुर"],
        "ta_stem": ["பெங்களூரு வடக்க", "பெங்களூர் வடக்க", "பெங்களூரு ஊரக", "பெங்களூர் ஊரக",
                    "பெங்களூரு கிராமப்புற", "பெங்களூர் கிராமப்புற", "தொட்டபள்ளாப", "தொட்டபல்லாப"]},
    "bengaluru_south": {                 # Ramanagara district until May 2025; headquarters Ramanagara
        "en": "Bengaluru South", "kn": "ಬೆಂಗಳೂರು ದಕ್ಷಿಣ", "hi": "बेंगलुरु दक्षिण", "ta": "பெங்களூரு தெற்கு",
        "lat": 12.72, "lon": 77.28,
        "alias": ["bengaluru south", "bangalore south", "ramanagara", "ramanagar", "ramanagaram"],
        "kn_stem": "ಬೆಂಗಳೂರು ದಕ್ಷಿಣ", "kn_alt": ["ರಾಮನಗರ"],
        "hi_alt": ["बेंगलुरू दक्षिण", "बैंगलोर दक्षिण", "रामनगर", "रामनगरा", "रामानगर"],
        "ta_stem": ["பெங்களூரு தெற்க", "பெங்களூர் தெற்க", "ராமநகர", "இராமநகர"]},
    "bidar": {
        "en": "Bidar", "kn": "ಬೀದರ್", "hi": "बीदर", "ta": "பீதர்", "lat": 17.91, "lon": 77.52,
        "alias": ["bidar"], "kn_stem": "ಬೀದರ",
        "hi_alt": ["बिदर"],
        "ta_stem": ["பீதர", "பிதர", "பீடார"]},
    "chamarajanagara": {
        "en": "Chamarajanagara", "kn": "ಚಾಮರಾಜನಗರ", "hi": "चामराजनगर", "ta": "சாமராஜநகர்", "lat": 11.92, "lon": 76.94,
        "alias": ["chamarajanagara", "chamarajanagar", "chamrajnagar", "chamarajnagar"], "kn_stem": "ಚಾಮರಾಜನಗರ",
        "hi_alt": ["चामराजनगरा", "चामराजानगर"],
        "ta_stem": ["சாமராஜநகர", "சாம்ராஜ்நகர", "சாமராஜ்நகர", "சாம்ராஜநகர"]},
    "chikkaballapura": {
        "en": "Chikkaballapura", "kn": "ಚಿಕ್ಕಬಳ್ಳಾಪುರ", "hi": "चिक्कबल्लापुर", "ta": "சிக்கபள்ளாபூர்",
        "lat": 13.43, "lon": 77.73,
        "alias": ["chikkaballapura", "chikkaballapur", "chikballapur", "chickballapur"], "kn_stem": "ಚಿಕ್ಕಬಳ್ಳಾಪುರ",
        "hi_alt": ["चिकबल्लापुर", "चिक्कबल्लापुरा", "चिक्काबल्लापुर"],
        "ta_stem": ["சிக்கபள்ளாப", "சிக்கபல்லாப", "சிக்பள்ளாப", "சிக்பல்லாப"]},
    "chikkamagaluru": {
        "en": "Chikkamagaluru", "kn": "ಚಿಕ್ಕಮಗಳೂರು", "hi": "चिक्कमगलूरु", "ta": "சிக்கமகளூரு",
        "lat": 13.32, "lon": 75.77,
        "alias": ["chikkamagaluru", "chikkamagalur", "chikmagalur", "chickmagalur"], "kn_stem": "ಚಿಕ್ಕಮಗಳೂರ",
        "hi_alt": ["चिकमगलूर", "चिक्कमगलूर", "चिकमंगलूर", "चिक्कमगलुरु"],
        "ta_stem": ["சிக்கமகளூர", "சிக்மகளூர", "சிக்கமங்களூர", "சிக்மங்களூர"]},
    "chitradurga": {
        "en": "Chitradurga", "kn": "ಚಿತ್ರದುರ್ಗ", "hi": "चित्रदुर्ग", "ta": "சித்ரதுர்கா", "lat": 14.23, "lon": 76.40,
        "alias": ["chitradurga"], "kn_stem": "ಚಿತ್ರದುರ್ಗ",
        "hi_alt": ["चित्रदुर्गा"],
        "ta_stem": ["சித்ரதுர்க", "சித்திரதுர்க"]},
    "dakshina_kannada": {                # headquarters Mangaluru
        "en": "Dakshina Kannada", "kn": "ದಕ್ಷಿಣ ಕನ್ನಡ", "hi": "दक्षिण कन्नड़", "ta": "தட்சிண கன்னடா",
        "lat": 12.91, "lon": 74.86,
        "alias": ["dakshina kannada", "south canara", "south kanara", "mangaluru", "mangalore"],
        "kn_stem": "ದಕ್ಷಿಣ ಕನ್ನಡ", "kn_alt": ["ಮಂಗಳೂರ"],
        "hi_alt": ["दक्षिण कन्नडा", "मंगलुरु", "मंगलूरु", "मंगलौर", "मैंगलोर", "मंगलोर"],
        "ta_stem": ["தட்சிண கன்னட", "தக்ஷிண கன்னட", "தென் கன்னட", "மங்களூர"]},
    "gadag": {
        "en": "Gadag", "kn": "ಗದಗ", "hi": "गदग", "ta": "கதக்", "lat": 15.43, "lon": 75.63,
        "alias": ["gadag"], "kn_stem": "ಗದಗ",
        "hi_alt": ["गडग"],
        "ta_stem": ["கதக்"]},
    "haveri": {
        "en": "Haveri", "kn": "ಹಾವೇರಿ", "hi": "हावेरी", "ta": "ஹாவேரி", "lat": 14.79, "lon": 75.40,
        "alias": ["haveri"], "kn_stem": "ಹಾವೇರಿ",
        "hi_alt": ["हवेरी"],
        "ta_stem": ["ஹாவேரி", "ஆவேரி"]},
    "kodagu": {                          # headquarters Madikeri
        "en": "Kodagu", "kn": "ಕೊಡಗು", "hi": "कोडगु", "ta": "குடகு", "lat": 12.42, "lon": 75.74,
        "alias": ["kodagu", "coorg", "madikeri"], "kn_stem": "ಕೊಡಗ", "kn_alt": ["ಮಡಿಕೇರಿ"],
        "hi_alt": ["कोडागु", "कूर्ग", "कुर्ग", "मडिकेरी"],
        "ta_stem": ["குடகு", "குடகில", "கொடகு", "கொடகில", "கூர்க்", "மடிக்கேரி"]},
    "koppal": {
        "en": "Koppal", "kn": "ಕೊಪ್ಪಳ", "hi": "कोप्पल", "ta": "கொப்பள்", "lat": 15.35, "lon": 76.15,
        "alias": ["koppal", "koppala"], "kn_stem": "ಕೊಪ್ಪಳ",
        "hi_alt": ["कोप्पळ"],
        "ta_stem": ["கொப்பள", "கொப்பல"]},
    "raichur": {
        "en": "Raichur", "kn": "ರಾಯಚೂರು", "hi": "रायचूर", "ta": "ராய்ச்சூர்", "lat": 16.21, "lon": 77.36,
        "alias": ["raichur", "raichuru", "raichoor"], "kn_stem": "ರಾಯಚೂರ",
        "hi_alt": ["रायचुर"],
        "ta_stem": ["ராய்ச்சூர", "ராயச்சூர", "ரெய்ச்சூர", "இராய்ச்சூர"]},
    "udupi": {
        "en": "Udupi", "kn": "ಉಡುಪಿ", "hi": "उडुपी", "ta": "உடுப்பி", "lat": 13.34, "lon": 74.75,
        "alias": ["udupi", "udipi"], "kn_stem": "ಉಡುಪಿ",
        "hi_alt": ["उडुपि", "उदुपी"],
        "ta_stem": ["உடுப்பி", "உடுபி"]},
    "uttara_kannada": {                  # headquarters Karwar
        "en": "Uttara Kannada", "kn": "ಉತ್ತರ ಕನ್ನಡ", "hi": "उत्तर कन्नड़", "ta": "உத்தர கன்னடா",
        "lat": 14.81, "lon": 74.13,
        "alias": ["uttara kannada", "north canara", "north kanara", "karwar"],
        "kn_stem": "ಉತ್ತರ ಕನ್ನಡ", "kn_alt": ["ಕಾರವಾರ"],
        "hi_alt": ["उत्तर कन्नडा", "कारवार"],
        "ta_stem": ["உத்தர கன்னட", "வட கன்னட", "கார்வார"]},
    "vijayapura": {                      # Bijapur until 2014
        "en": "Vijayapura", "kn": "ವಿಜಯಪುರ", "hi": "विजयपुरा", "ta": "விஜயபுரா", "lat": 16.83, "lon": 75.71,
        "alias": ["vijayapura", "vijayapur", "bijapur"], "kn_stem": "ವಿಜಯಪುರ", "kn_alt": ["ಬಿಜಾಪುರ", "ವಿಜಾಪುರ"],
        "hi_alt": ["विजयपुर", "बीजापुर", "बिजापुर"],
        "ta_stem": ["விஜயபுர", "பீஜப்பூர", "பிஜப்பூர", "பீஜாப்பூர", "பிஜாப்பூர"]},
    "vijayanagara": {                    # formed in 2021; headquarters Hosapete
        "en": "Vijayanagara", "kn": "ವಿಜಯನಗರ", "hi": "विजयनगर", "ta": "விஜயநகரா", "lat": 15.27, "lon": 76.39,
        "alias": ["vijayanagara", "vijayanagar", "hosapete", "hospet"], "kn_stem": "ವಿಜಯನಗರ", "kn_alt": ["ಹೊಸಪೇಟ"],
        "hi_alt": ["विजयनगरा", "होसपेट", "होसपेटे"],
        "ta_stem": ["விஜயநகர", "ஹோஸ்பேட", "ஹொசபேட"]},
    "yadgir": {
        "en": "Yadgir", "kn": "ಯಾದಗಿರಿ", "hi": "यादगीर", "ta": "யாத்கிர்", "lat": 16.77, "lon": 77.14,
        "alias": ["yadgir", "yadgiri", "yadagiri"], "kn_stem": "ಯಾದಗಿರ", "kn_alt": ["ಯಾದಗೀರ"],
        "hi_alt": ["यादगिरि", "यादगिर", "यादगिरी"],
        "ta_stem": ["யாத்கிர", "யாதகிரி", "யாதகிர", "யாத்கீர"]},
}

# Crops.
#   alias    names in Latin letters: the English ones, and the Hindi ones as a voice keyboard set to
#            Hinglish writes them (tamatar, pyaz, makka)
#   kn_alt   other Kannada spellings and regional names (the Kannada name itself is always matched)
#   hi_alt   other Hindi names and spellings
#   ta_stem  the stems the Tamil name is recognised by
# A Kannada or Tamil crop name is matched only at the start of a word, so that ಜೋರಾಗಿ ("heavily")
# is not read as ರಾಗಿ (ragi).
CROPS = {
    "ragi": {
        "en": "ragi", "kn": "ರಾಗಿ", "hi": "रागी", "ta": "ராகி", "alias": ["ragi", "finger millet", "mandua", "madua", "nachni"],
        "hi_alt": ["मड़ुआ", "मंडुआ", "नाचनी"],
        "ta_stem": ["ராகி", "கேழ்வரக", "கேப்பை"]},
    "paddy": {
        "en": "paddy", "kn": "ಭತ್ತ", "hi": "धान", "ta": "நெல்", "alias": ["paddy", "rice", "dhan", "dhaan", "chawal", "chaval"],
        "hi_alt": ["चावल"],
        "ta_stem": ["நெல்", "அரிசி"]},
    "tomato": {
        "en": "tomato", "kn": "ಟೊಮೆಟೊ", "hi": "टमाटर", "ta": "தக்காளி", "alias": ["tomato", "tomatoes", "tamatar", "tamaatar"],
        "kn_alt": ["ಟೊಮೆಟ", "ಟೊಮ್ಯಾಟ", "ಟೊಮೇಟ", "ಟೊಮಾಟ", "ಟಮೋಟ", "ಟಮಾಟ", "ಟಮೆಟ", "ಟಮ್ಯಾಟ"],
        "hi_alt": ["टमाटो"],
        "ta_stem": ["தக்காளி"]},
    "maize": {
        "en": "maize", "kn": "ಮೆಕ್ಕೆಜೋಳ", "hi": "मक्का", "ta": "மக்காச்சோளம்", "alias": ["maize", "corn", "makka", "makki", "makai", "bhutta"],
        "kn_alt": ["ಮೆಕ್ಕೆ ಜೋಳ", "ಮುಸುಕಿನ ಜೋಳ", "ಮುಸುಕಿನಜೋಳ", "ಗೋವಿನ ಜೋಳ", "ಗೋವಿನಜೋಳ"],
        "hi_alt": ["मकई", "मक्की", "भुट्टा"],
        "ta_stem": ["மக்காச்சோள", "மக்கா சோள", "மக்காசோள"]},
    "cotton": {
        "en": "cotton", "kn": "ಹತ್ತಿ", "hi": "कपास", "ta": "பருத்தி", "alias": ["cotton", "kapas", "kapaas"],
        "hi_alt": [],
        "ta_stem": ["பருத்தி"]},
    "groundnut": {
        "en": "groundnut", "kn": "ಶೇಂಗಾ", "hi": "मूंगफली", "ta": "நிலக்கடலை", "alias": ["groundnut", "peanut", "mungfali", "moongfali", "moongphali", "mungphali"],
        "kn_alt": ["ಶೇಂಗ", "ಕಡಲೆಕಾಯಿ", "ಕಡ್ಲೆಕಾಯಿ", "ನೆಲಗಡಲೆ"],
        "hi_alt": ["मूँगफली"],
        "ta_stem": ["நிலக்கடல", "வேர்க்கடல", "கடலைக்காய"]},
    "sugarcane": {
        "en": "sugarcane", "kn": "ಕಬ್ಬು", "hi": "गन्ना", "ta": "கரும்பு", "alias": ["sugarcane", "ganna", "ganne"],
        "kn_alt": ["ಕಬ್ಬಿನ", "ಕಬ್ಬಿಗೆ", "ಕಬ್ಬನ್ನು"],
        "hi_alt": ["ईख", "ऊख"],
        "ta_stem": ["கரும்ப"]},
    "arecanut": {
        "en": "arecanut", "kn": "ಅಡಿಕೆ", "hi": "सुपारी", "ta": "பாக்கு", "alias": ["arecanut", "areca", "supari"],
        "kn_alt": ["ಅಡಕೆ"],
        "hi_alt": [],
        "ta_stem": ["பாக்கு", "கமுகு"]},
    "onion": {
        "en": "onion", "kn": "ಈರುಳ್ಳಿ", "hi": "प्याज़", "ta": "வெங்காயம்", "alias": ["onion", "onions", "pyaz", "pyaaz", "pyaj", "pyaaj", "kanda"],
        "kn_alt": ["ಉಳ್ಳಾಗಡ್ಡಿ", "ನೀರುಳ್ಳಿ"],
        "hi_alt": ["कांदा"],
        "ta_stem": ["வெங்காய"]},
}

YES_WORDS = ["yes", "yeah", "yep", "right", "correct", "ok", "okay", "haudu", "howdu", "houdu", "sari", "haan",
             "sahi", "theek", "aama", "aamam", "seri",
             "ಹೌದು", "ಹೌದ್ರಿ", "ಹೌದಪ್ಪ", "ಹೂಂ", "ಸರಿ", "ಆಯ್ತು",
             "हाँ", "सही", "ठीक", "बिल्कुल", "बिलकुल", "ओके",
             "ஆம்", "ஆமா", "சரி", "ஓகே"]
NO_WORDS = ["no", "nope", "wrong", "illa", "alla", "tappu", "nahi", "nahin", "galat", "illai", "vendam",
            "ಇಲ್ಲ", "ಇಲ್ರಿ", "ಅಲ್ಲ", "ತಪ್ಪು", "ಬೇಡ",
            "नहीं", "नही", "गलत",
            "இல்ல", "வேண்டாம்", "தவற", "தப்பு"]
# A yes-word that is negated means no: "not right", ಸರಿಯಿಲ್ಲ, सही नहीं, சரியில்லை. Without this list
# the app would take "not right" at the repeat-back as a yes.
NOT_YES = ["not", "isn t", "wasn t", "sahi nahi", "theek nahi", "sari illa", "sari illai",
           "ಸರಿಯಿಲ್ಲ", "ಸರಿಯಲ್ಲ", "ಸರಿಯಾಗಿಲ್ಲ", "ಸರಿ ಇಲ್ಲ", "ಸರಿ ಅಲ್ಲ",
           "सही नहीं", "सही नही", "ठीक नहीं", "ठीक नही",
           "சரியில்ல", "சரியல்ல", "சரி இல்ல", "சரி அல்ல", "சரியாக இல்ல"]

# Words that mark a follow-up which leans on the previous question.
FOLLOW_UP_WORDS = ["tomorrow", "next week", "and in", "what about", "also", "kal", "ನಾಳೆ", "ಮತ್ತೆ", "ಹಾಗಾದರೆ",
                   "कल", "अगले हफ़्ते", "अगले सप्ताह", "நாளை", "அடுத்த வாரம்", "அப்படியானால்"]
TOMORROW_WORDS = ["tomorrow", "naale", "naalai", "kal", "ನಾಳೆ", "कल", "நாளை"]

# Words for a later day. A forecast can use them; a price cannot, so a follow-up that names a
# day is never carried over to a price question.
LATER_WORDS = TOMORROW_WORDS + ["next week", "ಮುಂದಿನ ವಾರ", "अगले हफ़्ते", "अगले सप्ताह", "அடுத்த வாரம்"]

# Small joining words that may stand in a follow-up beside a place, a crop or a day: "And in
# Mandya?", "How about Mandya?", "Mandya district?", "ಮಂಡ್ಯದಲ್ಲಿ ಹೇಗಿದೆ?". They say nothing on
# their own. A sentence with any other word is a full question and not a follow-up, so "How to
# cultivate ragi?" is never answered with the last forecast (router.spare_words). The list is
# kept short on purpose: a follow-up worded with a word that is not here gets "please say the
# full question", which is safe, and a full question never gets the last answer.
JOINING_WORDS = ["and", "in", "at", "for", "of", "the", "a", "an", "then", "now", "too", "please", "district", "or",
                 "on", "how", "what", "about", "is", "it", "be", "will", "same", "as", "there", "that", "today",
                 "much", "my", "ok", "okay", "so",
                 "aur", "mein", "me", "ka", "ke", "ki", "bhi", "kya", "kaisa", "kaisi", "hai", "aaj",
                 "kitna", "kitne", "kitni", "mattu", "alli", "jille", "zila", "jila", "hege", "hegide", "eshtu",
                 "yeshtu", "ivattu", "enu", "yenu", "eppadi", "evvalavu", "evlo", "enna", "innaikku",
                 "ಮತ್ತು", "ಹಾಗೂ", "ಅಲ್ಲಿ", "ಕೂಡ", "ಈಗ", "ದಯವಿಟ್ಟು", "ಬಗ್ಗೆ", "ಏನು", "ಹೇಗೆ", "ಹೇಗಿದೆ", "ಹೇಗಿರುತ್ತದೆ",
                 "ಹೇಗಿರುತ್ತೆ",
                 "ಇಂದು", "ಇವತ್ತು", "ಅದೇ", "ಎಷ್ಟು", "ಇದೆ", "ನನ್ನ", "ಸಹ",
                 "और", "में", "का", "के", "की", "भी", "तो", "अब", "क्या", "कृपया", "पर", "वहां", "कैसा", "कैसी",
                 "है", "हैं", "रहेगा", "रहेगी", "होगा", "होगी", "आज", "वही", "कितना", "कितने", "कितनी",
                 "मेरा", "मेरी", "मेरे",
                 "மற்றும்", "அங்கே", "இப்போது", "கூட", "என்ன", "பற்றி", "தயவுசெய்து", "எப்படி", "இருக்கும்",
                 "இருக்கு", "உள்ளது", "இன்று", "இன்னைக்கு", "எவ்வளவு", "அதே", "என்"]
JOINING_STEMS = ["ಜಿಲ್ಲೆ", "மாவட்ட", "जिल"]          # "district", with whatever ending it has

# "How much is tomato?" has no price word. When a sentence names a crop, has one of these words
# and says nothing else (only joining words), it counts as a weak hint of a price question: the
# app asks "Is this about mandi price?" before it answers. With any other word in the sentence
# ("How much water does sugarcane need?") these words count for nothing.
HOW_MUCH_WORDS = ["how much", "kitna", "kitne", "kitni", "eshtu", "yeshtu", "evvalavu", "evlo",
                  "ಎಷ್ಟು", "कितना", "कितने", "कितनी", "எவ்வளவு"]
HOW_MUCH_WEIGHT = 1
