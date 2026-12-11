"""Every crop, fruit, vegetable and flower a farmer can ask for videos about.

The 55 crops of the price and pest services (catalogue.CROPS) are the core. The fresh fruit, vegetables and
flowers a seller can list (nearby.EXTRA) and the other crops grown in India below (MORE) are added for videos only:
a question about one of them finds videos on YouTube, but the price and pest services still cover the 55 alone.

Each entry has the shape of catalogue.CROPS, so the router's own matching reads it. Kannada and Tamil names are
matched at the start of a word; Devanagari names as whole words; Latin names as whole words.
"""
from __future__ import annotations

from typing import Any, Dict, List

from . import catalogue as cat
from . import nearby
from .router import Text, find_crops


def _plant(en: str, alias: List[str], kn: List[str], hi: List[str], ta: List[str], te: List[str], ml: List[str],
           mr: List[str]) -> Dict[str, Any]:
    """An entry in catalogue.CROPS's shape. Each language's list starts with the name said back to the farmer."""
    return {"en": en, "alias": alias,
            "kn": kn[0], "kn_alt": kn[1:],
            "hi": hi[0], "hi_alt": hi[1:],
            "ta": ta[0], "ta_stem": ta,
            "te": te[0], "te_stem": te,
            "ml": ml[0], "ml_stem": ml,
            "mr": mr[0], "mr_alt": mr[1:]}


MORE: Dict[str, Dict[str, Any]] = {
    # Grains and millets
    "barley": _plant("barley", ["barley", "jau"], ["ಬಾರ್ಲಿ", "ಜವೆಗೋಧಿ"], ["जौ"], ["பார்லி"], ["బార్లీ"], ["ബാർലി"],
                     ["जव", "बार्ली"]),
    "foxtailmillet": _plant("foxtail millet", ["foxtail millet", "kangni", "navane"], ["ನವಣೆ"], ["कंगनी", "काकुन"],
                            ["தினை"], ["కొర్రలు", "కొర్ర"], ["തിന"], ["राळा"]),
    "littlemillet": _plant("little millet", ["little millet", "kutki", "samai", "saame"], ["ಸಾಮೆ"], ["कुटकी"],
                           ["சாமை"], ["సామలు", "సామ"], ["ചാമ"], ["वरई", "वरी"]),
    "kodomillet": _plant("kodo millet", ["kodo millet", "kodo", "harka", "varagu"], ["ಹಾರಕ"], ["कोदो"], ["வரகு"],
                         ["అరికెలు", "అరిక"], ["വരക്"], ["कोद्रा"]),
    "barnyardmillet": _plant("barnyard millet", ["barnyard millet", "sanwa", "jhangora", "oodalu"], ["ಊದಲು"],
                             ["सांवा", "झंगोरा"], ["குதிரைவாலி"], ["ఊదలు"], ["കുതിരവാലി"], ["भगर"]),
    "prosomillet": _plant("proso millet", ["proso millet", "barri", "baragu", "cheena"], ["ಬರಗು"], ["चीना"],
                          ["பனிவரகு"], ["వరిగలు"], ["പനിവരക്"], ["वरी"]),
    # Pulses
    "lentil": _plant("lentil", ["lentil", "lentils", "masoor", "masur"], ["ಮಸೂರ"], ["मसूर"], ["மசூர்"], ["మసూర్"],
                     ["മസൂർ"], ["मसूर"]),
    "rajma": _plant("kidney bean", ["rajma", "kidney bean", "kidney beans"], ["ರಾಜ್ಮಾ"], ["राजमा"], ["ராஜ்மா"],
                    ["రాజ్మా"], ["രാജ്മ"], ["राजमा"]),
    "clusterbean": _plant("cluster bean", ["cluster bean", "cluster beans", "guar", "gawar"], ["ಗೋರಿಕಾಯಿ"],
                          ["ग्वार"], ["கொத்தவரங்காய்", "கொத்தவரை"], ["గోరుచిక్కుడు"], ["കൊത്തമര"], ["गवार"]),
    # Oilseeds
    "mustard": _plant("mustard", ["mustard", "sarson", "rai"], ["ಸಾಸಿವೆ"], ["सरसों", "सरसो", "राई"], ["கடுகு"],
                      ["ఆవాలు", "ఆవ"], ["കടുക്"], ["मोहरी"]),
    "linseed": _plant("linseed", ["linseed", "flaxseed", "flax", "alsi"], ["ಅಗಸೆ"], ["अलसी"], ["ஆளி விதை", "ஆளிவிதை"],
                      ["అవిసె"], ["ചണവിത്ത്"], ["जवस"]),
    "castor": _plant("castor", ["castor", "arandi"], ["ಹರಳು"], ["अरंडी", "अरंड"], ["ஆமணக்கு"], ["ఆముదం", "ఆముద"],
                     ["ആവണക്ക്"], ["एरंड", "एरंडी"]),
    "oilpalm": _plant("oil palm", ["oil palm", "palm oil"], ["ಎಣ್ಣೆ ತಾಳೆ", "ತಾಳೆ ಎಣ್ಣೆ"], ["ऑयल पाम", "पाम ऑयल"],
                      ["எண்ணெய் பனை", "பாமாயில்"], ["ఆయిల్ పామ్", "ఆయిల్పామ్"], ["എണ്ണപ്പന"], ["तेल ताड"]),
    # Fibre and plantation crops
    "jute": _plant("jute", ["jute", "patsan"], ["ಸೆಣಬು"], ["जूट", "पटसन"], ["சணல்"], ["జనుము"], ["ചണം"], ["ताग"]),
    "tea": _plant("tea", ["tea", "tea plantation", "chai"], ["ಚಹಾ"], ["चाय"], ["தேயிலை"], ["తేయాకు"], ["തേയില"],
                  ["चहा"]),
    "rubber": _plant("rubber", ["rubber"], ["ರಬ್ಬರ್"], ["रबड़", "रबर"], ["ரப்பர்"], ["రబ్బరు"], ["റബ്ബർ"], ["रबर"]),
    # Spices
    "cumin": _plant("cumin", ["cumin", "jeera", "jira"], ["ಜೀರಿಗೆ"], ["जीरा"], ["சீரகம்", "சீரக"], ["జీలకర్ర"],
                    ["ജീരകം"], ["जिरे"]),
    "fennel": _plant("fennel", ["fennel", "saunf", "sounf"], ["ಸೋಂಪು"], ["सौंफ"], ["பெருஞ்சீரகம்", "சோம்பு"],
                     ["సోంపు"], ["പെരുംജീരകം"], ["बडीशेप"]),
    "clove": _plant("clove", ["clove", "cloves", "laung"], ["ಲವಂಗ"], ["लौंग"], ["கிராம்பு"], ["లవంగం", "లవంగ"],
                    ["ഗ്രാമ്പൂ"], ["लवंग"]),
    "nutmeg": _plant("nutmeg", ["nutmeg", "jaiphal"], ["ಜಾಯಿಕಾಯಿ"], ["जायफल"], ["ஜாதிக்காய்"], ["జాజికాయ"],
                     ["ജാതിക്ക", "ജാതി"], ["जायफळ"]),
    "cinnamon": _plant("cinnamon", ["cinnamon", "dalchini"], ["ದಾಲ್ಚಿನ್ನಿ"], ["दालचीनी"], ["இலவங்கப்பட்டை", "பட்டை மரம்"],
                       ["దాల్చిన", "దాల్చినచెక్క"], ["കറുവപ്പട്ട"], ["दालचिनी"]),
    "vanilla": _plant("vanilla", ["vanilla"], ["ವೆನಿಲಾ"], ["वनीला", "वेनिला"], ["வெனிலா"], ["వెనిలా"], ["വാനില"],
                      ["व्हॅनिला"]),
    # Vegetables
    "ashgourd": _plant("ash gourd", ["ash gourd", "white pumpkin", "petha"], ["ಬೂದುಕುಂಬಳ", "ಬೂದು ಕುಂಬಳ"], ["पेठा"],
                       ["சாம்பல் பூசணி", "வெண்பூசணி"], ["బూడిద గుమ్మడి", "బూడిదగుమ్మడి"], ["കുമ്പളം", "കുമ്പള"],
                       ["कोहळा"]),
    "colocasia": _plant("colocasia", ["colocasia", "taro", "arbi", "arvi"], ["ಕೆಸುವಿನ ಗಡ್ಡೆ", "ಕೆಸು"], ["अरबी", "अरवी"],
                        ["சேப்பங்கிழங்கு", "சேம்பு"], ["చామదుంప", "చామ దుంప"], ["ചേമ്പ്"], ["अळू"]),
    "chowchow": _plant("chow chow", ["chow chow", "chayote", "squash"], ["ಸೀಮೆಬದನೆ", "ಸೀಮೆ ಬದನೆ"], ["चायोट", "इस्कुस"],
                       ["சௌசௌ", "சௌ சௌ"], ["బెంగళూరు వంకాయ"], ["ചൗ ചൗ", "ചൗചൗ"], ["चायोटे"]),
    "broccoli": _plant("broccoli", ["broccoli"], ["ಬ್ರೊಕೊಲಿ", "ಬ್ರೊಕೋಲಿ"], ["ब्रोकली", "ब्रोकोली"], ["ப்ரோக்கோலி", "புரோக்கோலி"],
                       ["బ్రోకలీ"], ["ബ്രോക്കോളി"], ["ब्रोकोली"]),
    "lettuce": _plant("lettuce", ["lettuce"], ["ಲೆಟ್ಯೂಸ್"], ["लेट्यूस", "सलाद पत्ता"], ["லெட்யூஸ்"], ["లెట్యూస్"],
                      ["ലെറ്റ്യൂസ്"], ["लेट्यूस"]),
    # Fruit and nuts
    "plum": _plant("plum", ["plum", "plums", "aloo bukhara"], ["ಪ್ಲಮ್"], ["आलूबुखारा"], ["பிளம்"], ["ప్లం"], ["പ്ലം"],
                   ["आलूबुखार"]),
    "pear": _plant("pear", ["pear", "pears", "nashpati"], ["ಪಿಯರ್", "ಮರಸೇಬು"], ["नाशपाती"], ["பேரிக்காய்"],
                   ["బేరిపండు"], ["സബർജൽ"], ["नासपती"]),
    "peach": _plant("peach", ["peach", "peaches", "aadu"], ["ಪೀಚ್"], ["आड़ू"], ["பீச் பழம்"], ["పీచ్ పండు"],
                    ["പീച്ച്"], ["पीच"]),
    "apricot": _plant("apricot", ["apricot", "apricots", "khubani"], ["ಏಪ್ರಿಕಾಟ್"], ["खुबानी"], ["ஆப்ரிகாட்"],
                      ["ఆప్రికాట్"], ["ആപ്രിക്കോട്ട്"], ["जर्दाळू"]),
    "walnut": _plant("walnut", ["walnut", "walnuts", "akhrot"], ["ಅಕ್ರೋಟ್", "ಅಕ್ರೋಟು"], ["अखरोट"], ["அக்ரூட்"],
                     ["అక్రోట్"], ["വാൽനട്ട്"], ["अक्रोड"]),
    "almond": _plant("almond", ["almond", "almonds", "badam"], ["ಬಾದಾಮಿ"], ["बादाम"], ["பாதாம்"], ["బాదం"], ["ബദാം"],
                     ["बदाम"]),
    "kiwi": _plant("kiwi", ["kiwi", "kiwifruit"], ["ಕಿವಿ ಹಣ್ಣು"], ["कीवी"], ["கிவி"], ["కివి"], ["കിവി"], ["किवी"]),
    "datepalm": _plant("date palm", ["date palm", "dates", "khajur"], ["ಖರ್ಜೂರ"], ["खजूर"], ["பேரீச்சை", "பேரிச்சை"],
                       ["ఖర్జూరం", "ఖర్జూర"], ["ഈന്തപ്പഴം", "ഈന്തപ്പന"], ["खजूर"]),
    "passionfruit": _plant("passion fruit", ["passion fruit"], ["ಪ್ಯಾಶನ್ ಫ್ರೂಟ್"], ["पैशन फ्रूट"], ["பேஷன் பழம்", "பேஷன் ஃப்ரூட்"],
                           ["ప్యాషన్ ఫ్రూట్"], ["പാഷൻ ഫ്രൂട്ട്"], ["पॅशन फ्रूट"]),
    "mulberry": _plant("mulberry", ["mulberry", "shahtoot"], ["ಹಿಪ್ಪುನೇರಳೆ"], ["शहतूत"], ["மல்பெரி"], ["మల్బరీ"],
                       ["മൾബറി"], ["तुती"]),
    "cherry": _plant("cherry", ["cherry", "cherries"], ["ಚೆರ್ರಿ"], ["चेरी"], ["செர்ரி"], ["చెర్రీ"], ["ചെറി"], ["चेरी"]),
    # Flowers
    "gerbera": _plant("gerbera", ["gerbera"], ["ಜರ್ಬೆರಾ"], ["जरबेरा"], ["ஜெர்பெரா"], ["జెర్బెరా"], ["ജെർബെറ"], ["जरबेरा"]),
    "orchid": _plant("orchid", ["orchid", "orchids"], ["ಆರ್ಕಿಡ್"], ["ऑर्किड"], ["ஆர்க்கிட்"], ["ఆర్కిడ్"], ["ഓർക്കിഡ്"],
                     ["ऑर्किड"]),
    "carnation": _plant("carnation", ["carnation", "carnations"], ["ಕಾರ್ನೇಶನ್"], ["कार्नेशन"], ["கார்னேஷன்"],
                        ["కార్నేషన్"], ["കാർണേഷൻ"], ["कार्नेशन"]),
    "gladiolus": _plant("gladiolus", ["gladiolus"], ["ಗ್ಲಾಡಿಯೋಲಸ್"], ["ग्लेडियोलस"], ["கிளாடியோலஸ்"], ["గ్లాడియోలస్"],
                        ["ഗ്ലാഡിയോലസ്"], ["ग्लॅडिओलस"]),
    "aster": _plant("aster", ["aster"], ["ಆಸ್ಟರ್"], ["एस्टर"], ["ஆஸ்டர்"], ["ఆస్టర్"], ["ആസ്റ്റർ"], ["अस्टर"]),
    "lily": _plant("lily", ["lily", "lilies"], ["ಲಿಲ್ಲಿ"], ["लिली"], ["லில்லி"], ["లిల్లీ"], ["ലില്ലി"], ["लिली"]),
    "dahlia": _plant("dahlia", ["dahlia"], ["ಡೇಲಿಯಾ"], ["डहलिया"], ["டேலியா"], ["డాలియా"], ["ഡാലിയ"], ["डेलिया"]),
}

# All that a farmer can ask videos about: the 55 crops first, so their names win where two match.
PLANTS: Dict[str, Dict[str, Any]] = dict(cat.CROPS)
PLANTS.update({k: v for k, v in nearby.EXTRA.items() if k not in PLANTS})
PLANTS.update({k: v for k, v in MORE.items() if k not in PLANTS})


def find_plants(text: Text) -> List[str]:
    """Every crop, fruit, vegetable or flower the sentence names (PLANTS), the 55 crops first."""
    return find_crops(text, PLANTS)
