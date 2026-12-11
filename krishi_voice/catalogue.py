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
        "name": {"en": "Weather and rain", "kn": "ಹವಾಮಾನ ಮತ್ತು ಮಳೆ", "hi": "मौसम और बारिश", "ta": "வானிலை மற்றும் மழை", "te": "వాతావరణం మరియు వర్షం", "ml": "കാലാവസ്ഥയും മഴയും",
                 "mr": "हवामान आणि पाऊस"},
        "keywords": [("rain", 2), ("rains", 2), ("raining", 2), ("rainfall", 2), ("weather", 2), ("forecast", 2),
                     ("monsoon", 2), ("barish", 2), ("baarish", 2), ("mausam", 2), ("male", 2), ("havamana", 2),
                     ("mazhai", 2), ("barsaat", 2), ("barsat", 2), ("barsega", 2), ("barsegi", 2),
                     ("ಮಳೆ", 2), ("ಮಳಿ", 2), ("ಹವಾಮಾನ", 2), ("ಮುನ್ಸೂಚನೆ", 2), ("ವೆದರ್", 2),
                     ("बारिश", 2), ("बरसात", 2), ("वर्षा", 2), ("मौसम", 2), ("पूर्वानुमान", 2), ("मानसून", 2),
                     ("बरसेगा", 2), ("बरसेगी", 2), ("वेदर", 2),
                     ("மழை", 2), ("வானிலை", 2), ("முன்னறிவிப்", 2), ("வெதர்", 2),
                     ("వర్ష", 2), ("వాన", 2), ("వాతావరణ", 2), ("వెదర్", 2), ("రుతుపవన", 2), ("మాన్సూన్", 2),
                     ("వర్షపాత", 2), ("മഴ", 2), ("കാലാവസ്ഥ", 2), ("കാലവർഷ", 2), ("മൺസൂൺ", 2), ("വെതർ", 2),
                     ("മഴപ്രവചന", 2), ("पाऊस", 2), ("पावस", 2), ("हवामान", 2), ("मान्सून", 2), ("पर्जन्य", 2), ("वादळ", 1)],
    },
    "pest": {
        "mode": "fixed",
        "name": {"en": "Pest and disease advisory", "kn": "ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ", "hi": "कीट और रोग सलाह",
                 "ta": "பூச்சி மற்றும் நோய் ஆலோசனை", "te": "పురుగులు మరియు తెగుళ్ల సలహా", "ml": "കീട, രോഗ ഉപദേശം",
                 "mr": "कीड आणि रोग सल्ला"},
        "keywords": [("pest", 2), ("pests", 2), ("insect", 2), ("insects", 2), ("worm", 2), ("worms", 2),
                     ("armyworm", 2), ("disease", 2), ("fungus", 2), ("borer", 2), ("borers", 2), ("blight", 2), ("virus", 2), ("mosaic", 2), ("spray", 2), ("pesticide", 2),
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
                     ("ಕೀಟ", 2), ("ರೋಗ", 2), ("ಹುಳ", 2), ("ಕೊರಕ", 2), ("ನಂಜು", 2), ("ಸಿಂಪಡ", 2), ("ಔಷಧ", 2), ("ಔಷದ", 2), ("ಮದ್ದು", 2),
                     ("ಕೀಡಿ", 2), ("ನುಸಿ", 2), ("ಬಾಧೆ", 1),
                     ("ಸ್ಪ್ರೇ", 2), ("ಫಂಗಸ್", 2),
                     ("ಹಳದಿ", 1), ("ಎಲೆ", 1), ("ಚುಕ್ಕೆ", 1), ("ಒಣಗ", 1), ("ಸೊರಗ", 1), ("ಹಾನಿ", 1), ("ಹಾಳ", 1),
                     ("कीट", 2), ("कीड़ा", 2), ("रोग", 2), ("बीमारी", 2), ("इल्ली", 2), ("छेदक", 2), ("सुंडी", 2), ("फफूंद", 2),
                     ("कीटनाशक", 2), ("छिड़काव", 2), ("छिड़कना", 2), ("छिड़कूँ", 2), ("छिड़कें", 2), ("दवा", 2),
                     ("दवाई", 2), ("स्प्रे", 2),
                     ("पीला", 1), ("पीली", 1), ("पीलापन", 1), ("पत्ता", 1), ("पत्ती", 1), ("धब्बा", 1), ("सूख", 1),
                     ("सूखा", 1), ("सूखी", 1), ("मुरझा", 1), ("नुकसान", 1), ("खराब", 1), ("बर्बाद", 1), ("नष्ट", 1),
                     ("பூச்சி", 2), ("புழு", 2), ("துளைப்பான்", 2), ("நோய்", 2), ("மருந்த", 2), ("தெளி", 2),
                     ("பூஞ்ச", 2), ("ஸ்ப்ரே", 2),
                     ("மஞ்சள", 1), ("இலை", 1), ("புள்ளி", 1), ("வாடு", 1), ("வாடி", 1), ("காய்ந்", 1), ("கருகி", 1),
                     ("சேத", 1), ("பாதிப்", 1), ("பாதிக்க", 1), ("நாச", 1), ("அழிந்", 1),
                     ("పురుగు", 2), ("పురుగుల", 2), ("తెగులు", 2), ("తెగుళ", 2), ("చీడ", 2), ("కీటక", 2),
                     ("రోగం", 2), ("మందు", 2), ("పిచికారీ", 2), ("పిచికారి", 2), ("స్ప్రే", 2), ("ఫంగస్", 2),
                     ("శిలీంధ్ర", 2), ("వైరస్", 2), ("తొలుచు", 2), ("ఆకుముడత", 2), ("పసుపు", 1), ("పచ్చబడ", 1),
                     ("ఆకు", 1), ("ఆకులు", 1), ("మచ్చ", 1), ("ఎండిపో", 1), ("వాడిపో", 1), ("నష్ట", 1),
                     ("దెబ్బతిన్న", 1), ("దెబ్బతిన", 1), ("పాడై", 1), ("കീട", 2), ("പ്രാണി", 2), ("പുഴു", 2), ("രോഗ", 2), ("കുമിൾ", 2),
                     ("മരുന്ന", 2), ("തളി", 2), ("സ്പ്രേ", 2), ("ഫംഗസ്", 2), ("വൈറസ്", 2), ("തുരപ്പൻ", 2),
                     ("കീടനാശിനി", 2), ("മഞ്ഞ", 1), ("ഇല", 1), ("പുള്ളി", 1), ("ഉണങ്ങ", 1), ("വാടി", 1), ("നാശ", 1), ("നശിച്ച", 1),
                     ("നഷ്ട", 1), ("കേടു", 1), ("कीड", 2), ("किडी", 2), ("अळी", 2), ("अळ्या", 2), ("बुरशी", 2), ("कीटकनाशक", 2), ("फवारणी", 2), ("फवारू", 2), ("फवारायचे", 2), ("औषध", 2), ("पिवळी", 1), ("पिवळे", 1), ("पाने", 1), ("डाग", 1), ("सुकले", 1), ("सुकत", 1), ("वाळले", 1), ("वाळत", 1), ("कोमेजले", 1)],
    },
    "price": {
        "mode": "file",
        "name": {"en": "Mandi price", "kn": "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ", "hi": "मंडी भाव", "ta": "சந்தை விலை", "te": "మార్కెట్ ధర", "ml": "ചന്ത വില",
                 "mr": "बाजारभाव"},
        "keywords": [("price", 2), ("prices", 2), ("rate", 2), ("rates", 2), ("mandi", 2), ("market", 2),
                     ("sell", 1), ("selling", 1), ("cost", 1), ("costs", 1), ("bele", 2), ("dara", 2), ("dharane", 2), ("bhav", 2), ("bhaav", 2), ("daam", 2),
                     ("keemat", 2), ("vilai", 2), ("kimat", 2), ("bazaar", 2), ("bazar", 2),
                     ("bechna", 1), ("bechne", 1), ("bechni", 1), ("bechun", 1), ("bech", 1), ("bikri", 1),
                     ("ಬೆಲೆ", 2), ("ದರ", 2), ("ಧಾರಣೆ", 2), ("ಧಾರಣಿ", 2), ("ಮಾರುಕಟ್ಟೆ", 2), ("ಮಂಡಿ", 2), ("ರೇಟ್", 2), ("ರೇಟು", 2),
                     ("ರೇಟ", 2),
                     ("ಮಾರ್ಕೆಟ್", 2), ("ಮಾರ", 1),
                     ("भाव", 2), ("दाम", 2), ("कीमत", 2), ("रेट", 2), ("मंडी", 2), ("बाज़ार", 2), ("मूल्य", 2),
                     ("दर", 2), ("बेचना", 1), ("बेचने", 1), ("बेचूँ", 1), ("बेचनी", 1), ("बेच", 1), ("बिक्री", 1),
                     ("விலை", 2), ("சந்தை", 2), ("மண்டி", 2), ("மார்க்கெட்", 2), ("ரேட்", 2),
                     ("விற்க", 1), ("விற்பனை", 1), ("விக்கணும்", 1),
                     ("ధర", 2), ("రేటు", 2), ("రేట్", 2), ("మార్కెట్", 2), ("మండీ", 2), ("గిట్టుబాటు", 2),
                     ("అమ్మాల", 1), ("అమ్మకం", 1), ("అమ్మకా", 1), ("అమ్మితే", 1), ("విక్రయ", 1), ("വില", 2),
                     ("ചന്ത", 2), ("മാർക്കറ്റ്", 2), ("റേറ്റ്", 2), ("വിപണി", 2), ("വിൽക്ക", 1), ("വിൽപ്പന", 1),
                     ("വിറ്റാൽ", 1), ("बाजारभाव", 2), ("किंमत", 2), ("किमत", 2), ("बाजार", 2), ("विकायचा", 1), ("विकायचे", 1), ("विकायची", 1), ("विकू", 1), ("विक्री", 1)],
    },
    "insurance": {
        "mode": "directory",
        "name": {"en": "Crop insurance", "kn": "ಬೆಳೆ ವಿಮೆ", "hi": "फसल बीमा", "ta": "பயிர் காப்பீடு", "te": "పంట బీమా", "ml": "വിള ഇൻഷുറൻസ്",
                 "mr": "पीक विमा"},
        # Loss, damage and compensation words also fit the state's crop-loss relief (Raitha Bele Parihara)
        # and pest damage. With none of the strong words, insurance scores 1 at most, so the app asks.
        "needs_strong_word": True,
        "keywords": [("insurance", 2), ("insured", 2), ("pmfby", 2), ("bima", 2), ("beema", 2), ("vime", 2),
                     ("kaapeedu", 2), ("fasal bhima", 2),
                     ("claim", 1), ("compensation", 1), ("damage", 1), ("damaged", 1), ("loss", 1),
                     ("muavza", 1), ("muawza", 1), ("muaavza", 1), ("nuksan", 1), ("nuksaan", 1), ("kharab", 1),
                     ("kharaab", 1), ("barbad", 1), ("barbaad", 1),
                     ("ವಿಮೆ", 2), ("ವಿಮಾ", 2), ("ಬಿಮಾ", 2), ("ಬಿಮೆ", 2), ("ಫಸಲ್ ಭೀಮ", 2), ("ಫಸಲ್ ಬೀಮ", 2), ("ಭೀಮ ಯೋಜನೆ", 2), ("ಭೀಮಾ ಯೋಜನೆ", 2),   # "Fasal Bima Yojana" as it is heard
                     ("ಇನ್ಶೂರೆನ್ಸ್", 2), ("ಇನ್ಸೂರೆನ್ಸ್", 2), ("ಇನ್ಶುರೆನ್ಸ್", 2),
                     ("ಪಿಎಂಎಫ್‌ಬಿವೈ", 2), ("ಪಿಎಂಎಫ್ಬಿವೈ", 2), ("ಪಿ ಎಂ ಎಫ್ ಬಿ ವೈ", 2),
                     ("ಕ್ಲೈಮ್", 1), ("ಕ್ಲೇಮ್", 1), ("ಪರಿಹಾರ", 1), ("ಹಾನಿ", 1), ("ಹಾಳ", 1), ("ನಷ್ಟ", 1),
                     ("बीमा", 2), ("इंश्योरेंस", 2), ("इंशुरेंस", 2), ("इन्शुरन्स", 2),
                     ("क्लेम", 1), ("दावा", 1), ("मुआवज़ा", 1), ("नुकसान", 1), ("खराब", 1), ("बर्बाद", 1),
                     ("नष्ट", 1), ("हानि", 1), ("घाटा", 1),
                     ("காப்பீட", 2), ("இன்சூரன்ஸ்", 2), ("இன்ஷூரன்ஸ்", 2), ("இன்சுரன்ஸ்", 2),
                     ("கிளைம்", 1), ("க்ளைம்", 1), ("கிளெய்ம்", 1), ("இழப்பீட", 1), ("இழப்ப", 1), ("நஷ்ட", 1),
                     ("சேத", 1), ("பாதிப்", 1), ("பாதிக்க", 1), ("நாச", 1), ("அழிந்", 1),
                     ("బీమా", 2), ("భీమా", 2), ("ఇన్సూరెన్స్", 2), ("ఇన్సురెన్స్", 2), ("ఇన్సూరెన్సు", 2),
                     ("క్లెయిమ్", 1), ("క్లెయిం", 1), ("నష్టపరిహార", 1), ("పరిహారం", 1), ("నష్ట", 1),
                     ("దెబ్బతిన్న", 1), ("దెబ్బతిన", 1), ("ഇൻഷുറൻസ്", 2), ("ഇൻഷൂറൻസ്", 2), ("ബീമ", 2), ("ക്ലെയിം", 1),
                     ("നഷ്ടപരിഹാര", 1), ("നഷ്ട", 1), ("നാശ", 1), ("നശിച്ച", 1), ("विमा", 2), ("विम्याचा", 2), ("विम्याचे", 2), ("भरपाई", 1)],
    },
    "pmkisan": {
        "mode": "directory",
        "name": {"en": "PM-KISAN payments", "kn": "ಪಿಎಂ ಕಿಸಾನ್ ಹಣ", "hi": "पीएम किसान का पैसा", "ta": "பிஎம் கிசான் பணம்", "te": "పీఎం కిసాన్ డబ్బు", "ml": "പിഎം കിസാൻ തുക",
                 "mr": "पीएम किसान हप्ता"},
        "keywords": [("pmkisan", 2), ("pm kisan", 2), ("pm-kisan", 2), ("kisan samman", 2), ("installment", 2),
                     ("instalment", 2), ("kantu", 2), ("kist", 2), ("kisht", 2), ("samman nidhi", 2),
                     ("ಪಿಎಂ ಕಿಸಾನ್", 2), ("ಕಿಸಾನ್ ಸಮ್ಮಾನ್", 2), ("ಕಂತು", 2), ("pm ಕಿಸಾನ್", 2),
                     ("ಪಿ ಎಂ ಕಿಸಾನ್", 2), ("ಪಿಎನ್ ಕಿಸಾನ್", 2), ("ಪಿ ಎನ್ ಕಿಸಾನ್", 2),     # as speech recognition writes it
                     ("पीएम किसान", 2), ("पी एम किसान", 2), ("पीएमकिसान", 2), ("pm किसान", 2),
                     ("किसान सम्मान", 2), ("सम्मान निधि", 2), ("किस्त", 2), ("किश्त", 2),
                     ("பிஎம் கிசான்", 2), ("பி எம் கிசான்", 2), ("பிஎம்கிசான்", 2), ("pm கிசான்", 2),
                     ("கிசான் சம்மான்", 2), ("தவணை", 2),
                     ("పీఎం కిసాన్", 2), ("పిఎం కిసాన్", 2), ("పీ ఎం కిసాన్", 2), ("పీఎంకిసాన్", 2),
                     ("కిసాన్ సమ్మాన్", 2), ("విడత", 2), ("pm కిసాన్", 2), ("പിഎം കിസാൻ", 2), ("പി എം കിസാൻ", 2),
                     ("പിഎംകിസാൻ", 2), ("കിസാൻ സമ്മാൻ", 2), ("ഗഡു", 2), ("pm കിസാൻ", 2), ("हप्ता", 2), ("हप्त्याचा", 2), ("सन्मान निधी", 2)],
    },
    "helpline": {
        "mode": "directory",
        "name": {"en": "Farmer helpline", "kn": "ರೈತ ಸಹಾಯವಾಣಿ", "hi": "किसान हेल्पलाइन", "ta": "விவசாயி உதவி எண்", "te": "రైతు సహాయ నంబర్", "ml": "കർഷക ഹെൽപ്‌ലൈൻ",
                 "mr": "शेतकरी हेल्पलाइन"},
        "keywords": [("helpline", 2), ("call centre", 2), ("call center", 2), ("toll free", 2), ("ಸಹಾಯವಾಣಿ", 2),
                     ("ಹೆಲ್ಪ್‌ಲೈನ್", 2), ("ಹೆಲ್ಪ್ಲೈನ್", 2), ("ಹೆಲ್ಪ್ ಲೈನ್", 2), ("ಕಾಲ್ ಸೆಂಟರ್", 2), ("ಟೋಲ್ ಫ್ರೀ", 2),
                     ("हेल्पलाइन", 2), ("हेल्पलाईन", 2), ("कॉल सेंटर", 2), ("सहायता नंबर", 2),
                     ("உதவி எண்", 2), ("ஹெல்ப்லைன்", 2), ("ஹெல்ப் லைன்", 2), ("கால் சென்டர்", 2), ("உதவி மைய", 2),
                     ("హెల్ప్‌లైన్", 2), ("హెల్ప్ లైన్", 2), ("కాల్ సెంటర్", 2), ("టోల్ ఫ్రీ", 2),
                     ("సహాయ కేంద్ర", 2), ("ഹെൽപ്‌ലൈൻ", 2), ("ഹെൽപ് ലൈൻ", 2), ("കോൾ സെന്റർ", 2), ("ടോൾ ഫ്രീ", 2),
                     ("സഹായ നമ്പർ", 2), ("मदत क्रमांक", 2), ("हेल्पलाईन नंबर", 2)],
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
                "ಯಾವ ಔಷಧ", "ಯಾವ ಔಷದ", "ಎಷ್ಟು ಸಿಂಪಡ", "ಯಾವ ಮದ್ದು", "ಯಾವ ಕೀಟನಾಶಕ", "ಡೋಸ್",
                "खुराक", "डोज़", "कौन सी दवा", "कौनसी दवा", "कौन सी दवाई", "कौन सा कीटनाशक", "कितनी दवा",
                "कितना छिड़काव",
                "டோஸ்", "எந்த மருந்த", "என்ன மருந்த", "எவ்வளவு மருந்த", "எந்த பூச்சிக்கொல்லி",
                "எந்தப் பூச்சிக்கொல்லி",
                "ఏ మందు", "ఎంత మందు", "ఏ పురుగుమందు", "డోస్", "ഏത് മരുന്ന്", "എത്ര മരുന്ന്", "ഏത് കീടനാശിനി",
                "ഡോസ്", "कोणते औषध", "कोणतं औषध", "कोणते कीटनाशक", "किती फवारू", "औषधाचे प्रमाण", "डोस"]
# Plain words for "amount". Inside a pest question they also bring the refusal line. On their own
# they prove nothing ("how much water?"), so they never choose a service.
AMOUNT_WORDS = ["ಪ್ರಮಾಣ", "मात्रा", "அளவு", "matra", "maatra", "మోతాదు", "పరిమాణం", "അളവ്", "प्रमाण"]

# Kannada and Tamil words that start like a keyword but mean something else, and English phrases
# that hold a keyword but mean something else ("seed rate" is not a price). They are taken out
# of the sentence before that keyword is looked for. (Hindi words are matched whole, so they
# need no such list.)
LOOKALIKES = {
    "ಮಳಿ": ["ಮಳಿಗೆ"],                       # ಮಳಿಗೆ "shop" is not ಮಳಿ, the northern word for rain
    "ವಿಮಾ": ["ವಿಮಾನ"],                      # ವಿಮಾನ "aeroplane" is not ವಿಮಾ "insurance"
    "ಎಲೆ": ["ಎಲೆಕೋಸ"],                     # ಎಲೆಕೋಸು "cabbage" is a crop, not ಎಲೆ "leaf"
    "ಹಸು": ["ಹಸುರ"],                       # ಹಸುರು "green" (ಹಸುರೆಲೆ ಗೊಬ್ಬರ, green manure) is not ಹಸು "cow"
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
    # Telugu and Malayalam
    "ధర": ["ధరించ", "ధరిస్త", "ధరణి"],                               # "to wear", "earth": not a price
    "వాన": ["వానర"],                                                # "monkey": not rain
    "మందు": ["మందుగుండు"],                                          # "ammunition": not a medicine
    "വില": ["വിലക്ക", "വിലാസ", "വിലയിരുത്ത"],                         # "ban", "address", "to assess": not a price
    "മഞ്ഞ": ["മഞ്ഞള"],                                             # turmeric: not yellow leaves
    "തളി": ["തളിര"],                                               # "sprout": not spraying
    "ചന്ത": ["ചന്തമ"],                                              # "beauty": not a market
    "വാടി": ["വാടിക", "വാടക"],                                       # "garden", "rent": not wilting
}

# Short Tamil keywords that also count at the end of a compound word, because Tamil joins words:
# கனமழை ("heavy rain"), தண்டுப்புழு ("stem borer"), வாடல்நோய் ("wilt disease"), சந்தைவிலை ("market price").
# Other short Tamil keywords must start a word, so that ரேட் ("rate") is not found in கார்ப்பரேட் ("corporate").
TAMIL_COMPOUNDS = {"மழை", "புழு", "நோய்", "விலை", "മഴ"}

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
# "kn_say": other spoken names of a district, written in full. Used only to find the nearest name for a
# spoken reply that was misheard (router.guess_district).
DISTRICTS = {
    "tumakuru": {
        "en": "Tumakuru", "kn": "ತುಮಕೂರು", "hi": "तुमकुरु", "ta": "தும்கூர்", "lat": 13.34, "lon": 77.10,
        "alias": ["tumkur", "tumakuru"], "kn_stem": "ತುಮಕೂರ", "kn_say": ["ತುಮ್ಕೂರು"], "kn_alt": ["ತುಮ್ಕೂರ"],
        "hi_alt": ["तुमकूरु", "तुमकुरू", "तुमकुर", "तुमकूर", "टुमकुर", "तुम्कुर"],
        "ta_stem": ["தும்கூர", "துமகூர", "தும்குர", "துமகுர", "டும்கூர"],
        "te": "తుమకూరు",
        "ml": "തുമകൂരു",
        "te_stem": ["తుమకూరు", "తుంకూరు"],
        "ml_stem": ["തുമകൂരു", "തുംകൂർ", "തുംകൂര", "തുംകൂറ"],
        "mr": "तुमकूर",
        "mr_alt": ["तुमकुरु"]},
    "kolar": {
        "en": "Kolar", "kn": "ಕೋಲಾರ", "hi": "कोलार", "ta": "கோலார்", "lat": 13.14, "lon": 78.13,
        "alias": ["kolar", "kolara"], "kn_stem": "ಕೋಲಾರ",
        "hi_alt": ["कोलर"],
        "ta_stem": ["கோலார"],
        "te": "కోలార్",
        "ml": "കോലാർ",
        "te_stem": ["కోలార్", "కోలార"],
        "ml_stem": ["കോലാർ", "കോലാര", "കോലാറ"],
        "mr": "कोलार",
        "mr_alt": []},
    "mandya": {
        "en": "Mandya", "kn": "ಮಂಡ್ಯ", "hi": "मंड्या", "ta": "மண்டியா", "lat": 12.52, "lon": 76.90,
        "alias": ["mandya"], "kn_stem": "ಮಂಡ್ಯ",
        "hi_alt": ["मांड्या", "मंडया", "मांडया"],
        "ta_stem": ["மண்டியா", "மாண்டியா", "மண்ட்யா", "மாண்ட்யா"],
        "te": "మండ్య",
        "ml": "മണ്ഡ്യ",
        "te_stem": ["మండ్య"],
        "ml_stem": ["മണ്ഡ്യ"],
        "mr": "मंड्या",
        "mr_alt": []},
    "mysuru": {
        "en": "Mysuru", "kn": "ಮೈಸೂರು", "hi": "मैसूरु", "ta": "மைசூர்", "lat": 12.30, "lon": 76.64,
        "alias": ["mysore", "mysuru"], "kn_stem": "ಮೈಸೂರ",
        "hi_alt": ["मैसूर", "मैसुरु", "मैसुर", "मैसूरू"],
        "ta_stem": ["மைசூர", "மைசுர"],
        "te": "మైసూరు",
        "ml": "മൈസൂരു",
        "te_stem": ["మైసూరు", "మైసూర్", "మైసూర"],
        "ml_stem": ["മൈസൂരു", "മൈസൂർ", "മൈസൂര", "മൈസൂറ"],
        "mr": "म्हैसूर",
        "mr_alt": ["मैसूर"]},
    "bengaluru": {                       # Bengaluru Urban district; plain "Bengaluru" means this one
        "en": "Bengaluru Urban", "kn": "ಬೆಂಗಳೂರು ನಗರ", "hi": "बेंगलुरु शहरी", "ta": "பெங்களூரு நகரம்",
        "lat": 12.97, "lon": 77.59,
        "alias": ["bangalore", "bengaluru"], "kn_stem": "ಬೆಂಗಳೂರ", "kn_say": ["ಬೆಂಗಳೂರು"], "kn_alt": ["ಬೆಂಗ್ಳೂರ"],
        "hi_alt": ["बेंगलुरु", "बेंगलूरु", "बेंगलुरू", "बेंगलूर", "बैंगलोर", "बेंगलोर", "बंगलौर", "बंगलोर", "बैंगलुरु",
                   "बंगलुरु"],
        "ta_stem": ["பெங்களூர", "பெங்களுர", "பங்களூர"],
        "te": "బెంగళూరు నగరం",
        "ml": "ബെംഗളൂരു നഗരം",
        "te_stem": ["బెంగళూరు నగరం", "బెంగళూరు నగర", "బెంగళూరు", "బెంగుళూరు"],
        "ml_stem": ["ബെംഗളൂരു നഗരം", "ബെംഗളൂരു നഗര", "ബെംഗളൂരു", "ബാംഗ്ലൂർ", "ബാംഗ്ലൂര", "ബെംഗളൂരു നഗറ", "ബാംഗ്ലൂറ"],
        "mr": "बंगळूर शहर",
        "mr_alt": ["बंगळूर", "बंगळुरू", "बेंगळुरू", "बंगलोर"]},
    "hassan": {
        "en": "Hassan", "kn": "ಹಾಸನ", "hi": "हासन", "ta": "ஹாசன்", "lat": 13.01, "lon": 76.10,
        "alias": ["hassan"], "kn_stem": "ಹಾಸನ",
        "hi_alt": ["हसन", "हस्सन"],
        "ta_stem": ["ஹாசன", "ஹாஸன", "ஹசன"],
        "te": "హాసన్",
        "ml": "ഹാസൻ",
        "te_stem": ["హాసన్", "హాసన"],
        "ml_stem": ["ഹാസൻ", "ഹാസന"],
        "mr": "हासन",
        "mr_alt": []},
    "belagavi": {
        "en": "Belagavi", "kn": "ಬೆಳಗಾವಿ", "hi": "बेलगावी", "ta": "பெலகாவி", "lat": 15.85, "lon": 74.50,
        "alias": ["belgaum", "belagavi"], "kn_stem": "ಬೆಳಗಾವ", "kn_say": ["ಬೆಳಗಾಂ"], "kn_alt": ["ಬೆಳಗಾಂ", "ಬೆಳಗಾಮ", "ಬೆಳಗಾನ"],
        "hi_alt": ["बेलगाम", "बेलगांव", "बेळगावी", "बेलगावि"],
        "ta_stem": ["பெலகாவி", "பெல்காவி", "பெளகாவி", "பெல்காம", "பெலகாம"],
        "te": "బెళగావి",
        "ml": "ബെളഗാവി",
        "te_stem": ["బెళగావి", "బెలగావి", "బెల్గాం", "బెల్గా"],
        "ml_stem": ["ബെളഗാവി", "ബെൽഗാം", "ബെല്ഗാ"],
        "mr": "बेळगाव",
        "mr_alt": ["बेळगावी", "बेलगाव"]},
    "dharwad": {
        "en": "Dharwad", "kn": "ಧಾರವಾಡ", "hi": "धारवाड़", "ta": "தார்வாட்", "lat": 15.46, "lon": 75.01,
        "alias": ["dharwad", "dharwar"], "kn_stem": "ಧಾರವಾಡ", "kn_say": ["ದಾರವಾಡ"],
        "hi_alt": ["धारवार"],
        "ta_stem": ["தார்வாட", "தார்வார", "தாரவாட"],
        "te": "ధార్వాడ్",
        "ml": "ധാർവാഡ്",
        "te_stem": ["ధార్వాడ్", "ధార్వాడ", "ధారవాడ"],
        "ml_stem": ["ധാർവാഡ്", "ധാര്വാഡ"],
        "mr": "धारवाड",
        "mr_alt": []},
    "ballari": {
        "en": "Ballari", "kn": "ಬಳ್ಳಾರಿ", "hi": "बल्लारी", "ta": "பல்லாரி", "lat": 15.14, "lon": 76.92,
        "alias": ["bellary", "ballari"], "kn_stem": "ಬಳ್ಳಾರ",
        "hi_alt": ["बेल्लारी", "बेलारी", "बलारी", "बळ्ळारी"],
        "ta_stem": ["பல்லாரி", "பெல்லாரி", "பள்ளாரி", "பெள்ளாரி"],
        "te": "బళ్ళారి",
        "ml": "ബല്ലാരി",
        "te_stem": ["బళ్ళారి", "బళ్లారి", "బల్లారి"],
        "ml_stem": ["ബല്ലാരി", "ബെല്ലാരി"],
        "mr": "बळ्ळारी",
        "mr_alt": ["बेळ्ळारी"]},
    "kalaburagi": {
        "en": "Kalaburagi", "kn": "ಕಲಬುರಗಿ", "hi": "कलबुर्गी", "ta": "கலபுரகி", "lat": 17.33, "lon": 76.83,
        "alias": ["gulbarga", "kalaburagi"], "kn_stem": "ಕಲಬುರ", "kn_say": ["ಗುಲ್ಬರ್ಗಾ", "ಕಲಬುರ್ಗಿ"], "kn_alt": ["ಕಲಬುರ್ಗ", "ಗುಲ್ಬರ್ಗ", "ಗುಲಬರ್ಗ"],
        "hi_alt": ["कलबुरगी", "कलबुरागी", "कलबुर्गि", "गुलबर्गा", "गुलबर्ग"],
        "ta_stem": ["கலபுரகி", "கலபுர்கி", "கல்புர்கி", "கலபுராகி", "குல்பர்க"],
        "te": "కలబురగి",
        "ml": "കലബുറഗി",
        "te_stem": ["కలబురగి", "గుల్బర్గా"],
        "ml_stem": ["കലബുറഗി", "ഗുൽബർഗ"],
        "mr": "गुलबर्गा",
        "mr_alt": ["कलबुर्गी"]},
    "shivamogga": {
        "en": "Shivamogga", "kn": "ಶಿವಮೊಗ್ಗ", "hi": "शिवमोग्गा", "ta": "சிவமொக்கா", "lat": 13.93, "lon": 75.57,
        "alias": ["shimoga", "shivamogga"], "kn_stem": "ಶಿವಮೊಗ್ಗ", "kn_say": ["ಶಿಮೊಗ್ಗ"], "kn_alt": ["ಶಿಮೊಗ್ಗ"],
        "hi_alt": ["शिवमोगा", "शिमोगा", "शिवमोग्ग", "शिमोग्गा"],
        "ta_stem": ["சிவமொக்க", "ஷிவமொக்க", "சிவமோக்க", "ஷிவமோக்க", "ஷிமோக", "சிமோக", "ஷிவமோக", "சிவமோக"],
        "te": "శివమొగ్గ",
        "ml": "ശിവമൊഗ്ഗ",
        "te_stem": ["శివమొగ్గ", "షిమోగా"],
        "ml_stem": ["ശിവമൊഗ്ഗ", "ഷിമോഗ"],
        "mr": "शिमोगा",
        "mr_alt": ["शिवमोग्गा"]},
    "davanagere": {
        "en": "Davanagere", "kn": "ದಾವಣಗೆರೆ", "hi": "दावणगेरे", "ta": "தாவணகெரே", "lat": 14.46, "lon": 75.92,
        "alias": ["davangere", "davanagere"], "kn_stem": "ದಾವಣಗೆರ",
        "hi_alt": ["दावनगेरे", "दावणगेरा", "दावनगेरा", "दावणगिरी", "दावनगिरी", "दावणगेरी"],
        "ta_stem": ["தாவணகெர", "தாவணகர", "தாவண்கெர", "தாவண்கர", "தாவங்கெர", "தாவணகிரி"],
        "te": "దావణగెరె",
        "ml": "ദാവണഗെരെ",
        "te_stem": ["దావణగెరె", "దావణగెరే"],
        "ml_stem": ["ദാവണഗെരെ"],
        "mr": "दावणगेरे",
        "mr_alt": []},
    "bagalkote": {
        "en": "Bagalkote", "kn": "ಬಾಗಲಕೋಟೆ", "hi": "बागलकोट", "ta": "பாகல்கோட்", "lat": 16.18, "lon": 75.70,
        "alias": ["bagalkote", "bagalkot"], "kn_stem": "ಬಾಗಲಕೋಟ", "kn_alt": ["ಬಾಗಲ್ಕೋಟ"],
        "hi_alt": ["बागलकोटे", "बगलकोट"],
        "ta_stem": ["பாகல்கோட", "பகல்கோட"],
        "te": "బాగల్‌కోట్",
        "ml": "ബാഗൽകോട്ട്",
        "te_stem": ["బాగల్‌కోట్", "బాగల్‌కోట", "బాగలకోటె"],
        "ml_stem": ["ബാഗൽകോട്ട്", "ബാഗല്കോട്ട"],
        "mr": "बागलकोट",
        "mr_alt": []},
    "bengaluru_north": {                 # Bengaluru Rural until July 2025; headquarters Doddaballapura
        "en": "Bengaluru North", "kn": "ಬೆಂಗಳೂರು ಉತ್ತರ", "hi": "बेंगलुरु उत्तर", "ta": "பெங்களூரு வடக்கு",
        "lat": 13.29, "lon": 77.54,
        "alias": ["bengaluru north", "bangalore north", "bengaluru rural", "bangalore rural", "doddaballapura",
                  "doddaballapur"],
        "kn_stem": "ಬೆಂಗಳೂರು ಉತ್ತರ", "kn_alt": ["ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ", "ಬೆಂಗಳೂರು ಗ್ರಾಮೀಣ", "ದೊಡ್ಡಬಳ್ಳಾಪುರ"],
        "hi_alt": ["बेंगलुरू उत्तर", "बैंगलोर उत्तर", "बेंगलुरु ग्रामीण", "बेंगलुरू ग्रामीण", "बैंगलोर ग्रामीण",
                   "बेंगलुरु रूरल", "बैंगलोर रूरल", "दोड्डबल्लापुर"],
        "ta_stem": ["பெங்களூரு வடக்க", "பெங்களூர் வடக்க", "பெங்களூரு ஊரக", "பெங்களூர் ஊரக",
                    "பெங்களூரு கிராமப்புற", "பெங்களூர் கிராமப்புற", "தொட்டபள்ளாப", "தொட்டபல்லாப"],
        "te": "బెంగళూరు ఉత్తర",
        "ml": "ബെംഗളൂരു ഉത്തര",
        "te_stem": ["బెంగళూరు ఉత్తర", "బెంగళూరు గ్రామీణ"],
        "ml_stem": ["ബെംഗളൂരു ഉത്തര", "ബെംഗളൂരു നോർത്ത്", "ബെംഗളൂരു നോര്ത്ത", "ബെംഗളൂരു റൂറൽ", "ബെംഗളൂരു റൂറല", "ബെംഗളൂരു ഉത്തറ"],
        "mr": "बंगळूर उत्तर",
        "mr_alt": ["बंगळूर ग्रामीण"]},
    "bengaluru_south": {                 # Ramanagara district until May 2025; headquarters Ramanagara
        "en": "Bengaluru South", "kn": "ಬೆಂಗಳೂರು ದಕ್ಷಿಣ", "hi": "बेंगलुरु दक्षिण", "ta": "பெங்களூரு தெற்கு",
        "lat": 12.72, "lon": 77.28,
        "alias": ["bengaluru south", "bangalore south", "ramanagara", "ramanagar", "ramanagaram"],
        "kn_stem": "ಬೆಂಗಳೂರು ದಕ್ಷಿಣ", "kn_say": ["ರಾಮನಗರ"], "kn_alt": ["ರಾಮನಗರ"],
        "hi_alt": ["बेंगलुरू दक्षिण", "बैंगलोर दक्षिण", "रामनगर", "रामनगरा", "रामानगर"],
        "ta_stem": ["பெங்களூரு தெற்க", "பெங்களூர் தெற்க", "ராமநகர", "இராமநகர"],
        "te": "బెంగళూరు దక్షిణ",
        "ml": "ബെംഗളൂരു ദക്ഷിണ",
        "te_stem": ["బెంగళూరు దక్షిణ", "రామనగర"],
        "ml_stem": ["ബെംഗളൂരു ദക്ഷിണ", "ബെംഗളൂരു സൗത്ത്", "ബെംഗളൂരു സൗത്ത", "രാമനഗര", "രാമനഗറ"],
        "mr": "बंगळूर दक्षिण",
        "mr_alt": ["रामनगर"]},
    "bidar": {
        "en": "Bidar", "kn": "ಬೀದರ್", "hi": "बीदर", "ta": "பீதர்", "lat": 17.91, "lon": 77.52,
        "alias": ["bidar"], "kn_stem": "ಬೀದರ", "kn_say": ["ಬೀದರ"],
        "hi_alt": ["बिदर"],
        "ta_stem": ["பீதர", "பிதர", "பீடார"],
        "te": "బీదర్",
        "ml": "ബീദർ",
        "te_stem": ["బీదర్", "బీదర"],
        "ml_stem": ["ബീദർ", "ബീദര", "ബീദറ"],
        "mr": "बीदर",
        "mr_alt": []},
    "chamarajanagara": {
        "en": "Chamarajanagara", "kn": "ಚಾಮರಾಜನಗರ", "hi": "चामराजनगर", "ta": "சாமராஜநகர்", "lat": 11.92, "lon": 76.94,
        "alias": ["chamarajanagara", "chamarajanagar", "chamrajnagar", "chamarajnagar"], "kn_stem": "ಚಾಮರಾಜನಗರ",
        "hi_alt": ["चामराजनगरा", "चामराजानगर"],
        "ta_stem": ["சாமராஜநகர", "சாம்ராஜ்நகர", "சாமராஜ்நகர", "சாம்ராஜநகர"],
        "te": "చామరాజనగర",
        "ml": "ചാമരാജനഗർ",
        "te_stem": ["చామరాజనగర"],
        "ml_stem": ["ചാമരാജനഗർ", "ചാമരാജനഗര", "ചാമരാജനഗറ"],
        "mr": "चामराजनगर",
        "mr_alt": []},
    "chikkaballapura": {
        "en": "Chikkaballapura", "kn": "ಚಿಕ್ಕಬಳ್ಳಾಪುರ", "hi": "चिक्कबल्लापुर", "ta": "சிக்கபள்ளாபூர்",
        "lat": 13.43, "lon": 77.73,
        "alias": ["chikkaballapura", "chikkaballapur", "chikballapur", "chickballapur"], "kn_stem": "ಚಿಕ್ಕಬಳ್ಳಾಪುರ",
        "hi_alt": ["चिकबल्लापुर", "चिक्कबल्लापुरा", "चिक्काबल्लापुर"],
        "ta_stem": ["சிக்கபள்ளாப", "சிக்கபல்லாப", "சிக்பள்ளாப", "சிக்பல்லாப"],
        "te": "చిక్కబళ్ళాపుర",
        "ml": "ചിക്കബല്ലാപുര",
        "te_stem": ["చిక్కబళ్ళాపుర", "చిక్కబళ్లాపూర్", "చిక్కబళ్లాపూర"],
        "ml_stem": ["ചിക്കബല്ലാപുര", "ചിക്കബല്ലാപുറ"],
        "mr": "चिक्कबळ्ळापूर",
        "mr_alt": ["चिक्कबल्लापूर"]},
    "chikkamagaluru": {
        "en": "Chikkamagaluru", "kn": "ಚಿಕ್ಕಮಗಳೂರು", "hi": "चिक्कमगलूरु", "ta": "சிக்கமகளூரு",
        "lat": 13.32, "lon": 75.77,
        "alias": ["chikkamagaluru", "chikkamagalur", "chikmagalur", "chickmagalur"], "kn_stem": "ಚಿಕ್ಕಮಗಳೂರ",
        "hi_alt": ["चिकमगलूर", "चिक्कमगलूर", "चिकमंगलूर", "चिक्कमगलुरु"],
        "ta_stem": ["சிக்கமகளூர", "சிக்மகளூர", "சிக்கமங்களூர", "சிக்மங்களூர"],
        "te": "చిక్కమగళూరు",
        "ml": "ചിക്കമഗളൂരു",
        "te_stem": ["చిక్కమగళూరు", "చిక్కమగళూర్", "చిక్కమగళూర"],
        "ml_stem": ["ചിക്കമഗളൂരു"],
        "mr": "चिकमगळूर",
        "mr_alt": ["चिक्कमगळूर"]},
    "chitradurga": {
        "en": "Chitradurga", "kn": "ಚಿತ್ರದುರ್ಗ", "hi": "चित्रदुर्ग", "ta": "சித்ரதுர்கா", "lat": 14.23, "lon": 76.40,
        "alias": ["chitradurga"], "kn_stem": "ಚಿತ್ರದುರ್ಗ",
        "hi_alt": ["चित्रदुर्गा"],
        "ta_stem": ["சித்ரதுர்க", "சித்திரதுர்க"],
        "te": "చిత్రదుర్గ",
        "ml": "ചിത്രദുർഗ",
        "te_stem": ["చిత్రదుర్గ"],
        "ml_stem": ["ചിത്രദുർഗ"],
        "mr": "चित्रदुर्ग",
        "mr_alt": []},
    "dakshina_kannada": {                # headquarters Mangaluru
        "en": "Dakshina Kannada", "kn": "ದಕ್ಷಿಣ ಕನ್ನಡ", "hi": "दक्षिण कन्नड़", "ta": "தட்சிண கன்னடா",
        "lat": 12.91, "lon": 74.86,
        "alias": ["dakshina kannada", "south canara", "south kanara", "mangaluru", "mangalore"],
        "kn_stem": "ದಕ್ಷಿಣ ಕನ್ನಡ", "kn_say": ["ಮಂಗಳೂರು"], "kn_alt": ["ಮಂಗಳೂರ"],
        "hi_alt": ["दक्षिण कन्नडा", "मंगलुरु", "मंगलूरु", "मंगलौर", "मैंगलोर", "मंगलोर"],
        "ta_stem": ["தட்சிண கன்னட", "தக்ஷிண கன்னட", "தென் கன்னட", "மங்களூர"],
        "te": "దక్షిణ కన్నడ",
        "ml": "ദക്ഷിണ കന്നഡ",
        "te_stem": ["దక్షిణ కన్నడ", "మంగళూరు"],
        "ml_stem": ["ദക്ഷിണ കന്നഡ", "മംഗളൂരു", "മംഗലാപുരം", "മംഗലാപുര", "മംഗലാപുറ"],
        "mr": "दक्षिण कन्नड",
        "mr_alt": ["मंगळूर"]},
    "gadag": {
        "en": "Gadag", "kn": "ಗದಗ", "hi": "गदग", "ta": "கதக்", "lat": 15.43, "lon": 75.63,
        "alias": ["gadag"], "kn_stem": "ಗದಗ",
        "hi_alt": ["गडग"],
        "ta_stem": ["கதக்"],
        "te": "గదగ్",
        "ml": "ഗദഗ്",
        "te_stem": ["గదగ్", "గదగ"],
        "ml_stem": ["ഗദഗ്", "ഗദഗ"],
        "mr": "गदग",
        "mr_alt": []},
    "haveri": {
        "en": "Haveri", "kn": "ಹಾವೇರಿ", "hi": "हावेरी", "ta": "ஹாவேரி", "lat": 14.79, "lon": 75.40,
        "alias": ["haveri"], "kn_stem": "ಹಾವೇರಿ", "kn_alt": ["ಹಾವೇರ್ಯಾ"],
        "hi_alt": ["हवेरी"],
        "ta_stem": ["ஹாவேரி", "ஆவேரி"],
        "te": "హావేరి",
        "ml": "ഹാവേരി",
        "te_stem": ["హావేరి"],
        "ml_stem": ["ഹാവേരി"],
        "mr": "हावेरी",
        "mr_alt": []},
    "kodagu": {                          # headquarters Madikeri
        "en": "Kodagu", "kn": "ಕೊಡಗು", "hi": "कोडगु", "ta": "குடகு", "lat": 12.42, "lon": 75.74,
        "alias": ["kodagu", "coorg", "madikeri"], "kn_stem": "ಕೊಡಗ", "kn_say": ["ಮಡಿಕೇರಿ"], "kn_alt": ["ಮಡಿಕೇರಿ"],
        "hi_alt": ["कोडागु", "कूर्ग", "कुर्ग", "मडिकेरी"],
        "ta_stem": ["குடகு", "குடகில", "கொடகு", "கொடகில", "கூர்க்", "மடிக்கேரி"],
        "te": "కొడగు",
        "ml": "കുടക്",
        "te_stem": ["కొడగు", "కూర్గ్", "కూర్గ"],
        "ml_stem": ["കുടക്", "കുടക", "കൊടഗ്", "കൊടഗ", "കൂർഗ്", "കൂര്ഗ"],
        "mr": "कोडगू",
        "mr_alt": ["कूर्ग"]},
    "koppal": {
        "en": "Koppal", "kn": "ಕೊಪ್ಪಳ", "hi": "कोप्पल", "ta": "கொப்பள்", "lat": 15.35, "lon": 76.15,
        "alias": ["koppal", "koppala"], "kn_stem": "ಕೊಪ್ಪಳ",
        "hi_alt": ["कोप्पळ"],
        "ta_stem": ["கொப்பள", "கொப்பல"],
        "te": "కొప్పళ",
        "ml": "കൊപ്പൾ",
        "te_stem": ["కొప్పళ", "కొప్పల్", "కొప్పల"],
        "ml_stem": ["കൊപ്പൾ", "കൊപ്പള"],
        "mr": "कोप्पळ",
        "mr_alt": []},
    "raichur": {
        "en": "Raichur", "kn": "ರಾಯಚೂರು", "hi": "रायचूर", "ta": "ராய்ச்சூர்", "lat": 16.21, "lon": 77.36,
        "alias": ["raichur", "raichuru", "raichoor"], "kn_stem": "ರಾಯಚೂರ",
        "hi_alt": ["रायचुर"],
        "ta_stem": ["ராய்ச்சூர", "ராயச்சூர", "ரெய்ச்சூர", "இராய்ச்சூர"],
        "te": "రాయచూరు",
        "ml": "റായ്ച്ചൂർ",
        "te_stem": ["రాయచూరు", "రాయచూర్", "రాయచూర"],
        "ml_stem": ["റായ്ച്ചൂർ", "റായ്ച്ചൂര", "റായ്ച്ചൂറ"],
        "mr": "रायचूर",
        "mr_alt": []},
    "udupi": {
        "en": "Udupi", "kn": "ಉಡುಪಿ", "hi": "उडुपी", "ta": "உடுப்பி", "lat": 13.34, "lon": 74.75,
        "alias": ["udupi", "udipi"], "kn_stem": "ಉಡುಪಿ",
        "hi_alt": ["उडुपि", "उदुपी"],
        "ta_stem": ["உடுப்பி", "உடுபி"],
        "te": "ఉడుపి",
        "ml": "ഉഡുപ്പി",
        "te_stem": ["ఉడుపి"],
        "ml_stem": ["ഉഡുപ്പി"],
        "mr": "उडुपी",
        "mr_alt": []},
    "uttara_kannada": {                  # headquarters Karwar
        "en": "Uttara Kannada", "kn": "ಉತ್ತರ ಕನ್ನಡ", "hi": "उत्तर कन्नड़", "ta": "உத்தர கன்னடா",
        "lat": 14.81, "lon": 74.13,
        "alias": ["uttara kannada", "north canara", "north kanara", "karwar"],
        "kn_stem": "ಉತ್ತರ ಕನ್ನಡ", "kn_say": ["ಕಾರವಾರ"], "kn_alt": ["ಕಾರವಾರ"],
        "hi_alt": ["उत्तर कन्नडा", "कारवार"],
        "ta_stem": ["உத்தர கன்னட", "வட கன்னட", "கார்வார"],
        "te": "ఉత్తర కన్నడ",
        "ml": "ഉത്തര കന്നഡ",
        "te_stem": ["ఉత్తర కన్నడ", "కార్వార్", "కార్వార"],
        "ml_stem": ["ഉത്തര കന്നഡ", "കാർവാർ", "കാര്വാര", "കാര്വാറ"],
        "mr": "उत्तर कन्नड",
        "mr_alt": ["कारवार"]},
    "vijayapura": {                      # Bijapur until 2014
        "en": "Vijayapura", "kn": "ವಿಜಯಪುರ", "hi": "विजयपुरा", "ta": "விஜயபுரா", "lat": 16.83, "lon": 75.71,
        "alias": ["vijayapura", "vijayapur", "bijapur"], "kn_stem": "ವಿಜಯಪುರ", "kn_say": ["ಬಿಜಾಪುರ"], "kn_alt": ["ಬಿಜಾಪುರ", "ವಿಜಾಪುರ"],
        "hi_alt": ["विजयपुर", "बीजापुर", "बिजापुर"],
        "ta_stem": ["விஜயபுர", "பீஜப்பூர", "பிஜப்பூர", "பீஜாப்பூர", "பிஜாப்பூர"],
        "te": "విజయపుర",
        "ml": "വിജയപുര",
        "te_stem": ["విజయపుర", "బీజాపూర్", "బీజాపూర"],
        "ml_stem": ["വിജയപുര", "ബീജാപ്പൂർ", "ബീജാപ്പൂര", "വിജയപുറ", "ബീജാപ്പൂറ"],
        "mr": "विजापूर",
        "mr_alt": ["विजयपूर"]},
    "vijayanagara": {                    # formed in 2021; headquarters Hosapete
        "en": "Vijayanagara", "kn": "ವಿಜಯನಗರ", "hi": "विजयनगर", "ta": "விஜயநகரா", "lat": 15.27, "lon": 76.39,
        "alias": ["vijayanagara", "vijayanagar", "hosapete", "hospet"], "kn_stem": "ವಿಜಯನಗರ", "kn_say": ["ಹೊಸಪೇಟೆ"], "kn_alt": ["ಹೊಸಪೇಟ"],
        "hi_alt": ["विजयनगरा", "होसपेट", "होसपेटे"],
        "ta_stem": ["விஜயநகர", "ஹோஸ்பேட", "ஹொசபேட"],
        "te": "విజయనగర",
        "ml": "വിജയനഗര",
        "te_stem": ["విజయనగర", "హొసపేట"],
        "ml_stem": ["വിജയനഗര", "ഹൊസ്പേട്ട്", "ഹൊസ്പേട്ട", "വിജയനഗറ"],
        "mr": "विजयनगर",
        "mr_alt": ["होसपेट"]},
    "yadgir": {
        "en": "Yadgir", "kn": "ಯಾದಗಿರಿ", "hi": "यादगीर", "ta": "யாத்கிர்", "lat": 16.77, "lon": 77.14,
        "alias": ["yadgir", "yadgiri", "yadagiri"], "kn_stem": "ಯಾದಗಿರ", "kn_say": ["ಯಾದಗೀರ್"], "kn_alt": ["ಯಾದಗೀರ"],
        "hi_alt": ["यादगिरि", "यादगिर", "यादगिरी"],
        "ta_stem": ["யாத்கிர", "யாதகிரி", "யாதகிர", "யாத்கீர"],
        "te": "యాదగిరి",
        "ml": "യാദ്ഗിർ",
        "te_stem": ["యాదగిరి", "యాద్గిర్", "యాద్గిర"],
        "ml_stem": ["യാദ്ഗിർ", "യാദ്ഗിര", "യാദഗിരി", "യാദ്ഗിറ"],
        "mr": "यादगीर",
        "mr_alt": []},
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
        "ta_stem": ["ராகி", "கேழ்வரக", "கேப்பை"],
        "te": "రాగులు",
        "ml": "റാഗി",
        "te_stem": ["రాగులు", "రాగుల", "రాగి"],
        "ml_stem": ["റാഗി", "മുത്താറി", "കൂവരക്", "കൂവരക"],
        "mr": "नाचणी",
        "mr_alt": ["नागली", "रागी"]},
    "paddy": {
        "en": "paddy", "kn": "ಭತ್ತ", "hi": "धान", "ta": "நெல்", "alias": ["paddy", "rice", "dhan", "dhaan", "chawal", "chaval"],
        "hi_alt": ["चावल"],
        "ta_stem": ["நெல்", "அரிசி"],
        "te": "వరి",
        "ml": "നെല്ല്",
        "te_stem": ["వరి", "వడ్లు", "వడ్ల", "బియ్యం", "బియ్య", "ధాన్యం", "ధాన్య"],
        "ml_stem": ["നെല്ല്", "നെല്ല", "അരി"],
        "mr": "भात",
        "mr_alt": ["तांदूळ", "धान"]},
    "tomato": {
        "en": "tomato", "kn": "ಟೊಮೆಟೊ", "hi": "टमाटर", "ta": "தக்காளி", "alias": ["tomato", "tomatoes", "tamatar", "tamaatar"],
        "kn_alt": ["ಟೊಮೆಟ", "ಟೊಮ್ಯಾಟ", "ಟೊಮೇಟ", "ಟೊಮಾಟ", "ಟಮೋಟ", "ಟಮಾಟ", "ಟಮೆಟ", "ಟಮ್ಯಾಟ"],
        "hi_alt": ["टमाटो"],
        "ta_stem": ["தக்காளி"],
        "te": "టమాటా",
        "ml": "തക്കാളി",
        "te_stem": ["టమాటా", "టమోటా", "టొమాటో"],
        "ml_stem": ["തക്കാളി"],
        "mr": "टोमॅटो",
        "mr_alt": ["टमाटा", "टोमाटो"]},
    "maize": {
        "en": "maize", "kn": "ಮೆಕ್ಕೆಜೋಳ", "hi": "मक्का", "ta": "மக்காச்சோளம்", "alias": ["maize", "corn", "makka", "makki", "makai", "bhutta"],
        "kn_alt": ["ಮೆಕ್ಕೆ ಜೋಳ", "ಮುಸುಕಿನ ಜೋಳ", "ಮುಸುಕಿನಜೋಳ", "ಗೋವಿನ ಜೋಳ", "ಗೋವಿನಜೋಳ", "ಗೋವಿನ ಜ್ವಾಳ",
                   "ಮೆಕ್ಕೆ ಜ್ವಾಳ"],
        "hi_alt": ["मकई", "मक्की", "भुट्टा"],
        "ta_stem": ["மக்காச்சோள", "மக்கா சோள", "மக்காசோள"],
        "te": "మొక్కజొన్న",
        "ml": "ചോളം",
        "te_stem": ["మొక్కజొన్న", "మొక్క జొన్న"],
        "ml_stem": ["ചോളം", "ചോള", "മക്കച്ചോളം", "മക്കച്ചോള"],
        "mr": "मका",
        "mr_alt": ["मक्का"]},
    "cotton": {
        "en": "cotton", "kn": "ಹತ್ತಿ", "hi": "कपास", "ta": "பருத்தி", "alias": ["cotton", "kapas", "kapaas"],
        "hi_alt": [],
        "ta_stem": ["பருத்தி"],
        "te": "పత్తి",
        "ml": "പരുത്തി",
        "te_stem": ["పత్తి"],
        "ml_stem": ["പരുത്തി"],
        "mr": "कापूस",
        "mr_alt": ["कापस"]},
    "groundnut": {
        "en": "groundnut", "kn": "ಶೇಂಗಾ", "hi": "मूंगफली", "ta": "நிலக்கடலை", "alias": ["groundnut", "peanut", "mungfali", "moongfali", "moongphali", "mungphali"],
        "kn_alt": ["ಶೇಂಗ", "ಕಡಲೆಕಾಯಿ", "ಕಡ್ಲೆಕಾಯಿ", "ನೆಲಗಡಲೆ"],
        "hi_alt": ["मूँगफली"],
        "ta_stem": ["நிலக்கடல", "வேர்க்கடல", "கடலைக்காய"],
        "te": "వేరుశనగ",
        "ml": "നിലക്കടല",
        "te_stem": ["వేరుశనగ", "వేరు శనగ", "పల్లీలు", "పల్లీల", "పల్లి"],
        "ml_stem": ["നിലക്കടല"],
        "mr": "भुईमूग",
        "mr_alt": ["शेंगदाणा", "शेंगदाणे", "भुईमुग"]},
    "sugarcane": {
        "en": "sugarcane", "kn": "ಕಬ್ಬು", "hi": "गन्ना", "ta": "கரும்பு", "alias": ["sugarcane", "ganna", "ganne"],
        "kn_alt": ["ಕಬ್ಬಿನ", "ಕಬ್ಬಿಗೆ", "ಕಬ್ಬನ್ನು"],
        "hi_alt": ["ईख", "ऊख"],
        "ta_stem": ["கரும்ப"],
        "te": "చెరకు",
        "ml": "കരിമ്പ്",
        "te_stem": ["చెరకు", "చెరుకు"],
        "ml_stem": ["കരിമ്പ്", "കരിമ്പ"],
        "mr": "ऊस",
        "mr_alt": ["उसाचा", "उसाची", "उसाचे", "उसाच्या", "उसाला", "उसावर", "उसात", "उसासाठी"]},
    "arecanut": {
        "en": "arecanut", "kn": "ಅಡಿಕೆ", "hi": "सुपारी", "ta": "பாக்கு", "alias": ["arecanut", "areca", "supari"],
        "kn_alt": ["ಅಡಕೆ"],
        "hi_alt": [],
        "ta_stem": ["பாக்கு", "கமுகு"],
        "te": "వక్క",
        "ml": "അടയ്ക്ക",
        "te_stem": ["వక్క", "పోక"],
        "ml_stem": ["അടയ്ക്ക", "കമുക്", "കമുക", "പാക്ക്", "പാക്ക"],
        "mr": "सुपारी",
        "mr_alt": []},
    "onion": {
        "en": "onion", "kn": "ಈರುಳ್ಳಿ", "hi": "प्याज़", "ta": "வெங்காயம்", "alias": ["onion", "onions", "pyaz", "pyaaz", "pyaj", "pyaaj", "kanda"],
        "kn_alt": ["ಉಳ್ಳಾಗಡ್ಡಿ", "ನೀರುಳ್ಳಿ"],
        "hi_alt": ["कांदा"],
        "ta_stem": ["வெங்காய"],
        "te": "ఉల్లిపాయ",
        "ml": "ഉള്ളി",
        "te_stem": ["ఉల్లిపాయ", "ఉల్లి"],
        "ml_stem": ["ഉള്ളി", "സവാള"],
        "mr": "कांदा",
        "mr_alt": []},
    # ---- Added on 5 December 2026 so that questions from all of Karnataka name their crop. The names are
    # those of the Kisan Call Centre records and the market reports. A short name that also starts a
    # longer one (ಕಡಲೆ in ಕಡಲೆಕಾಯಿ, ಜೋಳ in ಮೆಕ್ಕೆ ಜೋಳ) gives way to the longer one: router.find_crops.
    "jowar": {
        "en": "jowar", "kn": "ಜೋಳ", "hi": "ज्वार", "ta": "சோளம்", "alias": ["jowar", "jwar", "sorghum", "jola"],
        "kn_alt": ["ಬಿಳಿಜೋಳ", "ಬಿಳಿ ಜೋಳ", "ಜ್ವಾಳ"],
        "hi_alt": ["जवार"],
        "ta_stem": ["சோள"],
        "te": "జొన్న",
        "ml": "മണിച്ചോളം",
        "te_stem": ["జొన్న"],
        "ml_stem": ["മണിച്ചോളം", "മണിച്ചോള"],
        "mr": "ज्वारी",
        "mr_alt": ["ज्वार"]},
    "bajra": {
        "en": "bajra", "kn": "ಸಜ್ಜೆ", "hi": "बाजरा", "ta": "கம்பு", "alias": ["bajra", "pearl millet", "sajje"],
        "kn_alt": ["ಸಜ್ಜಿ"],
        "hi_alt": [],
        "ta_stem": ["கம்பு"],
        "te": "సజ్జలు",
        "ml": "കമ്പ്",
        "te_stem": ["సజ్జలు", "సజ్జల", "సజ్జ"],
        "ml_stem": ["കമ്പ്", "ബജ്റ"],
        "mr": "बाजरी",
        "mr_alt": []},
    "wheat": {
        "en": "wheat", "kn": "ಗೋಧಿ", "hi": "गेहूँ", "ta": "கோதுமை", "alias": ["wheat", "gehu", "gehun", "godhi"],
        "kn_alt": ["ಗೋದಿ"],
        "hi_alt": ["गेहूं"],
        "ta_stem": ["கோதுமை"],
        "te": "గోధుమ",
        "ml": "ഗോതമ്പ്",
        "te_stem": ["గోధుమ"],
        "ml_stem": ["ഗോതമ്പ്", "ഗോതമ്പ"],
        "mr": "गहू",
        "mr_alt": ["गव्ह"]},
    "tur": {
        "en": "tur (red gram)", "kn": "ತೊಗರಿ", "hi": "अरहर", "ta": "துவரை", "alias": ["tur", "toor", "arhar", "red gram", "pigeon pea", "togari"],
        "kn_alt": ["ತೊಗರೆ"],
        "hi_alt": ["तूर", "तुअर"],
        "ta_stem": ["துவர"],
        "te": "కంది",
        "ml": "തുവര",
        "te_stem": ["కంది", "కందులు", "కందుల", "కందిపప్పు"],
        "ml_stem": ["തുവര", "തുവരപ്പരിപ്പ്", "തുവരപ്പരിപ്പ", "തുവറ"],
        "mr": "तूर",
        "mr_alt": ["तुरी"]},
    "bengalgram": {
        "en": "Bengal gram (chana)", "kn": "ಕಡಲೆ", "hi": "चना", "ta": "கொண்டைக்கடலை", "alias": ["bengal gram", "chana", "channa", "chickpea", "kadale"],
        "kn_alt": ["ಕಡ್ಲೆ", "ಕಡ್ಲಿ"],
        "hi_alt": [],
        "ta_stem": ["கொண்டைக்கடல", "கொண்டக்கடல"],
        "te": "శనగ",
        "ml": "കടല",
        "te_stem": ["శనగ", "సెనగ", "శనగలు", "శనగల"],
        "ml_stem": ["കടല", "വെള്ളക്കടല"],
        "mr": "हरभरा",
        "mr_alt": ["चणा"]},
    "greengram": {
        "en": "green gram (moong)", "kn": "ಹೆಸರುಕಾಳು", "hi": "मूंग", "ta": "பாசிப்பயறு", "alias": ["green gram", "moong", "mung"],
        "kn_alt": ["ಹೆಸರುಕಾಳ", "ಹೆಸರು ಕಾಳ", "ಹೆಸರುಬೇಳೆ", "ಹೆಸರು ಬೇಳೆ"],
        "hi_alt": ["मूँग"],
        "ta_stem": ["பாசிப்பயற", "பச்சைப்பயற"],
        "te": "పెసలు",
        "ml": "ചെറുപയർ",
        "te_stem": ["పెసలు", "పెసల", "పెసర", "పెసర్లు", "పెసర్ల"],
        "ml_stem": ["ചെറുപയർ", "ചെറുപയര", "ചെറുപയറ"],
        "mr": "मूग",
        "mr_alt": []},
    "blackgram": {
        "en": "black gram (urad)", "kn": "ಉದ್ದು", "hi": "उड़द", "ta": "உளுந்து", "alias": ["black gram", "urad", "urd", "uddu"],
        "kn_alt": ["ಉದ್ದಿನ", "ಉದ್ದಿಗೆ"],
        "hi_alt": ["उरद"],
        "ta_stem": ["உளுந்த"],
        "te": "మినుములు",
        "ml": "ഉഴുന്ന്",
        "te_stem": ["మినుములు", "మినుముల", "మినుము", "మినప"],
        "ml_stem": ["ഉഴുന്ന്", "ഉഴുന്ന"],
        "mr": "उडीद",
        "mr_alt": []},
    "horsegram": {
        "en": "horse gram", "kn": "ಹುರುಳಿ", "hi": "कुलथी", "ta": "கொள்ளு", "alias": ["horse gram", "horsegram", "kulthi", "huruli"],
        "kn_alt": ["ಹುರಳಿ"],
        "hi_alt": [],
        "ta_stem": ["கொள்ளு"],
        "te": "ఉలవలు",
        "ml": "മുതിര",
        "te_stem": ["ఉలవలు", "ఉలవల", "ఉలవ"],
        "ml_stem": ["മുതിര", "മുതിറ"],
        "mr": "कुळीथ",
        "mr_alt": ["हुलगा", "कुळथी"]},
    "cowpea": {
        "en": "cowpea", "kn": "ಅಲಸಂದೆ", "hi": "लोबिया", "ta": "தட்டைப்பயறு", "alias": ["cowpea", "lobia", "alasande"],
        "kn_alt": ["ಅಲಸಂದಿ"],
        "hi_alt": [],
        "ta_stem": ["தட்டைப்பயற", "காராமணி"],
        "te": "అలసందలు",
        "ml": "വൻപയർ",
        "te_stem": ["అలసందలు", "అలసందల", "బొబ్బర్లు", "బొబ్బర్ల", "అలసంద"],
        "ml_stem": ["വൻപയർ", "വന്പയര", "പയർ", "പയര", "വന്പയറ", "പയറ"],
        "mr": "चवळी",
        "mr_alt": []},
    "soybean": {
        "en": "soybean", "kn": "ಸೋಯಾಬೀನ್", "hi": "सोयाबीन", "ta": "சோயா", "alias": ["soybean", "soyabean", "soya"],
        "kn_alt": ["ಸೋಯಾ"],
        "hi_alt": [],
        "ta_stem": ["சோயா"],
        "te": "సోయాబీన్",
        "ml": "സോയാബീൻ",
        "te_stem": ["సోయాబీన్", "సోయాబీన", "సోయా"],
        "ml_stem": ["സോയാബീൻ", "സോയാബീന", "സോയ"],
        "mr": "सोयाबीन",
        "mr_alt": []},
    "sunflower": {
        "en": "sunflower", "kn": "ಸೂರ್ಯಕಾಂತಿ", "hi": "सूरजमुखी", "ta": "சூரியகாந்தி", "alias": ["sunflower", "surajmukhi"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["சூரியகாந்தி"],
        "te": "పొద్దుతిరుగుడు",
        "ml": "സൂര്യകാന്തി",
        "te_stem": ["పొద్దుతిరుగుడు", "పొద్దు తిరుగుడు"],
        "ml_stem": ["സൂര്യകാന്തി"],
        "mr": "सूर्यफूल",
        "mr_alt": []},
    "safflower": {
        "en": "safflower", "kn": "ಕುಸುಬೆ", "hi": "कुसुम", "ta": "குசும்பா", "alias": ["safflower", "kusum", "kardi"],
        "kn_alt": ["ಕುಸುಬಿ"],
        "hi_alt": [],
        "ta_stem": ["குசும்பா"],
        "te": "కుసుమ",
        "ml": "കുസുമ",
        "te_stem": ["కుసుమ", "కుసుమలు", "కుసుమల"],
        "ml_stem": ["കുസുമ"],
        "mr": "करडई",
        "mr_alt": []},
    "sesame": {
        "en": "sesame", "kn": "ಎಳ್ಳು", "hi": "तिल", "ta": "எள்", "alias": ["sesame", "til", "gingelly"],
        "kn_alt": ["ಎಳ್ಳಿನ", "ಎಳ್ಳಿಗೆ"],
        "hi_alt": [],
        "ta_stem": ["எள்"],
        "te": "నువ్వులు",
        "ml": "എള്ള്",
        "te_stem": ["నువ్వుల", "తిల"],
        "ml_stem": ["എള്ള്", "എള്ള"],
        "mr": "तीळ",
        "mr_alt": []},
    "chilli": {
        "en": "chilli", "kn": "ಮೆಣಸಿನಕಾಯಿ", "hi": "मिर्च", "ta": "மிளகாய்", "alias": ["chilli", "chillies", "chili", "mirchi", "mirch"],
        "kn_alt": ["ಮೆಣಸಿನಕಾಯ", "ಮೆಣಸಿನ ಕಾಯ", "ಮಿರ್ಚಿ", "ಒಣಮೆಣಸಿನ", "ಒಣ ಮೆಣಸಿನ"],
        "hi_alt": ["मिर्ची"],
        "ta_stem": ["மிளகாய"],
        "te": "మిరప",
        "ml": "മുളക്",
        "te_stem": ["మిరప", "మిర్చి", "మిరపకాయ"],
        "ml_stem": ["മുളക്", "മുളക", "പച്ചമുളക്", "പച്ചമുളക"],
        "mr": "मिरची",
        "mr_alt": []},
    "pepper": {
        "en": "black pepper", "kn": "ಕಾಳುಮೆಣಸು", "hi": "काली मिर्च", "ta": "மிளகு", "alias": ["pepper", "black pepper"],
        "kn_alt": ["ಕಾಳುಮೆಣಸ", "ಕಾಳು ಮೆಣಸ", "ಕರಿಮೆಣಸ", "ಕರಿ ಮೆಣಸ"],
        "hi_alt": [],
        "ta_stem": ["மிளகு"],
        "te": "మిరియాలు",
        "ml": "കുരുമുളക്",
        "te_stem": ["మిరియాలు", "మిరియాల"],
        "ml_stem": ["കുരുമുളക്", "കുരുമുളക"],
        "mr": "काळी मिरी",
        "mr_alt": ["मिरी"]},
    "coconut": {
        "en": "coconut", "kn": "ತೆಂಗಿನಕಾಯಿ", "hi": "नारियल", "ta": "தேங்காய்", "alias": ["coconut", "nariyal"],
        "kn_alt": ["ತೆಂಗು", "ತೆಂಗಿನ", "ತೆಂಗಿಗೆ"],
        "hi_alt": [],
        "ta_stem": ["தேங்காய", "தென்னை"],
        "te": "కొబ్బరి",
        "ml": "തേങ്ങ",
        "te_stem": ["కొబ్బరి", "కొబ్బరికాయ"],
        "ml_stem": ["തേങ്ങ", "നാളികേരം", "നാളികേര", "തെങ്ങ്", "തെങ്ങ", "നാളികേറ"],
        "mr": "नारळ",
        "mr_alt": []},
    "copra": {
        "en": "copra", "kn": "ಕೊಬ್ಬರಿ", "hi": "खोपरा", "ta": "கொப்பரை", "alias": ["copra", "kobbari"],
        "kn_alt": ["ಕೊಬ್ರಿ"],
        "hi_alt": [],
        "ta_stem": ["கொப்பரை"],
        "te": "ఎండు కొబ్బరి",
        "ml": "കൊപ്ര",
        "te_stem": ["ఎండు కొబ్బరి", "కొప్రా", "కొబ్బరి చిప్ప"],
        "ml_stem": ["കൊപ്ര", "കൊപ്റ"],
        "mr": "खोबरे",
        "mr_alt": ["खोबरं", "खोबऱ्या"]},
    "banana": {
        "en": "banana", "kn": "ಬಾಳೆ", "hi": "केला", "ta": "வாழை", "alias": ["banana", "bananas", "kela", "plantain"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["வாழை"],
        "te": "అరటి",
        "ml": "വാഴ",
        "te_stem": ["అరటి", "అరటిపండు", "అరటి పండు"],
        "ml_stem": ["വാഴ", "വാഴപ്പഴം", "വാഴപ്പഴ", "നേന്ത്രപ്പഴം", "നേന്ത്രപ്പഴ", "നേന്ത്രൻ", "നേന്ത്രന", "പഴം"],
        "mr": "केळी",
        "mr_alt": ["केळ", "केळं"]},
    "mango": {
        "en": "mango", "kn": "ಮಾವು", "hi": "आम", "ta": "மாம்பழம்", "alias": ["mango", "mangoes", "aam"],
        "kn_alt": ["ಮಾವಿನ", "ಮಾವಿಗೆ"],
        "hi_alt": [],
        "ta_stem": ["மாம்பழ", "மாங்காய"],
        "te": "మామిడి",
        "ml": "മാങ്ങ",
        "te_stem": ["మామిడి", "మామిడిపండు"],
        "ml_stem": ["മാങ്ങ", "മാമ്പഴം", "മാമ്പഴ"],
        "mr": "आंबा",
        "mr_alt": []},
    "grapes": {
        "en": "grapes", "kn": "ದ್ರಾಕ್ಷಿ", "hi": "अंगूर", "ta": "திராட்சை", "alias": ["grape", "grapes", "angur", "angoor"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["திராட்ச"],
        "te": "ద్రాక్ష",
        "ml": "മുന്തിരി",
        "te_stem": ["ద్రాక్ష"],
        "ml_stem": ["മുന്തിരി"],
        "mr": "द्राक्षे",
        "mr_alt": ["द्राक्ष"]},
    "pomegranate": {
        "en": "pomegranate", "kn": "ದಾಳಿಂಬೆ", "hi": "अनार", "ta": "மாதுளை", "alias": ["pomegranate", "anar"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["மாதுள"],
        "te": "దానిమ్మ",
        "ml": "മാതളം",
        "te_stem": ["దానిమ్మ"],
        "ml_stem": ["മാതളം", "മാതള", "മാതളനാരങ്ങ"],
        "mr": "डाळिंब",
        "mr_alt": []},
    "papaya": {
        "en": "papaya", "kn": "ಪಪ್ಪಾಯಿ", "hi": "पपीता", "ta": "பப்பாளி", "alias": ["papaya", "papita"],
        "kn_alt": ["ಪಪ್ಪಾಯ", "ಪರಂಗಿ", "ಪಪಾಯ"],
        "hi_alt": [],
        "ta_stem": ["பப்பாளி"],
        "te": "బొప్పాయి",
        "ml": "പപ്പായ",
        "te_stem": ["బొప్పాయి"],
        "ml_stem": ["പപ്പായ", "കപ്പളങ്ങ", "ഓമയ്ക്ക"],
        "mr": "पपई",
        "mr_alt": []},
    "sapota": {
        "en": "sapota", "kn": "ಸಪೋಟ", "hi": "चीकू", "ta": "சப்போட்டா", "alias": ["sapota", "chikoo", "chiku"],
        "kn_alt": ["ಚಿಕ್ಕು"],
        "hi_alt": [],
        "ta_stem": ["சப்போட்டா"],
        "te": "సపోటా",
        "ml": "സപ്പോട്ട",
        "te_stem": ["సపోటా"],
        "ml_stem": ["സപ്പോട്ട"],
        "mr": "चिकू",
        "mr_alt": []},
    "potato": {
        "en": "potato", "kn": "ಆಲೂಗಡ್ಡೆ", "hi": "आलू", "ta": "உருளைக்கிழங்கு", "alias": ["potato", "potatoes", "aloo", "alu"],
        "kn_alt": ["ಆಲೂಗೆಡ್ಡೆ", "ಆಲುಗಡ್ಡೆ", "ಬಟಾಟೆ"],
        "hi_alt": [],
        "ta_stem": ["உருளைக்கிழங்க"],
        "te": "బంగాళదుంప",
        "ml": "ഉരുളക്കിഴങ്ങ്",
        "te_stem": ["బంగాళదుంప", "బంగాళాదుంప", "ఆలుగడ్డ"],
        "ml_stem": ["ഉരുളക്കിഴങ്ങ്", "ഉരുളക്കിഴങ്ങ"],
        "mr": "बटाटा",
        "mr_alt": []},
    "brinjal": {
        "en": "brinjal", "kn": "ಬದನೆ", "hi": "बैंगन", "ta": "கத்தரிக்காய்", "alias": ["brinjal", "eggplant", "baingan", "badane"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["கத்தரி"],
        "te": "వంకాయ",
        "ml": "വഴുതന",
        "te_stem": ["వంకాయ"],
        "ml_stem": ["വഴുതന", "വഴുതനങ്ങ"],
        "mr": "वांगी",
        "mr_alt": ["वांगे", "वांग"]},
    "cabbage": {
        "en": "cabbage", "kn": "ಎಲೆಕೋಸು", "hi": "पत्ता गोभी", "ta": "முட்டைக்கோஸ்", "alias": ["cabbage"],
        "kn_alt": ["ಎಲೆಕೋಸಿ", "ಎಲೆ ಕೋಸ"],
        "hi_alt": ["पत्तागोभी", "बंद गोभी"],
        "ta_stem": ["முட்டைக்கோஸ", "முட்டைகோஸ"],
        "te": "క్యాబేజీ",
        "ml": "കാബേജ്",
        "te_stem": ["క్యాబేజీ"],
        "ml_stem": ["കാബേജ്", "കാബേജ"],
        "mr": "कोबी",
        "mr_alt": ["पानकोबी"]},
    "beans": {
        "en": "beans", "kn": "ಹುರುಳಿಕಾಯಿ", "hi": "बीन्स", "ta": "பீன்ஸ்", "alias": ["beans", "french beans"],
        "kn_alt": ["ಹುರುಳಿಕಾಯ", "ಹುರಳಿಕಾಯ", "ಬೀನ್ಸ್"],
        "hi_alt": ["फ्रेंच बीन"],
        "ta_stem": ["பீன்ஸ"],
        "te": "బీన్స్",
        "ml": "ബീൻസ്",
        "te_stem": ["బీన్స్", "బీన్స"],
        "ml_stem": ["ബീൻസ്", "ബീന്സ"],
        "mr": "घेवडा",
        "mr_alt": ["फरसबी", "बीन्स"]},
    "okra": {
        "en": "okra", "kn": "ಬೆಂಡೆಕಾಯಿ", "hi": "भिंडी", "ta": "வெண்டைக்காய்", "alias": ["okra", "ladies finger", "lady finger", "bhindi", "bendekai"],
        "kn_alt": ["ಬೆಂಡೆಕಾಯ", "ಬೆಂಡೆ"],
        "hi_alt": [],
        "ta_stem": ["வெண்டை"],
        "te": "బెండకాయ",
        "ml": "വെണ്ടയ്ക്ക",
        "te_stem": ["బెండకాయ", "బెండ"],
        "ml_stem": ["വെണ്ടയ്ക്ക", "വെണ്ട"],
        "mr": "भेंडी",
        "mr_alt": []},
    "turmeric": {
        "en": "turmeric", "kn": "ಅರಿಶಿನ", "hi": "हल्दी", "ta": "மஞ்சள்", "alias": ["turmeric", "haldi", "arishina"],
        "kn_alt": ["ಅರಿಶಿಣ", "ಅರಶಿನ", "ಅರಿಸಿನ"],
        "hi_alt": [],
        "ta_stem": [],
        "te": "పసుపు",
        "ml": "മഞ്ഞൾ",
        "te_stem": ["పసుపు"],
        "ml_stem": ["മഞ്ഞൾ", "മഞ്ഞള"],
        "mr": "हळद",
        "mr_alt": ["हळदी"]},
    "ginger": {
        "en": "ginger", "kn": "ಶುಂಠಿ", "hi": "अदरक", "ta": "இஞ்சி", "alias": ["ginger", "adrak"],
        "kn_alt": ["ಸುಂಠಿ"],
        "hi_alt": [],
        "ta_stem": ["இஞ்சி"],
        "te": "అల్లం",
        "ml": "ഇഞ്ചി",
        "te_stem": ["అల్లం", "అల్ల"],
        "ml_stem": ["ഇഞ്ചി"],
        "mr": "आले",
        "mr_alt": ["आलं"]},
    "coffee": {
        "en": "coffee", "kn": "ಕಾಫಿ", "hi": "कॉफ़ी", "ta": "காபி", "alias": ["coffee"],
        "kn_alt": [],
        "hi_alt": ["कॉफी"],
        "ta_stem": ["காபி", "காப்பி"],
        "te": "కాఫీ",
        "ml": "കാപ്പി",
        "te_stem": ["కాఫీ"],
        "ml_stem": ["കാപ്പി"],
        "mr": "कॉफी",
        "mr_alt": []},
    "cardamom": {
        "en": "cardamom", "kn": "ಏಲಕ್ಕಿ", "hi": "इलायची", "ta": "ஏலக்காய்", "alias": ["cardamom", "elaichi"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["ஏலக்காய"],
        "te": "యాలకులు",
        "ml": "ഏലം",
        "te_stem": ["యాలకులు", "యాలకుల", "ఏలకులు", "ఏలకుల"],
        "ml_stem": ["ഏലം", "ഏലയ്ക്ക", "ഏലക്ക"],
        "mr": "वेलची",
        "mr_alt": ["वेलदोडा"]},
    "tobacco": {
        "en": "tobacco", "kn": "ತಂಬಾಕು", "hi": "तंबाकू", "ta": "புகையிலை", "alias": ["tobacco"],
        "kn_alt": ["ತಂಬಾಕಿ", "ಹೊಗೆಸೊಪ್ಪ"],
        "hi_alt": ["तम्बाकू"],
        "ta_stem": ["புகையில"],
        "te": "పొగాకు",
        "ml": "പുകയില",
        "te_stem": ["పొగాకు"],
        "ml_stem": ["പുകയില"],
        "mr": "तंबाखू",
        "mr_alt": []},
    "cocoon": {
        "en": "silk cocoons", "kn": "ರೇಷ್ಮೆ ಗೂಡು", "hi": "रेशम कोकून", "ta": "பட்டுக்கூடு", "alias": ["cocoon", "cocoons", "silk cocoon"],
        "kn_alt": ["ರೇಷ್ಮೆ ಗೂಡ", "ರೇಷ್ಮೆಗೂಡ"],
        "hi_alt": ["कोकून"],
        "ta_stem": ["பட்டுக்கூட"],
        "te": "పట్టుగూళ్లు",
        "ml": "പട്ടുനൂൽക്കൊക്കൂൺ",
        "te_stem": ["పట్టుగూళ్లు", "పట్టుగూళ్ల", "పట్టు గూళ్లు", "పట్టు గూళ్ల", "పట్టుపురుగు"],
        "ml_stem": ["പട്ടുനൂൽക്കൊക്കൂൺ", "പട്ടുനൂല്ക്കൊക്കൂണ", "കൊക്കൂൺ", "കൊക്കൂണ", "പട്ടുനൂൽപ്പുഴു"],
        "mr": "रेशीम कोष",
        "mr_alt": ["कोष"]},
    "marigold": {
        "en": "marigold", "kn": "ಚೆಂಡು ಹೂ", "hi": "गेंदा", "ta": "செண்டுமல்லி", "alias": ["marigold", "genda"],
        "kn_alt": ["ಚೆಂಡುಹೂ"],
        "hi_alt": [],
        "ta_stem": ["செண்டுமல்லி"],
        "te": "బంతిపూలు",
        "ml": "ചെണ്ടുമല്ലി",
        "te_stem": ["బంతిపూలు", "బంతిపూల", "బంతి పూలు", "బంతి పూల", "బంతిపువ్వు"],
        "ml_stem": ["ചെണ്ടുമല്ലി"],
        "mr": "झेंडू",
        "mr_alt": []},
    "chrysanthemum": {
        "en": "chrysanthemum", "kn": "ಸೇವಂತಿಗೆ", "hi": "गुलदाउदी", "ta": "சாமந்தி", "alias": ["chrysanthemum", "sevanthi"],
        "kn_alt": ["ಸೇವಂತಿ"],
        "hi_alt": ["सेवंती"],
        "ta_stem": ["சாமந்தி"],
        "te": "చామంతి",
        "ml": "ജമന്തി",
        "te_stem": ["చామంతి"],
        "ml_stem": ["ജമന്തി"],
        "mr": "शेवंती",
        "mr_alt": []},
    "jasmine": {
        "en": "jasmine", "kn": "ಮಲ್ಲಿಗೆ", "hi": "चमेली", "ta": "மல்லிகை", "alias": ["jasmine", "mallige"],
        "kn_alt": [],
        "hi_alt": ["मोगरा"],
        "ta_stem": ["மல்லிக"],
        "te": "మల్లెపూలు",
        "ml": "മുല്ലപ്പൂ",
        "te_stem": ["మల్లెపూలు", "మల్లెపూల", "మల్లె"],
        "ml_stem": ["മുല്ലപ്പൂ", "മുല്ല"],
        "mr": "मोगरा",
        "mr_alt": ["जाई", "जुई"]},
    "rose": {
        "en": "rose", "kn": "ಗುಲಾಬಿ", "hi": "गुलाब", "ta": "ரோஜா", "alias": ["roses", "rose flower", "gulab"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["ரோஜா"],
        "te": "గులాబీ",
        "ml": "റോസ്",
        "te_stem": ["గులాబీ"],
        "ml_stem": ["റോസ്", "റോസ", "റോസാപ്പൂ"],
        "mr": "गुलाब",
        "mr_alt": []},
    "garlic": {
        "en": "garlic", "kn": "ಬೆಳ್ಳುಳ್ಳಿ", "hi": "लहसुन", "ta": "பூண்டு", "alias": ["garlic", "lahsun"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["பூண்ட"],
        "te": "వెల్లుల్లి",
        "ml": "വെളുത്തുള്ളി",
        "te_stem": ["వెల్లుల్లి"],
        "ml_stem": ["വെളുത്തുള്ളി"],
        "mr": "लसूण",
        "mr_alt": ["लसण"]},
    "carrot": {
        "en": "carrot", "kn": "ಕ್ಯಾರೆಟ್", "hi": "गाजर", "ta": "கேரட்", "alias": ["carrot", "carrots", "gajar"],
        "kn_alt": ["ಗಜ್ಜರಿ"],
        "hi_alt": [],
        "ta_stem": ["கேரட"],
        "te": "క్యారెట్",
        "ml": "കാരറ്റ്",
        "te_stem": ["క్యారెట్", "క్యారెట"],
        "ml_stem": ["കാരറ്റ്", "കാരറ്റ"],
        "mr": "गाजर",
        "mr_alt": []},
    "coriander": {
        "en": "coriander", "kn": "ಕೊತ್ತಂಬರಿ", "hi": "धनिया", "ta": "கொத்தமல்லி", "alias": ["coriander", "dhania"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["கொத்தமல்லி"],
        "te": "కొత్తిమీర",
        "ml": "മല്ലിയില",
        "te_stem": ["కొత్తిమీర", "ధనియాలు", "ధనియాల"],
        "ml_stem": ["മല്ലിയില", "മല്ലി"],
        "mr": "कोथिंबीर",
        "mr_alt": []},
    "drumstick": {
        "en": "drumstick", "kn": "ನುಗ್ಗೆಕಾಯಿ", "hi": "सहजन", "ta": "முருங்கை", "alias": ["drumstick", "moringa"],
        "kn_alt": ["ನುಗ್ಗೆ"],
        "hi_alt": [],
        "ta_stem": ["முருங்க"],
        "te": "మునగ",
        "ml": "മുരിങ്ങ",
        "te_stem": ["మునగ", "మునగకాయ"],
        "ml_stem": ["മുരിങ്ങ", "മുരിങ്ങക്കായ"],
        "mr": "शेवगा",
        "mr_alt": []},
    "watermelon": {
        "en": "watermelon", "kn": "ಕಲ್ಲಂಗಡಿ", "hi": "तरबूज", "ta": "தர்பூசணி", "alias": ["watermelon"],
        "kn_alt": [],
        "hi_alt": [],
        "ta_stem": ["தர்பூசணி"],
        "te": "పుచ్చకాయ",
        "ml": "തണ്ണിമത്തൻ",
        "te_stem": ["పుచ్చకాయ"],
        "ml_stem": ["തണ്ണിമത്തൻ", "തണ്ണിമത്തന"],
        "mr": "कलिंगड",
        "mr_alt": []},
    "lemon": {
        "en": "lemon", "kn": "ನಿಂಬೆ", "hi": "नींबू", "ta": "எலுமிச்சை", "alias": ["lemon", "lime", "nimbu"],
        "kn_alt": ["ಲಿಂಬೆ"],
        "hi_alt": [],
        "ta_stem": ["எலுமிச்ச"],
        "te": "నిమ్మ",
        "ml": "നാരങ്ങ",
        "te_stem": ["నిమ్మ", "నిమ్మకాయ"],
        "ml_stem": ["നാരങ്ങ", "ചെറുനാരങ്ങ"],
        "mr": "लिंबू",
        "mr_alt": ["लिंब"]},
    "guava": {
        "en": "guava", "kn": "ಸೀಬೆ", "hi": "अमरूद", "ta": "கொய்யா", "alias": ["guava", "amrud"],
        "kn_alt": ["ಪೇರಲ"],
        "hi_alt": [],
        "ta_stem": ["கொய்யா"],
        "te": "జామ",
        "ml": "പേരയ്ക്ക",
        "te_stem": ["జామ", "జామకాయ"],
        "ml_stem": ["പേരയ്ക്ക", "പേരക്ക"],
        "mr": "पेरू",
        "mr_alt": []},
    "cashew": {
        "en": "cashew", "kn": "ಗೋಡಂಬಿ", "hi": "काजू", "ta": "முந்திரி", "alias": ["cashew", "kaju"],
        "kn_alt": ["ಗೇರು"],
        "hi_alt": [],
        "ta_stem": ["முந்திரி"],
        "te": "జీడిపప్పు",
        "ml": "കശുവണ്ടി",
        "te_stem": ["జీడిపప్పు", "జీడిమామిడి", "జీడి"],
        "ml_stem": ["കശുവണ്ടി", "കശുമാവ്", "കശുമാവ"],
        "mr": "काजू",
        "mr_alt": []},
}

# The crops offered as buttons and named aloud when the app asks "Which crop?". The full list is too long
# to read out. Any crop of CROPS is understood when it is said.
COMMON_CROPS = ["ragi", "paddy", "tomato", "maize", "cotton", "groundnut", "sugarcane", "arecanut", "onion"]

# Topics farmers ask the Kisan Call Centre about that none of the six services covers. The app has no
# checked source for them, so it says so plainly and gives the helpline. A topic word never takes a clear
# weather, insurance or PM-KISAN question away. Two cases are stronger than a service word: farm animals
# are never sent to the plant pest line, the mandi price or the crop insurance line, and inputs (fertilizer,
# seed, machines) are never sent to the mandi price. Words are matched at the start of a word.
NOT_COVERED = {
    "fertilizer": {
        "name": {"en": "fertilizer and nutrients", "kn": "ಗೊಬ್ಬರ ಮತ್ತು ಪೋಷಕಾಂಶ", "hi": "खाद और पोषक तत्व",
                 "ta": "உரம் மற்றும் ஊட்டச்சத்து", "te": "ఎరువులు మరియు పోషకాలు", "ml": "വളവും പോഷകങ്ങളും",
                 "mr": "खते आणि पोषक घटक"},
        "words": ["fertilizer", "fertilizers", "fertiliser", "fertilisers", "manure", "urea", "dap", "npk", "potash",
                  "nutrient", "nutrients", "compost", "khad", "khaad", "gobbara",
                  "ಗೊಬ್ಬರ", "ಯೂರಿಯಾ", "ಡಿಎಪಿ", "ಪೋಷಕಾಂಶ", "ಪೊಟ್ಯಾಷ್", "ಕಾಂಪೋಸ್ಟ್",
                  "खाद", "उर्वरक", "यूरिया", "डीएपी", "உரம்", "உரத்த", "உரங்கள", "உரமிட", "யூரியா",
                  "ఎరువు", "ఎరువుల", "యూరియా", "డీఏపీ", "పొటాష్", "కంపోస్ట్", "పోషక", "വളം", "വളത്ത", "വളപ്രയോഗ",
                  "യൂറിയ", "ഡിഎപി", "പൊട്ടാഷ്", "കമ്പോസ്റ്റ്", "പോഷക", "खत", "खते", "पोषक"]},
    "animals": {
        "name": {"en": "farm animals", "kn": "ಜಾನುವಾರು", "hi": "पशुपालन", "ta": "கால்நடை", "te": "పశువులు", "ml": "കന്നുകാലികൾ",
                 "mr": "पशुपालन"},
        "words": ["cow", "cows", "buffalo", "buffaloes", "goat", "goats", "sheep", "poultry", "hen", "hens", "chicken",
                  "cattle", "dairy", "milk", "calf", "bullock", "fish", "fishery", "veterinary", "gaay", "gai", "bhains",
                  "bakri", "murgi", "doodh",
                  "ಹಸು", "ಎಮ್ಮೆ", "ಮೇಕೆ", "ಕೋಳಿ", "ದನಗಳ", "ದನಕರು", "ಜಾನುವಾರು", "ಹಾಲು", "ಹಾಲಿನ", "ಕುರಿಗಳ", "ಕುರಿಗೆ",
                  "ಕುರಿ ಸಾಕ", "ಮೀನು", "ಪಶು",
                  "गाय", "भैंस", "बकरी", "मुर्गी", "पशु", "दूध", "मछली", "बैल",
                  "மாடு", "மாட்ட", "எருமை", "கோழி", "கால்நடை",
                  "ఆవు", "ఆవుల", "గేదె", "మేక", "కోడి", "కోళ్ల", "పశువు", "పశువుల", "పాడి", "పాలు", "చేప",
                  "గొర్రె", "പശു", "എരുമ", "ആട്", "ആടുക", "ആടിന", "കോഴി", "കന്നുകാലി", "പാൽ", "പാലിന", "ക്ഷീര",
                  "മീൻ", "മത്സ്യ", "म्हैस", "शेळी", "कोंबडी", "जनावरे", "जनावर", "मासे", "वासरू"]},
    "seeds": {
        "name": {"en": "seeds, varieties and sowing", "kn": "ಬೀಜ, ತಳಿ ಮತ್ತು ಬಿತ್ತನೆ", "hi": "बीज, किस्म और बुवाई",
                 "ta": "விதை, ரகம் மற்றும் விதைப்பு", "te": "విత్తనాలు, రకాలు మరియు విత్తడం", "ml": "വിത്ത്, ഇനം, വിതയ്ക്കൽ",
                 "mr": "बियाणे, वाण आणि पेरणी"},
        "words": ["seed", "seeds", "variety", "varieties", "sowing", "sow", "planting", "transplanting", "nursery",
                  "seedling", "seedlings", "beej", "buvai", "bitthane",
                  "ಬೀಜ", "ಬಿತ್ತನೆ", "ತಳಿ", "ಸಸಿ", "ನಾಟಿ",
                  "बीज", "बुवाई", "बुआई", "किस्म", "रोपाई", "விதை", "ரகம்", "ரகங்கள", "நாற்று", "நடவு",
                  "విత్తన", "విత్తు", "నాట్లు", "నారుమడి", "నారు", "വിത്ത", "വിതയ്ക്ക", "വിതക്ക", "ഞാറ്", "നടീൽ", "बियाणे", "बियाणं", "पेरणी", "वाण", "रोपे"]},
    "machinery": {
        "name": {"en": "farm machinery", "kn": "ಕೃಷಿ ಯಂತ್ರೋಪಕರಣ", "hi": "कृषि यंत्र", "ta": "வேளாண் இயந்திரங்கள்", "te": "వ్యవసాయ యంత్రాలు", "ml": "കാർഷിക യന്ത്രങ്ങൾ",
                 "mr": "शेती यंत्रे"},
        "words": ["tractor", "tractors", "tiller", "harvester", "machinery", "machine", "machines",
                  "ಟ್ರ್ಯಾಕ್ಟರ್", "ಟ್ರಾಕ್ಟರ್", "ಯಂತ್ರ", "ಟಿಲ್ಲರ್", "ट्रैक्टर", "मशीन", "कृषि यंत्र", "டிராக்டர்", "இயந்திர",
                  "ట్రాక్టర్", "యంత్ర", "టిల్లర్", "హార్వెస్టర్", "ട്രാക്ടർ", "യന്ത്ര", "ടില്ലർ",
                  "കൊയ്ത്തുയന്ത്ര", "ट्रॅक्टर", "यंत्र"]},
    "relief": {
        "name": {"en": "relief for crop loss", "kn": "ಬೆಳೆ ಹಾನಿ ಪರಿಹಾರ", "hi": "फसल नुकसान का मुआवज़ा",
                 "ta": "பயிர் சேத நிவாரணம்", "te": "పంట నష్ట పరిహారం", "ml": "വിളനാശ നഷ്ടപരിഹാരം",
                 "mr": "पीक नुकसान भरपाई"},
        # ಪರಿಹಾರ alone also means "remedy" ("what is the remedy for this disease"), so it is listed only in
        # the phrases that mean a payment.
        "words": ["compensation", "relief", "parihara",
                  "ಹಾನಿ ಪರಿಹಾರ", "ಹಾನಿಯ ಪರಿಹಾರ", "ನಷ್ಟ ಪರಿಹಾರ", "ನಷ್ಟದ ಪರಿಹಾರ", "ಬೆಳೆ ಪರಿಹಾರ", "ಪರಿಹಾರ ಹಣ",
                  "ಪರಿಹಾರದ ಹಣ", "ಪರಿಹಾರ ಧನ", "ಬರ ಪರಿಹಾರ", "ನೆರೆ ಪರಿಹಾರ", "ಪ್ರವಾಹ ಪರಿಹಾರ", "ಅತಿವೃಷ್ಟಿ ಪರಿಹಾರ",
                  "ಪರಿಹಾರ ಬಂದಿಲ್ಲ", "ಪರಿಹಾರ ಸಿಕ್ಕಿಲ್ಲ", "ಪರಿಹಾರ ಯಾವಾಗ",
                  "मुआवज़ा", "मुआवजा", "राहत", "நிவாரண", "இழப்பீட",
                  "నష్టపరిహార", "నష్ట పరిహార", "కరువు సాయం", "നഷ്ടപരിഹാര", "ദുരിതാശ്വാസ", "नुकसान भरपाई", "मदत निधी"]},
    "money": {
        "name": {"en": "loans and subsidies", "kn": "ಸಾಲ ಮತ್ತು ಸಹಾಯಧನ", "hi": "ऋण और सब्सिडी",
                 "ta": "கடன் மற்றும் மானியம்", "te": "రుణాలు మరియు సబ్సిడీ", "ml": "വായ്പയും സബ്സിഡിയും",
                 "mr": "कर्ज आणि अनुदान"},
        "words": ["loan", "loans", "subsidy", "subsidies", "credit card",
                  "ಸಾಲ ಮನ್ನಾ", "ಬೆಳೆ ಸಾಲ", "ಸಾಲ ಸೌಲಭ್ಯ", "ಸಾಲ ಬೇಕು", "ಸಾಲ ಸಿಗ", "ಸಾಲ ಪಡೆ", "ಸಾಲ ಕೊಡ", "ಸಾಲದ ಬಗ್ಗೆ", "ಸಾಲ ಬೇಕಾಗಿದೆ",
                  "ಸಬ್ಸಿಡಿ", "ಸಹಾಯಧನ", "ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್",
                  "ऋण", "कर्ज़", "कर्ज", "सब्सिडी", "अनुदान", "கடன்", "மானிய",
                  "రుణ", "అప్పు", "సబ్సిడీ", "రాయితీ", "క్రెడిట్ కార్డ్", "വായ്പ", "ലോൺ", "സബ്സിഡി", "കടം",
                  "ക്രെഡിറ്റ് കാർഡ്", "सबसिडी", "पीक कर्ज"]},
    "irrigation": {
        "name": {"en": "irrigation and borewells", "kn": "ನೀರಾವರಿ ಮತ್ತು ಕೊಳವೆಬಾವಿ", "hi": "सिंचाई और बोरवेल",
                 "ta": "நீர்ப்பாசனம் மற்றும் ஆழ்துளைக் கிணறு", "te": "నీటిపారుదల మరియు బోరుబావులు", "ml": "ജലസേചനവും കുഴൽക്കിണറും",
                 "mr": "सिंचन आणि बोअरवेल"},
        "words": ["irrigation", "borewell", "drip", "sprinkler", "sinchai", "pumpset",
                  "ನೀರಾವರಿ", "ಕೊಳವೆಬಾವಿ", "ಕೊಳವೆ ಬಾವಿ", "ಬೋರ್ವೆಲ್", "ತುಂತುರು", "ಪಂಪ್ ಸೆಟ್",
                  "सिंचाई", "बोरवेल", "ड्रिप", "நீர்ப்பாசன", "சொட்டுநீர்", "ஆழ்துளை",
                  "నీటిపారుదల", "బోరు", "బోర్‌వెల్", "డ్రిప్", "స్ప్రింక్లర్", "బిందు సేద్య", "తుంపర", "ജലസേചന",
                  "കുഴൽക്കിണ", "ബോർവെൽ", "ഡ്രിപ്പ്", "തുള്ളിനന", "സ്പ്രിങ്ക്ലർ", "सिंचन", "बोअरवेल", "ठिबक", "विहीर"]},
    "soil": {
        "name": {"en": "soil testing", "kn": "ಮಣ್ಣು ಪರೀಕ್ಷೆ", "hi": "मिट्टी की जाँच", "ta": "மண் பரிசோதனை", "te": "భూసార పరీక్ష", "ml": "മണ്ണ് പരിശോധന",
                 "mr": "माती परीक्षण"},
        "words": ["soil", "ಮಣ್ಣು", "ಮಣ್ಣಿನ", "मिट्टी", "மண் பரிசோத", "மண்வள",
                  "మట్టి పరీక్ష", "భూసార", "నేల పరీక్ష", "మట్టి నమూనా", "മണ്ണ്", "മണ്ണിന", "മണ്ണുപരിശോധന", "माती"]},
    "schemes": {
        "name": {"en": "other government schemes", "kn": "ಇತರ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು", "hi": "अन्य सरकारी योजनाएँ",
                 "ta": "பிற அரசுத் திட்டங்கள்", "te": "ఇతర ప్రభుత్వ పథకాలు", "ml": "മറ്റ് സർക്കാർ പദ്ധതികൾ",
                 "mr": "इतर सरकारी योजना"},
        "words": ["scheme", "schemes", "yojana", "yojane",
                  "ಯೋಜನೆ", "ಕೃಷಿ ಹೊಂಡ", "ಕೃಷಿ ಭಾಗ್ಯ", "ರೈತ ಸಿರಿ", "ಫ್ರೂಟ್ಸ್", "ಬೆಳೆ ಸಮೀಕ್ಷೆ", "योजना", "திட்ட", "పథక", "యోజన", "రైతు భరోసా", "రైతు బంధు", "പദ്ധതി", "യോജന"]},
}
# A sentence that names two topics gets the first of this list: a loan for a tractor is a question about a loan.
TOPIC_ORDER = ["money", "relief", "fertilizer", "animals", "seeds", "machinery", "irrigation", "soil", "schemes"]
# Stronger than a service word (see above).
TOPIC_BEATS = {"animals": ("pest", "price", "insurance"), "fertilizer": ("price",), "seeds": ("price",),
               "machinery": ("price",)}

YES_WORDS = ["yes", "yeah", "yep", "right", "correct", "ok", "okay", "haudu", "howdu", "houdu", "sari", "haan",
             "sahi", "theek", "aama", "aamam", "seri",
             "ಹೌದು", "ಹೌ", "ಹೌದ್ರಿ", "ಹೌದಪ್ಪ", "ಹೂಂ", "ಸರಿ", "ಆಯ್ತು",
             "हाँ", "सही", "ठीक", "बिल्कुल", "बिलकुल", "ओके",
             "ஆம்", "ஆமா", "சரி", "ஓகே", "అవును", "ఔను", "సరే", "ఓకే", "అതെ", "ശരി", "ഉവ്വ്", "ഓകെ", "हो", "होय", "बरोबर", "चालेल"]
NO_WORDS = ["no", "nope", "wrong", "illa", "alla", "tappu", "nahi", "nahin", "galat", "illai", "vendam",
            "ಇಲ್ಲ", "ಇಲ್ರಿ", "ಅಲ್ಲ", "ತಪ್ಪು", "ಬೇಡ",
            "नहीं", "नही", "गलत",
            "இல்ல", "வேண்டாம்", "தவற", "தப்பு",
            "కాదు", "లేదు", "వద్దు", "తప్పు", "അല്ല", "ഇല്ല", "വേണ്ട", "തെറ്റ്", "नाही", "नको", "चूक", "चुकीचे"]
# A yes-word that is negated means no: "not right", ಸರಿಯಿಲ್ಲ, सही नहीं, சரியில்லை. Without this list
# the app would take "not right" at the check of what it understood as a yes.
NOT_YES = ["not", "isn t", "wasn t", "sahi nahi", "theek nahi", "sari illa", "sari illai",
           "ಸರಿಯಿಲ್ಲ", "ಸರಿಯಲ್ಲ", "ಸರಿಯಾಗಿಲ್ಲ", "ಸರಿ ಇಲ್ಲ", "ಸರಿ ಅಲ್ಲ",
           "सही नहीं", "सही नही", "ठीक नहीं", "ठीक नही",
           "சரியில்ல", "சரியல்ல", "சரி இல்ல", "சரி அல்ல", "சரியாக இல்ல",
           "సరి కాదు", "సరికాదు", "సరిగా లేదు", "ശരിയല്ല", "ശരിയില്ല", "ശരി അല്ല", "बरोबर नाही", "नाही बरोबर"]

# Words that mark a follow-up which leans on the previous question.
FOLLOW_UP_WORDS = ["tomorrow", "next week", "and in", "what about", "also", "kal", "ನಾಳೆ", "ನಾಳಿ", "ಮತ್ತೆ", "ಹಾಗಾದರೆ",
                   "कल", "अगले हफ़्ते", "अगले सप्ताह", "நாளை", "அடுத்த வாரம்", "அப்படியானால்",
                   "రేపు", "రేపటి", "వచ్చే వారం", "మరి", "നാളെ", "നാളത്തെ", "അടുത്ത ആഴ്ച", "അപ്പോൾ", "उद्या", "पुढच्या आठवड्यात"]
TOMORROW_WORDS = ["tomorrow", "naale", "naalai", "kal", "ನಾಳೆ", "ನಾಳಿ", "कल", "நாளை", "రేపు", "రేపటి", "നാളെ", "നാളത്തെ", "उद्या", "उद्याचा", "उद्याचे"]

# Words for a later day. A forecast can use them; a price cannot, so a follow-up that names a
# day is never carried over to a price question.
LATER_WORDS = TOMORROW_WORDS + ["next week", "ಮುಂದಿನ ವಾರ", "अगले हफ़्ते", "अगले सप्ताह", "அடுத்த வாரம்", "पुढच्या आठवड्यात", "पुढील आठवड्यात"]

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
                 "இருக்கு", "உள்ளது", "இன்று", "இன்னைக்கு", "எவ்வளவு", "அதே", "என்",
                 "మరియు", "లో", "కి", "కు", "ఏమిటి", "ఏంటి", "ఎలా", "ఎలాగ", "ఉంది", "ఈరోజు", "ఇవాళ", "ఎంత",
                 "నా", "కూడా", "ఇప్పుడు", "అక్కడ", "అదే", "ഉം", "ഇൽ", "എന്ത്", "എങ്ങനെ", "ആണ്", "ഉണ്ട്",
                 "ഇന്ന്", "എത്ര", "എന്റെ", "കൂടി", "ഇപ്പോൾ", "അവിടെ", "അതേ"]
JOINING_STEMS = ["ಜಿಲ್ಲೆ", "மாவட்ட", "जिल", "జిల్లా", "ജില്ല"]          # "district", with whatever ending it has
# Kannada case endings that speech recognition sometimes writes as words of their own: "ರಾಗಿ ಗೆ" for ರಾಗಿಗೆ
# (for ragi), "ಯಾದಗಿರಿ ಯಲ್ಲಿ" for ಯಾದಗಿರಿಯಲ್ಲಿ (in Yadgir). On their own they say nothing.
JOINING_WORDS += ["ಗೆ", "ಕ್ಕೆ", "ಕೆ", "ಯಲ್ಲಿ", "ದಲ್ಲಿ", "ನಲ್ಲಿ", "ಅಲ್ಲಿ"]
# Marathi's small words, and its endings when speech recognition writes them apart: "कोलार ला", "टोमॅटो चा".
JOINING_WORDS += ["आणि", "मध्ये", "चा", "ची", "चे", "पण", "तर", "आता", "काय", "वर", "तिथे", "कसा", "कशी", "कसे", "आहे", "आहेत", "राहील", "होईल", "किती", "माझा", "माझी", "माझे", "माझ्या", "ला", "साठी", "सांगा"]

# "How much is tomato?" has no price word. When a sentence names a crop, has one of these words
# and says nothing else (only joining words), it counts as a weak hint of a price question: the
# app asks "Is this about mandi price?" before it answers. With any other word in the sentence
# ("How much water does sugarcane need?") these words count for nothing.
HOW_MUCH_WORDS = ["how much", "kitna", "kitne", "kitni", "eshtu", "yeshtu", "evvalavu", "evlo",
                  "ಎಷ್ಟು", "कितना", "कितने", "कितनी", "எவ்வளவு", "ఎంత", "എത്ര", "किती"]
HOW_MUCH_WEIGHT = 1

# "How much rain does ragi need?" names a crop, asks how much and says "need": it asks about the
# crop, not about the forecast. When the sentence holds nothing else (no place, no day, no other
# word), the weather words are set aside, and the app says it has no checked source for that crop
# question. NEED_JOINING are small words that may stand in such a sentence.
NEED_WORDS = ["need", "needs", "needed", "require", "requires", "required", "chahiye", "chaahiye", "zarurat",
              "jarurat", "beku", "thevai", "vendum",
              "ಬೇಕು", "ಬೇಕಾಗುತ್ತ", "ಅಗತ್ಯ", "ಅವಶ್ಯಕ", "चाहिए", "ज़रूरत", "जरूरत", "आवश्यक", "தேவை", "வேண்டும்", "కావాలి", "అవసరం", "అవసర", "വേണം", "ആവശ്യ", "पाहिजे", "हवे", "हवं", "गरज", "लागते", "लागतो"]
NEED_JOINING = ["do", "does", "for", "to", "grow", "crop", "a", "the", "of", "ko", "ke", "liye", "ki", "ku", "ge",
                "ಬೆಳೆ", "ಬೆಳೆಗೆ", "ಬೆಳೆಯಲು", "को", "के", "लिए", "की", "फसल", "பயிர", "வளர", "పంట", "పంటకు", "పెంచ", "വിള", "വിളയ്ക്ക്", "കൃഷി", "ला", "साठी", "पिकाला", "पीक"]

# Farmers' everyday doubts that the six services do not answer, used only to pick what to search YouTube for
# (youtube.TOPIC_SEARCH). A question that names one of these topics and a crop finds videos on that topic. These
# words never route a question: the topics of NOT_COVERED do that. Kannada and Tamil words are matched at the
# start of a word, so each is written long enough not to start an everyday word (ಕಳೆ alone also starts ಕಳೆದ,
# "last", so only ಕಳೆ with what follows it is listed).
VIDEO_TOPIC_WORDS = {
    "pests": ["pest", "pests", "insect", "insects", "disease", "diseases", "fungus", "fungal", "borer", "aphid",
              "aphids", "whitefly", "thrips", "mites", "wilt", "blight", "rot", "worm", "worms", "caterpillar",
              "keet", "keeda", "rog",
              "ಕೀಟ", "ರೋಗ", "ಹುಳು", "ಹುಳ", "ಕೀಡೆ",
              "कीट", "कीड़े", "कीड़ा", "रोग", "बीमारी", "इल्ली", "फफूंद", "कीड", "अळी",
              "பூச்சி", "நோய்", "புழு", "பூஞ்சை",
              "పురుగు", "పురుగుల", "తెగులు", "తెగుళ్ల", "చీడ",
              "കീടം", "കീട", "രോഗം", "രോഗ", "പുഴു", "കുമിൾ"],
    "weeds": ["weed", "weeds", "weedicide", "herbicide", "weeding",
              "ಕಳೆನಾಶಕ", "ಕಳೆ ನಿರ್ವಹಣೆ", "ಕಳೆ ನಿಯಂತ್ರಣ", "ಕಳೆಗಳ", "ಕಳೆ ತೆಗೆ", "ಕಳೆ ಕೀಳ",
              "खरपतवार", "निराई", "तण", "तणनाशक",
              "களைக்கொல்லி", "களை எடு", "களைகள", "களை கட்டுப்பா", "களை மேலாண்", "களையெடு",
              "కలుపు మొక్క", "కలుపు నివారణ", "కలుపు మందు", "కలుపు నిర్మూలన",
              "കളനാശിനി", "കളനിയന്ത്രണ", "കളകൾ", "കള നിയന്ത്രണ"],
    "harvest": ["harvest", "harvesting", "storage", "post harvest", "post-harvest",
                "ಕೊಯ್ಲು", "ಕಟಾವು", "ಸಂಗ್ರಹಣೆ",
                "कटाई", "भंडारण", "काढणी", "साठवण",
                "அறுவடை", "சேமிப்பு",
                "కోత", "నిల్వ",
                "വിളവെടുപ്പ്", "വിളവെടുപ്പ", "സംഭരണ"],
    "yield": ["yield", "yields", "production", "productivity", "upaj", "paidavar",
              "ಇಳುವರಿ", "ಉತ್ಪಾದನೆ",
              "उपज", "पैदावार", "उत्पादन", "उतारा",
              "மகசூல்", "விளைச்சல்",
              "దిగుబడి", "ఉత్పత్తి",
              "വിളവ്", "ഉത്പാദന", "ഉൽപാദന"],
    "organic": ["organic", "natural farming", "jeevamrutha", "jeevamrut", "jivamrut",
                "ಸಾವಯವ", "ಜೀವಾಮೃತ", "ನೈಸರ್ಗಿಕ ಕೃಷಿ",
                "जैविक", "प्राकृतिक खेती", "जीवामृत", "सेंद्रिय",
                "இயற்கை விவசா", "இயற்கை முறை", "ஜீவாமிர்த",
                "సేంద్రియ", "ప్రకృతి వ్యవసాయ", "జీవామృత",
                "ജൈവ", "ജീവാമൃത"],
    "cost": ["cost", "costs", "expense", "expenses", "profit", "profits", "income", "investment", "kharcha", "munafa",
             "ಖರ್ಚು", "ಲಾಭ", "ಆದಾಯ", "ವೆಚ್ಚ",
             "लागत", "खर्च", "खर्चा", "मुनाफा", "मुनाफ़ा", "कमाई", "आमदनी", "नफा",
             "செலவு", "லாபம்", "லாப", "வருமான",
             "ఖర్చు", "లాభం", "లాభ", "ఆదాయం", "ఆదాయ",
             "ചെലവ്", "ചെലവ", "ലാഭം", "ലാഭ", "വരുമാന"],
}

# Which topic a video search is for when a question names more than one: the most specific first.
VIDEO_TOPIC_ORDER = ["pests", "weeds", "fertilizer", "irrigation", "seeds", "soil", "harvest", "yield", "organic",
                     "cost", "money", "relief", "machinery"]
