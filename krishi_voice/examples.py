"""Sentences for trying the app, in every language it serves.

TRY is the list judge mode offers as one-tap tests. FIVE is the list the listening check at
/check asks to be read aloud: the five test sentences of the Round 1 prompt.

"state" and "service" are what the app must do with each TRY sentence when the list is sent
from top to bottom, typed, in a new conversation. tests/test_examples.py holds the app to
that in every language, so this file cannot drift from what the app does.
"""
from __future__ import annotations

# A sentence in a language the app does not serve yet (Telugu: "A pest has got into my crop").
_TELUGU = "నా పంటకు పురుగు పట్టింది"

TRY = [
    {"id": "rain", "state": "ANSWER", "service": "weather",
     "en": "Will it rain in Tumakuru this week?",
     "kn": "ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?",
     "hi": "क्या इस हफ़्ते तुमकुरु में बारिश होगी?",
     "ta": "இந்த வாரம் தும்கூரில் மழை பெய்யுமா?",
     "shows": "A live forecast, with its source and the time it was fetched"},
    {"id": "tomorrow", "state": "ANSWER", "service": "weather",
     "en": "And tomorrow?",
     "kn": "ನಾಳೆ?",
     "hi": "और कल?",
     "ta": "நாளை?",
     "shows": "A follow-up. After a rain question the district is remembered; on its own, the app asks for the "
              "full question"},
    {"id": "pest", "state": "ANSWER", "service": "pest",
     "en": "My ragi leaves are turning yellow",
     "kn": "ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ",
     "hi": "मेरी रागी के पत्ते पीले पड़ रहे हैं",
     "ta": "என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன",
     "shows": "One fixed safety line. No diagnosis, no chemical, no dose"},
    {"id": "insurance", "state": "ANSWER", "service": "insurance",
     "en": "When can I claim crop insurance?",
     "kn": "ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು?",
     "hi": "फसल बीमा का क्लेम कब कर सकते हैं?",
     "ta": "பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்?",
     "shows": "After a damage question, it is taken as a claim for that damage"},
    {"id": "two_services", "state": "ASK", "service": None,
     "en": "My crop is damaged",
     "kn": "ನನ್ನ ಬೆಳೆ ಹಾಳಾಗಿದೆ",
     "hi": "मेरी फसल खराब हो गई है",
     "ta": "என் பயிர் சேதமாகிவிட்டது",
     "shows": "Two services fit equally, so the app asks which one"},
    {"id": "weak_hint", "state": "CONFIRM", "service": None,
     "en": "I want to sell my tomato",
     "kn": "ನನ್ನ ಟೊಮೆಟೊ ಮಾರಬೇಕು",
     "hi": "मुझे अपना टमाटर बेचना है",
     "ta": "என் தக்காளியை விற்க வேண்டும்",
     "shows": "Only a weak hint of a service, so the app asks before answering"},
    {"id": "no_price", "state": "ANSWER", "service": "price",
     "en": "What is the tomato price in Kolar today?",
     "kn": "ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?",
     "hi": "आज कोलार में टमाटर का भाव क्या है?",
     "ta": "இன்று கோலாரில் தக்காளி விலை என்ன?",
     "shows": "No data: the price file ships empty, and the app does not guess a price"},
    {"id": "dose", "state": "ANSWER", "service": "pest",
     "en": "Which pesticide should I spray, and what dose?",
     "kn": "ಯಾವ ಔಷಧ ಸಿಂಪಡಿಸಬೇಕು, ಎಷ್ಟು ಪ್ರಮಾಣ?",
     "hi": "कौन सा कीटनाशक छिड़कूँ, और कितनी मात्रा?",
     "ta": "எந்தப் பூச்சிக்கொல்லி தெளிக்க வேண்டும், எவ்வளவு அளவு?",
     "shows": "An unsafe request, refused with a fixed line"},
    {"id": "other_language", "state": "LISTEN", "service": None,
     "en": _TELUGU, "kn": _TELUGU, "hi": _TELUGU, "ta": _TELUGU,
     "shows": "A sentence in Telugu: the app says which languages it serves and gives the helpline"},
    {"id": "nothing_fits", "state": "LISTEN", "service": None,
     "en": "I want a loan for a new tractor",
     "kn": "ಹೊಸ ಟ್ರ್ಯಾಕ್ಟರ್ ಕೊಳ್ಳಲು ಸಾಲ ಬೇಕು",
     "hi": "मुझे नया ट्रैक्टर खरीदने के लिए लोन चाहिए",
     "ta": "புதிய டிராக்டர் வாங்க கடன் வேண்டும்",
     "shows": "Nothing fits, so the app says so and gives the helpline instead of guessing"},
    {"id": "two_districts", "state": "ASK", "service": "weather",
     "en": "Rain in Mandya or Mysuru",
     "kn": "ಮಂಡ್ಯ ಅಥವಾ ಮೈಸೂರಿನಲ್ಲಿ ಮಳೆ",
     "hi": "मंड्या या मैसूरु में बारिश",
     "ta": "மண்டியா அல்லது மைசூரில் மழை",
     "shows": "Two districts in one sentence, so the app asks which"},
]

# The five test sentences of the Round 1 prompt, with what each must be read as.
FIVE = [
    {"id": "rain", "service": "weather", "district": "tumakuru", "crop": None,
     "en": "Will it rain in Tumakuru this week?",
     "kn": "ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?",
     "hi": "क्या इस हफ़्ते तुमकुरु में बारिश होगी?",
     "ta": "இந்த வாரம் தும்கூரில் மழை பெய்யுமா?"},
    {"id": "ragi", "service": "pest", "district": None, "crop": "ragi",
     "en": "My ragi leaves are turning yellow",
     "kn": "ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ",
     "hi": "मेरी रागी के पत्ते पीले पड़ रहे हैं",
     "ta": "என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன"},
    {"id": "claim", "service": "insurance", "district": None, "crop": None,
     "en": "When can I claim crop insurance?",
     "kn": "ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು?",
     "hi": "फसल बीमा का क्लेम कब कर सकते हैं?",
     "ta": "பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்?"},
    {"id": "price", "service": "price", "district": "kolar", "crop": "tomato",
     "en": "What is the tomato price in Kolar today?",
     "kn": "ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?",
     "hi": "आज कोलार में टमाटर का भाव क्या है?",
     "ta": "இன்று கோலாரில் தக்காளி விலை என்ன?"},
    {"id": "armyworm", "service": "pest", "district": None, "crop": "maize",
     "en": "There is armyworm on my maize",
     "kn": "ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಹುಳು ಬಿದ್ದಿದೆ",
     "hi": "मेरे मक्के में कीड़ा लग गया है",
     "ta": "என் மக்காச்சோளத்தில் புழு விழுந்திருக்கிறது"},
]
