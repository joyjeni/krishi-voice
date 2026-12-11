"""Every line the app speaks or shows, in one place, in English, Kannada, Hindi and Tamil.

STATUS OF THE WORDING
  Kannada  written during the hackathon, and read again line by line on 29 November 2026.
           Not yet checked by a Kannada speaker (docs/kannada_review.md).
  Hindi    written on 29 November 2026. Not yet checked by a Hindi
           speaker (docs/hindi_review.md). First-person lines avoid gendered verb forms, so
           they fit whichever voice the device has.
  Tamil    written on 29 November 2026. Not yet checked by a Tamil
           speaker (docs/tamil_review.md).
Each review sheet lists every line with its meaning and a column for the reviewer.
"""
from __future__ import annotations

from typing import Dict

from .languages import CODES, Line

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"],
    "kn": ["ಜನವರಿ", "ಫೆಬ್ರವರಿ", "ಮಾರ್ಚ್", "ಏಪ್ರಿಲ್", "ಮೇ", "ಜೂನ್", "ಜುಲೈ", "ಆಗಸ್ಟ್", "ಸೆಪ್ಟೆಂಬರ್", "ಅಕ್ಟೋಬರ್",
           "ನವೆಂಬರ್", "ಡಿಸೆಂಬರ್"],
    "hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर",
           "दिसंबर"],
    "ta": ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்",
           "நவம்பர்", "டிசம்பர்"],
}

STRINGS: Dict[str, Line] = {
    # ---- prompts ------------------------------------------------------------------
    "ask_problem": {
        "en": "Tell me your problem. Say it, or type it in the box.",
        "kn": "ನಿಮ್ಮ ಸಮಸ್ಯೆ ಹೇಳಿ. ಮಾತನಾಡಿ, ಅಥವಾ ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ.",
        "hi": "अपनी समस्या बताइए। बोलिए, या बॉक्स में टाइप कीजिए।",
        "ta": "உங்கள் பிரச்சினையைச் சொல்லுங்கள். பேசுங்கள், அல்லது பெட்டியில் தட்டச்சு செய்யுங்கள்.",
    },
    "another_question": {
        "en": "Do you have another question?",
        "kn": "ಇನ್ನೊಂದು ಪ್ರಶ್ನೆ ಇದೆಯೇ?",
        "hi": "क्या आपका कोई और सवाल है?",
        "ta": "வேறு ஏதாவது கேள்வி இருக்கிறதா?",
    },
    "greeting": {
        "en": "Namaskara.",
        "kn": "ನಮಸ್ಕಾರ.",
        "hi": "नमस्ते।",
        "ta": "வணக்கம்.",
    },
    "is_it_service": {
        "en": "Is this about {a}? Say yes or no.",
        "kn": "ಇದು {a} ಬಗ್ಗೆಯೇ? ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.",
        "hi": "क्या यह {a} के बारे में है? हाँ या नहीं बोलिए।",
        "ta": "இது {a} பற்றியதா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "ask_crop": {
        "en": "Which crop?",
        "kn": "ಯಾವ ಬೆಳೆ?",
        "hi": "कौन सी फसल?",
        "ta": "எந்தப் பயிர்?",
    },
    "ask_district": {
        # The farmer is asked to add the word "district". In the voice test of 5 December 2026 Chrome heard a
        # district's name said alone correctly 13 times in 31, and with ಜಿಲ್ಲೆ after it 30 times in 31.
        "en": "Which district are you in? Say the name with the word district. For example: Kolar district.",
        "kn": "ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿ ಇದ್ದೀರಿ? ಹೆಸರಿನ ಜೊತೆ ಜಿಲ್ಲೆ ಎಂದು ಸೇರಿಸಿ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: ಕೋಲಾರ ಜಿಲ್ಲೆ.",
        "hi": "आप किस ज़िले में हैं? नाम के साथ ज़िला बोलिए। जैसे: कोलार ज़िला।",
        "ta": "நீங்கள் எந்த மாவட்டத்தில் இருக்கிறீர்கள்? பெயருடன் மாவட்டம் என்று சேர்த்துச் சொல்லுங்கள். எடுத்துக்காட்டாக: கோலார் "
              "மாவட்டம்.",
    },
    "which_district": {
        "en": "Did you say {a} or {b}?",
        "kn": "ನೀವು ಹೇಳಿದ್ದು {a} ಅಥವಾ {b}?",
        "hi": "आपने {a} कहा या {b}?",
        "ta": "நீங்கள் சொன்னது {a} அல்லது {b}?",
    },
    "which_service": {
        "en": "Is this about {a} or {b}?",
        "kn": "ಇದು {a} ಬಗ್ಗೆಯೇ ಅಥವಾ {b} ಬಗ್ಗೆಯೇ?",
        "hi": "क्या यह {a} के बारे में है, या {b} के बारे में?",
        "ta": "இது {a} பற்றியதா, அல்லது {b} பற்றியதா?",
    },
    # ---- when things go wrong -------------------------------------------------------
    "not_heard": {
        "en": "Please say it once more, from a quieter place if you can.",
        "kn": "ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಸಾಧ್ಯವಾದರೆ ಶಾಂತವಾದ ಜಾಗದಿಂದ.",
        "hi": "कृपया एक बार फिर बोलिए, हो सके तो किसी शांत जगह से।",
        "ta": "தயவுசெய்து மீண்டும் ஒருமுறை சொல்லுங்கள், முடிந்தால் அமைதியான இடத்திலிருந்து.",
    },
    "say_again_slowly": {
        "en": "Please say it again, slowly.",
        "kn": "ದಯವಿಟ್ಟು ನಿಧಾನವಾಗಿ ಮತ್ತೆ ಹೇಳಿ.",
        "hi": "कृपया धीरे-धीरे दोबारा बोलिए।",
        "ta": "தயவுசெய்து மெதுவாக மீண்டும் சொல்லுங்கள்.",
    },
    "use_buttons": {
        "en": "Here is an easy way: please tap one of these buttons, or call the farmer helpline on {number}. They "
              "will be glad to help.",
        "kn": "ಒಂದು ಸುಲಭ ದಾರಿ: ದಯವಿಟ್ಟು ಇವುಗಳಲ್ಲಿ ಒಂದು ಬಟನ್ ಒತ್ತಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು "
              "ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "एक आसान तरीका: कृपया इनमें से कोई एक बटन दबाइए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से "
              "आपकी मदद करेंगे।",
        "ta": "ஒரு எளிய வழி: தயவுசெய்து இவற்றில் ஒரு பட்டனை அழுத்துங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை "
              "அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "other_language": {
        "en": "I work in Kannada, Hindi, Tamil and English for now. Please ask in one of them, or call the farmer "
              "helpline on {number}.",
        "kn": "ಸದ್ಯಕ್ಕೆ ನಾನು ಕನ್ನಡ, ಹಿಂದಿ, ತಮಿಳು ಮತ್ತು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಮಾತ್ರ ಕೆಲಸ ಮಾಡುತ್ತೇನೆ. ದಯವಿಟ್ಟು ಅವುಗಳಲ್ಲಿ ಒಂದರಲ್ಲಿ ಕೇಳಿ, "
              "ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ.",
        "hi": "अभी यह ऐप सिर्फ़ कन्नड़, हिंदी, तमिल और अंग्रेज़ी में काम करता है। कृपया इनमें से किसी एक भाषा में पूछिए, "
              "या किसान हेल्पलाइन {number} पर कॉल कीजिए।",
        "ta": "இப்போதைக்கு நான் கன்னடம், இந்தி, தமிழ், ஆங்கிலம் ஆகிய மொழிகளில் மட்டுமே வேலை செய்கிறேன். தயவுசெய்து "
              "அவற்றில் ஒன்றில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும்.",
    },
    "not_sure": {
        "en": "For the right answer to this, please call the farmer helpline on {number}. They will be glad to help.",
        "kn": "ಇದಕ್ಕೆ ಸರಿಯಾದ ಉತ್ತರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "इसके सही जवाब के लिए कृपया किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "இதற்குச் சரியான பதிலுக்கு, தயவுசெய்து {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் "
              "மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "cannot_answer_crop": {
        "en": "I share only checked answers. For this question about {crop}, please call the farmer helpline on "
              "{number}. They will be glad to help.",
        "kn": "ನಾನು ಪರಿಶೀಲಿಸಿದ ಉತ್ತರಗಳನ್ನು ಮಾತ್ರ ಹೇಳುತ್ತೇನೆ. {crop} ಬಗ್ಗೆ ಇರುವ ಈ ಪ್ರಶ್ನೆಗೆ ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ "
              "{number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "यह ऐप सिर्फ़ जाँचे हुए जवाब देता है। {crop} के बारे में इस सवाल के लिए कृपया किसान हेल्पलाइन "
              "{number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "நான் சரிபார்க்கப்பட்ட பதில்களை மட்டுமே சொல்வேன். {crop} பற்றிய இந்தக் கேள்விக்கு, தயவுசெய்து "
              "{number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "need_full_question": {
        "en": "Please tell me the full question, and I will find the right service for you.",
        "kn": "ದಯವಿಟ್ಟು ಪೂರ್ತಿ ಪ್ರಶ್ನೆಯನ್ನು ಹೇಳಿ, ನಿಮಗೆ ಸರಿಯಾದ ಸೇವೆಯನ್ನು ನಾನು ಹುಡುಕುತ್ತೇನೆ.",
        "hi": "कृपया पूरा सवाल बोलिए, ताकि आपको सही सेवा तक पहुँचाया जा सके।",
        "ta": "தயவுசெய்து முழுக் கேள்வியையும் சொல்லுங்கள், உங்களுக்கான சரியான சேவையைக் கண்டுபிடித்துத் தருகிறேன்.",
    },
    "check": {
        # In Kannada the farmer is asked for two words ("yes, right" / "no, wrong"). In the voice test of
        # 5 December 2026 Chrome heard ಹೌದು and ಇಲ್ಲ said alone correctly 2 times in 4, and the two-word replies
        # were read correctly as a yes or a no 12 times in 12 (docs/karnataka_test.md).
        "en": "I understood this: {question}. Is that right? Say yes or no.",
        "kn": "ನನಗೆ ಅರ್ಥವಾದದ್ದು: {question}. ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.",
        "hi": "मैंने यह समझा: {question}। क्या यह सही है? हाँ या नहीं बोलिए।",
        "ta": "நான் புரிந்துகொண்டது: {question}. இது சரியா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "check_no": {
        "en": "Thank you for telling me. Please say your question again, with the name of the crop and the district.",
        "kn": "ತಿಳಿಸಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಬೆಳೆ ಮತ್ತು ಜಿಲ್ಲೆಯ ಹೆಸರಿನೊಂದಿಗೆ ಮತ್ತೆ ಹೇಳಿ.",
        "hi": "बताने के लिए धन्यवाद। कृपया अपना सवाल फसल और ज़िले के नाम के साथ दोबारा बोलिए।",
        "ta": "சொன்னதற்கு நன்றி. தயவுசெய்து உங்கள் கேள்வியைப் பயிர் மற்றும் மாவட்டத்தின் பெயருடன் மீண்டும் "
              "சொல்லுங்கள்.",
    },
    "q_weather_week": {
        "en": "you want the rain forecast for {district} district for the coming days",
        "kn": "ನಿಮಗೆ {district} ಜಿಲ್ಲೆಯ ಮುಂದಿನ ದಿನಗಳ ಮಳೆ ಮುನ್ಸೂಚನೆ ಬೇಕು",
        "hi": "आपको {district} ज़िले के आने वाले दिनों का बारिश का पूर्वानुमान चाहिए",
        "ta": "உங்களுக்கு {district} மாவட்டத்தின் வரும் நாட்களுக்கான மழை முன்னறிவிப்பு வேண்டும்",
    },
    "q_weather_tomorrow": {
        "en": "you want tomorrow's rain forecast for {district} district",
        "kn": "ನಿಮಗೆ {district} ಜಿಲ್ಲೆಯ ನಾಳೆಯ ಮಳೆ ಮುನ್ಸೂಚನೆ ಬೇಕು",
        "hi": "आपको {district} ज़िले का कल का बारिश का पूर्वानुमान चाहिए",
        "ta": "உங்களுக்கு {district} மாவட்டத்தின் நாளைய மழை முன்னறிவிப்பு வேண்டும்",
    },
    "q_price": {
        "en": "you want the mandi price of {crop} in {district} district",
        "kn": "ನಿಮಗೆ {district} ಜಿಲ್ಲೆಯಲ್ಲಿ {crop} ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಬೇಕು",
        "hi": "आपको {district} ज़िले में {crop} का मंडी भाव चाहिए",
        "ta": "உங்களுக்கு {district} மாவட்டத்தில் {crop} சந்தை விலை வேண்டும்",
    },
    "q_pest_crop": {
        "en": "your {crop} crop has a pest or disease problem",
        "kn": "ನಿಮ್ಮ {crop} ಬೆಳೆಗೆ ಕೀಟ ಅಥವಾ ರೋಗದ ಸಮಸ್ಯೆ ಇದೆ",
        "hi": "आपकी {crop} की फसल में कीट या रोग की समस्या है",
        "ta": "உங்கள் {crop} பயிரில் பூச்சி அல்லது நோய் பிரச்சனை உள்ளது",
    },
    "q_pest": {
        "en": "your crop has a pest or disease problem",
        "kn": "ನಿಮ್ಮ ಬೆಳೆಗೆ ಕೀಟ ಅಥವಾ ರೋಗದ ಸಮಸ್ಯೆ ಇದೆ",
        "hi": "आपकी फसल में कीट या रोग की समस्या है",
        "ta": "உங்கள் பயிரில் பூச்சி அல்லது நோய் பிரச்சனை உள்ளது",
    },
    "q_insurance": {
        "en": "your question is about crop insurance",
        "kn": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಬೆಳೆ ವಿಮೆ ಬಗ್ಗೆ ಇದೆ",
        "hi": "आपका सवाल फसल बीमा के बारे में है",
        "ta": "உங்கள் கேள்வி பயிர் காப்பீடு பற்றியது",
    },
    "q_pmkisan": {
        "en": "your question is about PM-KISAN payments",
        "kn": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಪಿಎಂ ಕಿಸಾನ್ ಹಣದ ಬಗ್ಗೆ ಇದೆ",
        "hi": "आपका सवाल पीएम किसान की किस्त के बारे में है",
        "ta": "உங்கள் கேள்வி பிஎம் கிசான் தொகை பற்றியது",
    },
    "q_helpline": {
        "en": "you want the farmer helpline number",
        "kn": "ನಿಮಗೆ ರೈತ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆ ಬೇಕು",
        "hi": "आपको किसान हेल्पलाइन का नंबर चाहिए",
        "ta": "உங்களுக்கு விவசாயி உதவி எண் வேண்டும்",
    },
    "cannot_answer_topic": {
        "en": "I share only checked answers. For questions about {topic}, please call the farmer helpline on "
              "{number}. They will be glad to help.",
        "kn": "ನಾನು ಪರಿಶೀಲಿಸಿದ ಉತ್ತರಗಳನ್ನು ಮಾತ್ರ ಹೇಳುತ್ತೇನೆ. {topic} ಬಗ್ಗೆ ಇರುವ ಪ್ರಶ್ನೆಗಳಿಗೆ ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ "
              "{number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "यह ऐप सिर्फ़ जाँचे हुए जवाब देता है। {topic} के बारे में सवालों के लिए कृपया किसान हेल्पलाइन "
              "{number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "நான் சரிபார்க்கப்பட்ட பதில்களை மட்டுமே சொல்வேன். {topic} பற்றிய கேள்விகளுக்கு, தயவுசெய்து {number} "
              "என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "crop_not_known": {
        "en": "Please tell me the name of the crop once more. For example: {names}.",
        "kn": "ದಯವಿಟ್ಟು ಬೆಳೆಯ ಹೆಸರನ್ನು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: {names}.",
        "hi": "कृपया फसल का नाम एक बार फिर बोलिए। जैसे: {names}।",
        "ta": "தயவுசெய்து பயிரின் பெயரை மீண்டும் ஒருமுறை சொல்லுங்கள். எடுத்துக்காட்டாக: {names}.",
    },
    "district_not_known": {
        "en": "Please tell me the district once more, or tap it in the list.",
        "kn": "ದಯವಿಟ್ಟು ಜಿಲ್ಲೆಯ ಹೆಸರನ್ನು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಅಥವಾ ಪಟ್ಟಿಯಲ್ಲಿ ಅದನ್ನು ಒತ್ತಿ.",
        "hi": "कृपया ज़िले का नाम एक बार फिर बोलिए, या सूची में उसे दबाइए।",
        "ta": "தயவுசெய்து மாவட்டத்தின் பெயரை மீண்டும் ஒருமுறை சொல்லுங்கள், அல்லது பட்டியலில் அதைத் தொடுங்கள்.",
    },
    # ---- weather --------------------------------------------------------------------
    "weather_week": {
        "en": "{district}, next {days} days: rain is forecast on {rain_days} of them, about {mm} millimetres in total. "
              "The wettest day is {wet_day}.",
        "kn": "{district}: ಮುಂದಿನ {days} ದಿನಗಳಲ್ಲಿ {rain_days} ದಿನ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ, ಒಟ್ಟು ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್. "
              "ಹೆಚ್ಚು ಮಳೆ {wet_day} ರಂದು.",
        "hi": "{district}: अगले {days} दिनों में से {rain_days} दिन बारिश का पूर्वानुमान है, कुल लगभग {mm} मिलीमीटर। "
              "सबसे ज़्यादा बारिश {wet_day} को।",
        "ta": "{district}: அடுத்த {days} நாட்களில் {rain_days} நாள் மழை பெய்யும் என்று முன்னறிவிப்பு உள்ளது, மொத்தம் "
              "சுமார் {mm} மில்லிமீட்டர். அதிக மழை {wet_day} அன்று.",
    },
    "weather_dry": {
        "en": "{district}: no rain is forecast in the next {days} days.",
        "kn": "{district}: ಮುಂದಿನ {days} ದಿನಗಳಲ್ಲಿ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇಲ್ಲ.",
        "hi": "{district}: अगले {days} दिनों में बारिश का पूर्वानुमान नहीं है।",
        "ta": "{district}: அடுத்த {days} நாட்களில் மழை பெய்யும் என்ற முன்னறிவிப்பு இல்லை.",
    },
    "weather_tomorrow": {
        "en": "{district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. Chance of rain: {chance} percent.",
        "kn": "{district}, ನಾಳೆ, {date}: ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ. ಮಳೆಯ ಸಾಧ್ಯತೆ: ಶೇಕಡಾ {chance}.",
        "hi": "{district}, कल, {date}: लगभग {mm} मिलीमीटर बारिश का पूर्वानुमान है। बारिश की संभावना: {chance} प्रतिशत।",
        "ta": "{district}, நாளை, {date}: சுமார் {mm} மில்லிமீட்டர் மழை பெய்யும் என்று முன்னறிவிப்பு உள்ளது. மழைக்கான "
              "வாய்ப்பு: {chance} சதவீதம்.",
    },
    "weather_unavailable": {
        "en": "The weather forecast is not available just now. Please ask again in a little while.",
        "kn": "ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಕೇಳಿ.",
        "hi": "मौसम का पूर्वानुमान अभी उपलब्ध नहीं है। कृपया थोड़ी देर बाद दोबारा पूछिए।",
        "ta": "வானிலை முன்னறிவிப்பு இப்போது கிடைக்கவில்லை. தயவுசெய்து சிறிது நேரம் கழித்து மீண்டும் கேளுங்கள்.",
    },
    "weather_tomorrow_no_chance": {
        "en": "{district}, tomorrow, {date}: about {mm} millimetres of rain is forecast.",
        "kn": "{district}, ನಾಳೆ, {date}: ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ.",
        "hi": "{district}, कल, {date}: लगभग {mm} मिलीमीटर बारिश का पूर्वानुमान है।",
        "ta": "{district}, நாளை, {date}: சுமார் {mm} மில்லிமீட்டர் மழை பெய்யும் என்று முன்னறிவிப்பு உள்ளது.",
    },
    "weather_source": {
        "en": "Open-Meteo forecast",
        "kn": "ಓಪನ್-ಮೀಟಿಯೊ ಮುನ್ಸೂಚನೆ",
        "hi": "ओपन-मीटियो पूर्वानुमान",
        "ta": "ஓபன்-மீட்டியோ முன்னறிவிப்பு",
    },
    # ---- pest and disease -----------------------------------------------------------
    "pest_advice": {
        "en": "This is a pest or disease question. Please do not spray anything yet. Show a plant to your Raitha "
              "Samparka Kendra or agriculture office today. They will tell you the right medicine and dose.",
        "kn": "ಇದು ಕೀಟ ಅಥವಾ ರೋಗದ ಪ್ರಶ್ನೆ. ದಯವಿಟ್ಟು ಈಗ ಏನನ್ನೂ ಸಿಂಪಡಿಸಬೇಡಿ. ಇಂದೇ ಒಂದು ಗಿಡವನ್ನು ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ "
              "ಕೇಂದ್ರ ಅಥವಾ ಕೃಷಿ ಕಚೇರಿಯಲ್ಲಿ ತೋರಿಸಿ. ಸರಿಯಾದ ಔಷಧಿ ಮತ್ತು ಪ್ರಮಾಣವನ್ನು ಅವರು ಹೇಳುತ್ತಾರೆ.",
        "hi": "यह कीट या रोग का सवाल है। कृपया अभी कुछ भी न छिड़किए। आज ही एक पौधा अपने रैता संपर्क केंद्र या कृषि "
              "कार्यालय में दिखाइए। सही दवा और मात्रा वही बताएँगे।",
        "ta": "இது பூச்சி அல்லது நோய் பற்றிய கேள்வி. தயவுசெய்து இப்போது எதையும் தெளிக்க வேண்டாம். இன்றே ஒரு செடியை "
              "உங்கள் ரைத சம்பர்க கேந்திரா அல்லது வேளாண்மை அலுவலகத்தில் காட்டுங்கள். சரியான மருந்தையும் அளவையும் "
              "அவர்கள் சொல்வார்கள்.",
    },
    "pest_no_dose": {
        "en": "For your safety, please take the medicine name and dose only from them.",
        "kn": "ನಿಮ್ಮ ಸುರಕ್ಷತೆಗಾಗಿ, ದಯವಿಟ್ಟು ಔಷಧಿಯ ಹೆಸರು ಮತ್ತು ಪ್ರಮಾಣವನ್ನು ಅವರಿಂದ ಮಾತ್ರ ಪಡೆಯಿರಿ.",
        "hi": "आपकी सुरक्षा के लिए, कृपया दवा का नाम और मात्रा सिर्फ़ उन्हीं से लीजिए।",
        "ta": "உங்கள் பாதுகாப்புக்காக, தயவுசெய்து மருந்தின் பெயரையும் அளவையும் அவர்களிடமிருந்து மட்டுமே பெறுங்கள்.",
    },
    "pest_source": {
        "en": "fixed safety advice in this app, not a diagnosis",
        "kn": "ಈ ಆ್ಯಪ್‌ನಲ್ಲಿರುವ ಸ್ಥಿರ ಸುರಕ್ಷತಾ ಸಲಹೆ, ಇದು ರೋಗನಿರ್ಣಯ ಅಲ್ಲ",
        "hi": "इस ऐप में लिखी तय सुरक्षा सलाह, यह रोग की जाँच नहीं है",
        "ta": "இந்த ஆப்பில் உள்ள நிலையான பாதுகாப்பு அறிவுரை, இது நோய் கண்டறிதல் அல்ல",
    },
    # ---- crop insurance ---------------------------------------------------------------
    "insurance_context": {
        "en": "Your last question was about crop damage, so I take this as a claim for that damage.",
        "kn": "ನಿಮ್ಮ ಹಿಂದಿನ ಪ್ರಶ್ನೆ ಬೆಳೆ ಹಾನಿಯ ಬಗ್ಗೆ ಇತ್ತು, ಹಾಗಾಗಿ ಇದನ್ನು ಆ ಹಾನಿಯ ಕ್ಲೈಮ್ ಎಂದು ತೆಗೆದುಕೊಳ್ಳುತ್ತೇನೆ.",
        "hi": "आपका पिछला सवाल फसल के नुकसान के बारे में था, इसलिए इसे उसी नुकसान का क्लेम माना जा रहा है।",
        "ta": "உங்கள் முந்தைய கேள்வி பயிர் சேதம் பற்றியது, அதனால் இதை அந்தச் சேதத்திற்கான கிளைம் என்று "
              "எடுத்துக்கொள்கிறேன்.",
    },
    "insurance_advice": {
        "en": "Crop insurance claims go through your bank or agriculture office. Please report the loss to them as "
              "soon as you can, and they will help you with the claim.",
        "kn": "ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಥವಾ ಕೃಷಿ ಕಚೇರಿಯ ಮೂಲಕ ಆಗುತ್ತದೆ. ದಯವಿಟ್ಟು ನಷ್ಟವನ್ನು ಆದಷ್ಟು ಬೇಗ ಅವರಿಗೆ "
              "ತಿಳಿಸಿ, ಕ್ಲೈಮ್ ಮಾಡಲು ಅವರು ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "फसल बीमा का क्लेम आपके बैंक या कृषि कार्यालय के ज़रिए होता है। कृपया नुकसान की जानकारी उन्हें जल्द "
              "से जल्द दीजिए, वे क्लेम में आपकी मदद करेंगे।",
        "ta": "பயிர் காப்பீட்டு கிளைம் உங்கள் வங்கி அல்லது வேளாண்மை அலுவலகம் மூலம் நடக்கிறது. தயவுசெய்து இழப்பை "
              "முடிந்தவரை விரைவில் அவர்களிடம் தெரிவியுங்கள், கிளைம் செய்ய அவர்கள் உதவுவார்கள்.",
    },
    # ---- PM-KISAN ---------------------------------------------------------------------
    "pmkisan_advice": {
        "en": "You can check your PM-KISAN payment status on the PM-KISAN portal with your registered mobile "
              "number, or ask at your Raitha Samparka Kendra. They will be glad to help.",
        "kn": "ನಿಮ್ಮ ಪಿಎಂ ಕಿಸಾನ್ ಹಣದ ಸ್ಥಿತಿಯನ್ನು ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯಿಂದ ಪಿಎಂ ಕಿಸಾನ್ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನೋಡಬಹುದು, "
              "ಅಥವಾ ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರದಲ್ಲಿ ಕೇಳಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "पीएम किसान के पैसे की स्थिति आप अपने रजिस्टर्ड मोबाइल नंबर से पीएम किसान पोर्टल पर देख सकते हैं, या "
              "अपने रैता संपर्क केंद्र में पूछिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "உங்கள் பிஎம் கிசான் பணத்தின் நிலையைப் பதிவு செய்த மொபைல் எண்ணைக் கொண்டு பிஎம் கிசான் போர்ட்டலில் "
              "பார்க்கலாம், அல்லது உங்கள் ரைத சம்பர்க கேந்திராவில் கேளுங்கள். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "directory_source": {
        "en": "service directory in this app, not live data",
        "kn": "ಈ ಆ್ಯಪ್‌ನಲ್ಲಿರುವ ಸೇವಾ ಪಟ್ಟಿ, ಇದು ಲೈವ್ ಮಾಹಿತಿ ಅಲ್ಲ",
        "hi": "इस ऐप में लिखी सेवा सूची, यह लाइव जानकारी नहीं है",
        "ta": "இந்த ஆப்பில் உள்ள சேவைப் பட்டியல், இது நேரடித் தகவல் அல்ல",
    },
    # ---- helpline ---------------------------------------------------------------------
    "helpline_advice": {
        "en": "The Kisan Call Centre is a free helpline for farmers. The number is {number}.",
        "kn": "ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ ರೈತರಿಗಾಗಿ ಇರುವ ಉಚಿತ ಸಹಾಯವಾಣಿ. ಸಂಖ್ಯೆ {number}.",
        "hi": "किसान कॉल सेंटर किसानों के लिए मुफ़्त हेल्पलाइन है। नंबर है {number}।",
        "ta": "கிசான் கால் சென்டர் விவசாயிகளுக்கான இலவச உதவி எண். எண்: {number}.",
    },
    # ---- mandi price ------------------------------------------------------------------
    "price_found": {
        "en": "{crop} in {market} market: {price} rupees per quintal, reported on {date}.",
        "kn": "{market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop}: ಕ್ವಿಂಟಾಲ್‌ಗೆ {price} ರೂಪಾಯಿ, ವರದಿಯಾದ ದಿನಾಂಕ {date}.",
        "hi": "{market} मंडी में {crop}: {price} रुपये प्रति क्विंटल, {date} का भाव।",
        "ta": "{market} சந்தையில் {crop}: ஒரு குவிண்டாலுக்கு {price} ரூபாய், {date} அன்று பதிவான விலை.",
    },
    "price_old": {
        "en": "The latest {crop} price for {market} market is {price} rupees per quintal, from {date}.",
        "kn": "{market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop} ಗೆ ಇತ್ತೀಚಿನ ಬೆಲೆ ಕ್ವಿಂಟಾಲ್‌ಗೆ {price} ರೂಪಾಯಿ, ದಿನಾಂಕ {date}.",
        "hi": "{market} मंडी में {crop} का सबसे नया भाव {price} रुपये प्रति क्विंटल है, {date} का।",
        "ta": "{market} சந்தையில் {crop}: சமீபத்திய விலை ஒரு குவிண்டாலுக்கு {price} ரூபாய், {date} அன்று பதிவானது.",
    },
    "price_none": {
        "en": "There is no price report for this crop and market yet. For today's rate, please ask at your APMC "
              "market or call the farmer helpline on {number}. They will be glad to help.",
        "kn": "ಈ ಬೆಳೆ ಮತ್ತು ಮಾರುಕಟ್ಟೆಗೆ ಬೆಲೆಯ ವರದಿ ಇನ್ನೂ ಬಂದಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ "
              "ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "इस फसल और मंडी के भाव की रिपोर्ट अभी तक नहीं आई है। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में "
              "पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "இந்தப் பயிருக்கும் சந்தைக்கும் விலை அறிக்கை இன்னும் வரவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் "
              "ஏபிஎம்சி சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் "
              "மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "price_no_file": {
        "en": "Prices are not loaded in this prototype yet. For today's rate, please ask at your APMC market or "
              "call the farmer helpline on {number}. They will be glad to help.",
        "kn": "ಈ ಮಾದರಿಯಲ್ಲಿ ಬೆಲೆಗಳನ್ನು ಇನ್ನೂ ಸೇರಿಸಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, "
              "ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "इस प्रोटोटाइप में अभी भाव नहीं जोड़े गए हैं। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में पूछिए, या "
              "किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "இந்த முன்மாதிரியில் விலைகள் இன்னும் சேர்க்கப்படவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் ஏபிஎம்சி "
              "சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் "
              "உதவுவார்கள்.",
    },
    "mandi_one": {
        "en": "{crop} at {market} in {district} district on {date}: the usual price was {modal} rupees a quintal. "
              "Lowest {low}, highest {high}.",
        "kn": "{date} ರಂದು {district} ಜಿಲ್ಲೆಯ {market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop}: ಸಾಮಾನ್ಯ ಬೆಲೆ ಕ್ವಿಂಟಾಲ್‌ಗೆ {modal} ರೂಪಾಯಿ. "
              "ಕನಿಷ್ಠ {low}, ಗರಿಷ್ಠ {high}.",
        "hi": "{date} को {district} ज़िले की {market} मंडी में {crop}: आम भाव {modal} रुपये प्रति क्विंटल रहा। "
              "सबसे कम {low}, सबसे ज़्यादा {high}।",
        "ta": "{date} அன்று {district} மாவட்டத்தின் {market} சந்தையில் {crop}: வழக்கமான விலை ஒரு குவிண்டாலுக்கு "
              "{modal} ரூபாய். குறைந்தது {low}, அதிகபட்சம் {high}.",
    },
    "mandi_many": {
        "en": "{count} price reports for {crop} in {district} district on {date}. The usual price ran from "
              "{from_price} rupees a quintal at {from_market} to {to_price} rupees at {to_market}. Prices differ by "
              "variety and market. The list is on the screen.",
        "kn": "{date} ರಂದು {district} ಜಿಲ್ಲೆಯಲ್ಲಿ {crop} ಗೆ {count} ಬೆಲೆ ವರದಿಗಳಿವೆ. ಸಾಮಾನ್ಯ ಬೆಲೆ {from_market} ನಲ್ಲಿ "
              "ಕ್ವಿಂಟಾಲ್‌ಗೆ {from_price} ರೂಪಾಯಿಯಿಂದ {to_market} ನಲ್ಲಿ {to_price} ರೂಪಾಯಿವರೆಗೆ ಇತ್ತು. ತಳಿ ಮತ್ತು ಮಾರುಕಟ್ಟೆಗೆ "
              "ತಕ್ಕಂತೆ ಬೆಲೆ ಬೇರೆ ಬೇರೆ. ಪಟ್ಟಿ ಪರದೆಯ ಮೇಲಿದೆ.",
        "hi": "{date} को {district} ज़िले में {crop} के {count} भाव दर्ज हैं। आम भाव {from_market} में {from_price} "
              "रुपये प्रति क्विंटल से {to_market} में {to_price} रुपये तक रहा। किस्म और मंडी के हिसाब से भाव अलग हैं। "
              "सूची स्क्रीन पर है।",
        "ta": "{date} அன்று {district} மாவட்டத்தில் {crop} க்கு {count} விலைப் பதிவுகள் உள்ளன. வழக்கமான விலை "
              "{from_market} சந்தையில் ஒரு குவிண்டாலுக்கு {from_price} ரூபாய் முதல் {to_market} சந்தையில் {to_price} "
              "ரூபாய் வரை இருந்தது. ரகத்தையும் சந்தையையும் பொறுத்து விலை மாறும். பட்டியல் திரையில் உள்ளது.",
    },
    "mandi_yesterday": {
        "en": "This is yesterday's price.",
        "kn": "ಇದು ನಿನ್ನೆಯ ಬೆಲೆ.",
        "hi": "यह कल का भाव है।",
        "ta": "இது நேற்றைய விலை.",
    },
    "mandi_days_old": {
        "en": "This price was reported {days} days ago.",
        "kn": "ಈ ಬೆಲೆ {days} ದಿನಗಳ ಹಿಂದೆ ವರದಿಯಾಗಿದೆ.",
        "hi": "यह भाव {days} दिन पहले दर्ज हुआ था।",
        "ta": "இந்த விலை {days} நாட்களுக்கு முன்பு பதிவானது.",
    },
    "mandi_source": {
        "en": "AGMARKNET through data.gov.in, prices reported for {date}",
        "kn": "ಅಗ್‌ಮಾರ್ಕ್‌ನೆಟ್ (data.gov.in ಮೂಲಕ), {date} ರ ಬೆಲೆ ವರದಿ",
        "hi": "एगमार्कनेट (data.gov.in के ज़रिए), {date} के दर्ज भाव",
        "ta": "அக்மார்க்நெட் (data.gov.in வழியாக), {date} அன்று பதிவான விலை",
    },
    "price_source": {
        "en": "price file supplied by the app owner, row dated {date}",
        "kn": "ಆ್ಯಪ್ ಮಾಲೀಕರು ನೀಡಿದ ಬೆಲೆ ಕಡತ, ದಿನಾಂಕ {date}",
        "hi": "ऐप के मालिक की दी हुई भाव फ़ाइल, {date} की पंक्ति",
        "ta": "ஆப் உரிமையாளர் கொடுத்த விலைக் கோப்பு, {date} தேதியிட்ட வரி",
    },
    # ---- the source line under every answer ---------------------------------------------
    "source_line": {
        "en": "Source: {source}, {time}",
        "kn": "ಮೂಲ: {source}, {time}",
        "hi": "स्रोत: {source}, {time}",
        "ta": "மூலம்: {source}, {time}",
    },
    "source_spoken": {
        "en": "Source: {source}.",
        "kn": "ಮೂಲ: {source}.",
        "hi": "स्रोत: {source}।",
        "ta": "மூலம்: {source}.",
    },
    "no_source": {
        "en": "no checked source for this yet",
        "kn": "ಇದಕ್ಕೆ ಪರಿಶೀಲಿಸಿದ ಮೂಲ ಇನ್ನೂ ಇಲ್ಲ",
        "hi": "इसके लिए अभी कोई जाँचा हुआ स्रोत नहीं है",
        "ta": "இதற்குச் சரிபார்க்கப்பட்ட மூலம் இன்னும் இல்லை",
    },
    # ---- sellers nearby (krishi_voice/nearby.py). Written 8 December 2026; not yet checked by speakers --------
    "sell_name": {"en": "Selling nearby", "kn": "ಹತ್ತಿರದಲ್ಲಿ ಮಾರಾಟ", "hi": "पास में बिक्री", "ta": "அருகில் விற்பனை"},
    "sell_price_kg": {"en": "{n} rupees a kilo", "kn": "ಕೆಜಿಗೆ {n} ರೂಪಾಯಿ", "hi": "{n} रुपये प्रति किलो",
                      "ta": "கிலோ {n} ரூபாய்"},
    "sell_price_dozen": {"en": "{n} rupees a dozen", "kn": "ಡಜನ್‌ಗೆ {n} ರೂಪಾಯಿ", "hi": "{n} रुपये प्रति दर्जन",
                         "ta": "டஜன் {n} ரூபாய்"},
    "sell_price_each": {"en": "{n} rupees each", "kn": "ಒಂದಕ್ಕೆ {n} ರೂಪಾಯಿ", "hi": "एक का {n} रुपये",
                        "ta": "ஒன்று {n} ரூபாய்"},
    "sell_price_plain": {"en": "{n} rupees", "kn": "{n} ರೂಪಾಯಿ", "hi": "{n} रुपये", "ta": "{n} ரூபாய்"},
    # An amount: how much a buyer asks for, or how much a seller says there is.
    "amount_kg": {"en": "{n} kg", "kn": "{n} ಕೆಜಿ", "hi": "{n} किलो", "ta": "{n} கிலோ"},
    "amount_dozen": {"en": "{n} dozen", "kn": "{n} ಡಜನ್", "hi": "{n} दर्जन", "ta": "{n} டஜன்"},
    # The price with how much there is, when the seller said both ("20 kilos, 30 rupees a kilo").
    "sell_with_stock": {"en": "{price}, {amount} in all", "kn": "{price}, ಒಟ್ಟು {amount}",
                        "hi": "{price}, कुल {amount}", "ta": "{price}, மொத்தம் {amount}"},
    # Said when no price was given, and also when the price could not be read as one number (2 kilos for 50).
    "sell_price_none": {"en": "without a price", "kn": "ಬೆಲೆ ಇಲ್ಲದೆ", "hi": "बिना दाम के", "ta": "விலை இல்லாமல்"},
    # The seller is asked before anything is shown, whether the words were spoken or typed: a listing shows
    # where the seller is.
    "sell_check": {
        "en": "I understood this: you are selling {item}, {price}. Shall I show this to buyers nearby, with the "
              "place where you are now, until {time}? Say yes or no.",
        "kn": "ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನೀವು {item} ಮಾರುತ್ತಿದ್ದೀರಿ, {price}. ಇದನ್ನು, ನೀವು ಈಗ ಇರುವ ಜಾಗದ ಜೊತೆ, ಹತ್ತಿರದ "
              "ಖರೀದಿದಾರರಿಗೆ {time} ವರೆಗೆ ತೋರಿಸಲೇ? ತೋರಿಸಬೇಕಾದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ಬೇಡವಾದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.",
        "hi": "मैंने यह समझा: आपके पास बेचने के लिए {item} है, {price}। क्या इसे, आपकी अभी की जगह के साथ, पास के "
              "खरीदारों को {time} तक दिखाया जाए? हाँ या नहीं बोलिए।",
        "ta": "நான் புரிந்துகொண்டது: நீங்கள் {item} விற்கிறீர்கள், {price}. இதை, நீங்கள் இப்போது இருக்கும் இடத்துடன், "
              "அருகிலுள்ள வாங்குபவர்களுக்கு {time} வரை காட்டட்டுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "sell_yes_or_no": {
        "en": "Please say yes or no.",
        "kn": "ದಯವಿಟ್ಟು ಹೌದು ಸರಿ ಅಥವಾ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.",
        "hi": "कृपया हाँ या नहीं बोलिए।",
        "ta": "தயவுசெய்து ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "sell_no_place": {
        "en": "To show you to buyers nearby, the app needs your location. Please allow location on this phone, then "
              "say yes again.",
        "kn": "ಹತ್ತಿರದ ಖರೀದಿದಾರರಿಗೆ ನಿಮ್ಮನ್ನು ತೋರಿಸಲು ನಿಮ್ಮ ಲೊಕೇಶನ್ ಬೇಕು. ದಯವಿಟ್ಟು ಈ ಫೋನ್‌ನಲ್ಲಿ ಲೊಕೇಶನ್‌ಗೆ ಅನುಮತಿ "
              "ಕೊಡಿ, ನಂತರ ಮತ್ತೆ ಹೌದು ಸರಿ ಎನ್ನಿ.",
        "hi": "पास के खरीदारों को आपको दिखाने के लिए आपकी लोकेशन चाहिए। कृपया इस फ़ोन में लोकेशन की अनुमति दीजिए, "
              "फिर दोबारा हाँ बोलिए।",
        "ta": "அருகிலுள்ள வாங்குபவர்களுக்கு உங்களைக் காட்ட உங்கள் இருப்பிடம் தேவை. தயவுசெய்து இந்த ஃபோனில் இருப்பிட "
              "அனுமதி கொடுங்கள், பிறகு மீண்டும் ஆம் என்று சொல்லுங்கள்.",
    },
    "sell_listed": {
        "en": "Done. Buyers within {km} km can now see this: {item}, {price}, at the place where you are, until "
              "{time}.",
        "kn": "ಆಯಿತು. {km} ಕಿ.ಮೀ ಒಳಗಿನ ಖರೀದಿದಾರರು ಈಗ ಇದನ್ನು ನೋಡಬಹುದು: {item}, {price}, ನೀವು ಇರುವ ಜಾಗ, {time} ವರೆಗೆ.",
        "hi": "हो गया। {km} किमी के भीतर के खरीदार अब यह देख सकते हैं: {item}, {price}, आपकी जगह, {time} तक।",
        "ta": "ஆயிற்று. {km} கி.மீ.க்குள் உள்ள வாங்குபவர்கள் இப்போது இதைப் பார்க்கலாம்: {item}, {price}, நீங்கள் "
              "இருக்கும் இடம், {time} வரை.",
    },
    "sell_after": {
        "en": "To change it, say it again. To stop, press Stop showing me.",
        "kn": "ಬದಲಾಯಿಸಲು ಮತ್ತೆ ಹೇಳಿ. ನಿಲ್ಲಿಸಲು ನನ್ನನ್ನು ತೋರಿಸಬೇಡಿ ಒತ್ತಿ.",
        "hi": "बदलने के लिए दोबारा बोलिए। रोकने के लिए मुझे दिखाना बंद करें दबाइए।",
        "ta": "மாற்ற மீண்டும் சொல்லுங்கள். நிறுத்த என்னைக் காட்ட வேண்டாம் என்பதை அழுத்துங்கள்.",
    },
    "sell_stop": {"en": "Stop showing me", "kn": "ನನ್ನನ್ನು ತೋರಿಸಬೇಡಿ", "hi": "मुझे दिखाना बंद करें",
                  "ta": "என்னைக் காட்ட வேண்டாம்"},
    "sell_stopped": {
        "en": "You are no longer shown to buyers.",
        "kn": "ನಿಮ್ಮನ್ನು ಇನ್ನು ಖರೀದಿದಾರರಿಗೆ ತೋರಿಸುವುದಿಲ್ಲ.",
        "hi": "अब आप खरीदारों को नहीं दिखेंगे।",
        "ta": "இனி நீங்கள் வாங்குபவர்களுக்குக் காட்டப்பட மாட்டீர்கள்.",
    },
    "sell_nothing_to_stop": {
        "en": "Nothing of yours is being shown to buyers.",
        "kn": "ನಿಮ್ಮದು ಯಾವುದನ್ನೂ ಖರೀದಿದಾರರಿಗೆ ತೋರಿಸುತ್ತಿಲ್ಲ.",
        "hi": "आपका कुछ भी खरीदारों को नहीं दिखाया जा रहा है।",
        "ta": "உங்களுடைய எதுவும் வாங்குபவர்களுக்குக் காட்டப்படவில்லை.",
    },
    "sell_dropped": {
        "en": "All right. Nothing was shown to anyone. Say it again when you are ready.",
        "kn": "ಸರಿ. ಯಾರಿಗೂ ಏನೂ ತೋರಿಸಿಲ್ಲ. ಸಿದ್ಧವಾದಾಗ ಮತ್ತೆ ಹೇಳಿ.",
        "hi": "ठीक है। किसी को कुछ नहीं दिखाया गया। तैयार होने पर दोबारा बोलिए।",
        "ta": "சரி. யாருக்கும் எதுவும் காட்டப்படவில்லை. தயாரானதும் மீண்டும் சொல்லுங்கள்.",
    },
    "sell_what": {
        "en": "Please tell me what you are selling, in one sentence. For example: I am selling pineapple, 40 rupees "
              "each.",
        "kn": "ದಯವಿಟ್ಟು ನೀವು ಏನು ಮಾರುತ್ತಿದ್ದೀರಿ ಎಂದು ಒಂದೇ ವಾಕ್ಯದಲ್ಲಿ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, "
              "ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ.",
        "hi": "कृपया एक वाक्य में बताइए कि आप क्या बेच रहे हैं। जैसे: हम अनानास बेच रहे हैं, एक का 40 रुपये।",
        "ta": "தயவுசெய்து நீங்கள் என்ன விற்கிறீர்கள் என்று ஒரே வாக்கியத்தில் சொல்லுங்கள். உதாரணமாக: நான் அன்னாசி "
              "விற்கிறேன், ஒன்று 40 ரூபாய்.",
    },
    "sell_one_item": {
        "en": "One at a time, please. Say one item and its price.",
        "kn": "ದಯವಿಟ್ಟು ಒಂದೊಂದಾಗಿ ಹೇಳಿ. ಒಂದು ವಸ್ತು ಮತ್ತು ಅದರ ಬೆಲೆ ಹೇಳಿ.",
        "hi": "कृपया एक-एक करके बोलिए। एक चीज़ और उसका दाम बताइए।",
        "ta": "தயவுசெய்து ஒவ்வொன்றாகச் சொல்லுங்கள். ஒரு பொருளையும் அதன் விலையையும் சொல்லுங்கள்.",
    },
    "sell_source": {
        "en": "your own words, said back to you and confirmed by you. The app has not checked the produce or the "
              "price",
        "kn": "ನಿಮ್ಮದೇ ಮಾತು, ನಿಮಗೆ ಮತ್ತೆ ಹೇಳಿ ನೀವು ಒಪ್ಪಿದ್ದು. ಆ್ಯಪ್ ಉತ್ಪನ್ನ ಅಥವಾ ಬೆಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿಲ್ಲ",
        "hi": "आपके अपने शब्द, दोहराकर आपसे पुष्टि किए हुए। ऐप ने उपज या दाम की जाँच नहीं की है",
        "ta": "உங்கள் சொந்த வார்த்தைகள், திரும்பச் சொல்லி நீங்கள் உறுதி செய்தவை. ஆப் பொருளையோ விலையையோ "
              "சரிபார்க்கவில்லை",
    },
    # What the seller can send to a group of buyers. It carries a map link to the place the seller agreed to show.
    "sell_share": {
        "en": "{item} for sale, {price}. The seller is here until {time}: {link}",
        "kn": "{item} ಮಾರಾಟಕ್ಕಿದೆ, {price}. ಮಾರುವವರು {time} ವರೆಗೆ ಇಲ್ಲಿ ಇರುತ್ತಾರೆ: {link}",
        "hi": "{item} बिक्री के लिए, {price}। बेचने वाले {time} तक यहाँ हैं: {link}",
        "ta": "{item} விற்பனைக்கு, {price}. விற்பவர் {time} வரை இங்கே இருக்கிறார்: {link}",
    },
    # ---- the buyer's page, /near ------------------------------------------------------------------------
    "near_m": {"en": "about {n} m", "kn": "ಸುಮಾರು {n} ಮೀಟರ್", "hi": "लगभग {n} मीटर", "ta": "சுமார் {n} மீட்டர்"},
    "near_km": {"en": "about {n} km", "kn": "ಸುಮಾರು {n} ಕಿ.ಮೀ", "hi": "लगभग {n} किमी", "ta": "சுமார் {n} கி.மீ"},
    "near_away": {"en": "{distance} from you", "kn": "ನಿಮ್ಮಿಂದ {distance}", "hi": "आपसे {distance}",
                  "ta": "உங்களிடமிருந்து {distance}"},
    "near_listed": {
        "en": "Said by the seller at {time}. Here until {until}.",
        "kn": "ಮಾರುವವರು {time} ಕ್ಕೆ ಹೇಳಿದ್ದು. {until} ವರೆಗೆ ಇಲ್ಲಿ.",
        "hi": "विक्रेता ने {time} बजे बताया। {until} तक यहाँ।",
        "ta": "விற்பவர் {time} மணிக்குச் சொன்னது. {until} வரை இங்கே.",
    },
    "near_lead": {
        "en": "Small businesses that said, in the last {hours} hours, that they are selling fresh fruits, vegetables "
              "or flowers within {km} km of you.",
        "kn": "ಕಳೆದ {hours} ಗಂಟೆಗಳಲ್ಲಿ, ನಿಮ್ಮಿಂದ {km} ಕಿ.ಮೀ ಒಳಗೆ ತಾಜಾ ಹಣ್ಣು, ತರಕಾರಿ ಅಥವಾ ಹೂವು ಮಾರುತ್ತಿದ್ದೇವೆ ಎಂದು ಹೇಳಿದ "
              "ಸಣ್ಣ ವ್ಯಾಪಾರಿಗಳು.",
        "hi": "पिछले {hours} घंटों में जिन छोटे व्यापारियों ने बताया कि वे आपसे {km} किमी के भीतर ताज़े फल, सब्ज़ी या "
              "फूल बेच रहे हैं।",
        "ta": "கடந்த {hours} மணி நேரத்தில், உங்களிடமிருந்து {km} கி.மீ.க்குள் புதிய பழம், காய்கறி அல்லது பூ விற்பதாகச் "
              "சொன்ன சிறு வியாபாரிகள்.",
    },
    "near_none": {
        "en": "No seller has listed anything within {km} km of you in the last {hours} hours.",
        "kn": "ಕಳೆದ {hours} ಗಂಟೆಗಳಲ್ಲಿ ನಿಮ್ಮಿಂದ {km} ಕಿ.ಮೀ ಒಳಗೆ ಯಾರೂ ಏನನ್ನೂ ಪಟ್ಟಿ ಮಾಡಿಲ್ಲ.",
        "hi": "पिछले {hours} घंटों में आपसे {km} किमी के भीतर किसी ने कुछ नहीं बताया है।",
        "ta": "கடந்த {hours} மணி நேரத்தில் உங்களிடமிருந்து {km} கி.மீ.க்குள் யாரும் எதையும் பட்டியலிடவில்லை.",
    },
    "near_none_item": {
        "en": "No seller within {km} km of you has listed {item}.",
        "kn": "ನಿಮ್ಮಿಂದ {km} ಕಿ.ಮೀ ಒಳಗೆ ಯಾರೂ {item} ಪಟ್ಟಿ ಮಾಡಿಲ್ಲ.",
        "hi": "आपसे {km} किमी के भीतर किसी ने {item} नहीं बताया है।",
        "ta": "உங்களிடமிருந்து {km} கி.மீ.க்குள் யாரும் {item} பட்டியலிடவில்லை.",
    },
    "near_unknown": {
        "en": "That item is not on the list, so every seller near you is shown.",
        "kn": "ಆ ವಸ್ತು ಪಟ್ಟಿಯಲ್ಲಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಹತ್ತಿರದ ಎಲ್ಲರನ್ನೂ ತೋರಿಸಲಾಗಿದೆ.",
        "hi": "वह चीज़ सूची में नहीं है, इसलिए पास के सभी विक्रेता दिखाए गए हैं।",
        "ta": "அந்தப் பொருள் பட்டியலில் இல்லை, அதனால் அருகிலுள்ள எல்லோரும் காட்டப்படுகிறார்கள்.",
    },
    # ---- picking it up with a code: no names, no numbers (krishi_voice/nearby.py). Written 8 December 2026 ----
    "ask_code": {
        "en": "Your code is {code}. The seller hands the item to the person who says it.",
        "kn": "ನಿಮ್ಮ ಕೋಡ್ {code}. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಮಾರುವವರು ವಸ್ತುವನ್ನು ಕೊಡುತ್ತಾರೆ.",
        "hi": "आपका कोड {code} है। जो यह कोड बताएगा, विक्रेता उसी को सामान देंगे।",
        "ta": "உங்கள் குறியீடு {code}. இதைச் சொல்பவரிடம் விற்பவர் பொருளைக் கொடுப்பார்.",
    },
    # The note a buyer hands to someone sent to pick the item up. Whoever picks it up may refuse poor produce.
    "ask_note": {
        "en": "Pick up {item} from the seller at this place: {link} Say the code {code} to the seller. Look at it "
              "first. If it is not good, do not take it.",
        "kn": "ಈ ಜಾಗದಲ್ಲಿರುವ ಮಾರುವವರಿಂದ {item} ತೆಗೆದುಕೊಂಡು ಬನ್ನಿ: {link} ಮಾರುವವರಿಗೆ {code} ಕೋಡ್ ಹೇಳಿ. ಮೊದಲು ಅದನ್ನು "
              "ನೋಡಿ. ಚೆನ್ನಾಗಿಲ್ಲದಿದ್ದರೆ ತೆಗೆದುಕೊಳ್ಳಬೇಡಿ.",
        "hi": "इस जगह पर खड़े विक्रेता से {item} ले आइए: {link} विक्रेता को कोड {code} बताइए। पहले सामान देख लीजिए। "
              "अच्छा न हो तो मत लीजिए।",
        "ta": "இந்த இடத்தில் உள்ள விற்பவரிடமிருந்து {item} எடுத்து வாருங்கள்: {link} விற்பவரிடம் {code} "
              "என்ற குறியீட்டைச் சொல்லுங்கள். முதலில் பொருளைப் பாருங்கள். நன்றாக இல்லையென்றால் எடுக்க வேண்டாம்.",
    },
    # A buyer has asked. Nothing is kept, and no code is given, until the seller says yes.
    "ask_wait": {
        "en": "Asked: {item}, {amount}. Waiting for the seller to say yes.",
        "kn": "ಕೇಳಲಾಗಿದೆ: {item}, {amount}. ಮಾರುವವರು ಹೌದು ಎನ್ನುವವರೆಗೆ ಕಾಯುತ್ತಿದೆ.",
        "hi": "पूछा गया: {item}, {amount}। विक्रेता के हाँ कहने का इंतज़ार है।",
        "ta": "கேட்கப்பட்டது: {item}, {amount}. விற்பவர் ஆம் என்று சொல்லக் காத்திருக்கிறது.",
    },
    "ask_wait_plain": {
        "en": "Asked: {item}. Waiting for the seller to say yes.",
        "kn": "ಕೇಳಲಾಗಿದೆ: {item}. ಮಾರುವವರು ಹೌದು ಎನ್ನುವವರೆಗೆ ಕಾಯುತ್ತಿದೆ.",
        "hi": "पूछा गया: {item}। विक्रेता के हाँ कहने का इंतज़ार है।",
        "ta": "கேட்கப்பட்டது: {item}. விற்பவர் ஆம் என்று சொல்லக் காத்திருக்கிறது.",
    },
    "ask_declined": {
        "en": "The seller cannot keep {item} for you now. Nothing is booked.",
        "kn": "ಮಾರುವವರು ಈಗ {item} ಇಡಲು ಆಗುವುದಿಲ್ಲ ಎಂದಿದ್ದಾರೆ. ಏನೂ ಕಾಯ್ದಿರಿಸಿಲ್ಲ.",
        "hi": "विक्रेता अभी {item} नहीं रख सकते। कुछ भी बुक नहीं हुआ।",
        "ta": "விற்பவரால் இப்போது {item} வைத்திருக்க முடியாது. எதுவும் பதிவு செய்யப்படவில்லை.",
    },
    "ask_gone": {
        "en": "This seller is no longer listed, so the code no longer works.",
        "kn": "ಈ ಮಾರಾಟಗಾರರು ಈಗ ಪಟ್ಟಿಯಲ್ಲಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಕೋಡ್ ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ.",
        "hi": "यह विक्रेता अब सूची में नहीं है, इसलिए कोड अब काम नहीं करेगा।",
        "ta": "இந்த விற்பனையாளர் இப்போது பட்டியலில் இல்லை, அதனால் குறியீடு வேலை செய்யாது.",
    },
    "ask_done_taken": {
        "en": "Marked as picked up. The seller has been told.",
        "kn": "ತೆಗೆದುಕೊಂಡಿದೆ ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ. ಮಾರುವವರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ.",
        "hi": "ले लिया गया, यह दर्ज हो गया। विक्रेता को बता दिया गया है।",
        "ta": "எடுக்கப்பட்டதாகக் குறிக்கப்பட்டது. விற்பவருக்குத் தெரிவிக்கப்பட்டது.",
    },
    "ask_done_refused": {
        "en": "Marked as not taken because the quality was not good. The seller has been told.",
        "kn": "ಗುಣಮಟ್ಟ ಸರಿಯಿಲ್ಲದ ಕಾರಣ ತೆಗೆದುಕೊಂಡಿಲ್ಲ ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ. ಮಾರುವವರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ.",
        "hi": "गुणवत्ता ठीक न होने के कारण नहीं लिया गया, यह दर्ज हो गया। विक्रेता को बता दिया गया है।",
        "ta": "தரம் சரியில்லாததால் எடுக்கப்படவில்லை என்று குறிக்கப்பட்டது. விற்பவருக்குத் தெரிவிக்கப்பட்டது.",
    },
    "ask_done_cancelled": {
        "en": "The seller has been told that nobody is coming for this.",
        "kn": "ಇದಕ್ಕಾಗಿ ಯಾರೂ ಬರುತ್ತಿಲ್ಲ ಎಂದು ಮಾರುವವರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ.",
        "hi": "विक्रेता को बता दिया गया है कि इसके लिए कोई नहीं आ रहा है।",
        "ta": "இதற்காக யாரும் வரவில்லை என்று விற்பவருக்குத் தெரிவிக்கப்பட்டது.",
    },
    # What the seller hears and sees. The code is read digit by digit.
    # Read to the seller when a buyer asks. The seller answers by voice or by a tap; the code comes with the yes.
    "sell_ask_request": {
        "en": "A buyer asks for {item}, {amount}. Can you keep it? Say yes or no.",
        "kn": "ಒಬ್ಬ ಖರೀದಿದಾರರು {item}, {amount} ಕೇಳುತ್ತಿದ್ದಾರೆ. ಇಡಬಹುದೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ.",
        "hi": "एक खरीदार {item}, {amount} माँग रहे हैं। क्या आप रख सकते हैं? हाँ या नहीं कहिए।",
        "ta": "ஒரு வாங்குபவர் {item}, {amount} கேட்கிறார். வைத்திருக்க முடியுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "sell_ask_request_plain": {
        "en": "A buyer asks for {item}. Can you keep it? Say yes or no.",
        "kn": "ಒಬ್ಬ ಖರೀದಿದಾರರು {item} ಕೇಳುತ್ತಿದ್ದಾರೆ. ಇಡಬಹುದೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ.",
        "hi": "एक खरीदार {item} माँग रहे हैं। क्या आप रख सकते हैं? हाँ या नहीं कहिए।",
        "ta": "ஒரு வாங்குபவர் {item} கேட்கிறார். வைத்திருக்க முடியுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "sell_keep_yes": {
        "en": "Kept: {item}, {amount}. The code is {code}. Hand it over to the person who says this code.",
        "kn": "ಇಡಲಾಗಿದೆ: {item}, {amount}. ಕೋಡ್ {code}. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ.",
        "hi": "रख लिया: {item}, {amount}। कोड {code} है। जो यह कोड बताए, उसी को दीजिए।",
        "ta": "வைக்கப்பட்டது: {item}, {amount}. குறியீடு {code}. இந்தக் குறியீட்டைச் சொல்பவரிடம் கொடுங்கள்.",
    },
    "sell_keep_yes_plain": {
        "en": "Kept: {item}. The code is {code}. Hand it over to the person who says this code.",
        "kn": "ಇಡಲಾಗಿದೆ: {item}. ಕೋಡ್ {code}. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ.",
        "hi": "रख लिया: {item}। कोड {code} है। जो यह कोड बताए, उसी को दीजिए।",
        "ta": "வைக்கப்பட்டது: {item}. குறியீடு {code}. இந்தக் குறியீட்டைச் சொல்பவரிடம் கொடுங்கள்.",
    },
    "sell_keep_no": {
        "en": "All right. The buyer is told that you cannot keep {item}. No code was given.",
        "kn": "ಸರಿ. ನೀವು {item} ಇಡಲು ಆಗುವುದಿಲ್ಲ ಎಂದು ಖರೀದಿದಾರರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ. ಕೋಡ್ ಕೊಟ್ಟಿಲ್ಲ.",
        "hi": "ठीक है। खरीदार को बता दिया गया कि आप {item} नहीं रख सकते। कोई कोड नहीं दिया गया।",
        "ta": "சரி. உங்களால் {item} வைத்திருக்க முடியாது என்று வாங்குபவருக்குத் தெரிவிக்கப்பட்டது. குறியீடு தரப்படவில்லை.",
    },
    "sell_ask_declined": {
        "en": "You said no to a buyer who asked for {item}.",
        "kn": "{item} ಕೇಳಿದ ಒಬ್ಬ ಖರೀದಿದಾರರಿಗೆ ನೀವು ಇಲ್ಲ ಎಂದಿರಿ.",
        "hi": "{item} माँगने वाले एक खरीदार को आपने मना किया।",
        "ta": "{item} கேட்ட ஒரு வாங்குபவருக்கு நீங்கள் இல்லை என்றீர்கள்.",
    },
    "sell_ask_none": {
        "en": "No buyer is waiting for an answer now.",
        "kn": "ಈಗ ಯಾವ ಖರೀದಿದಾರರೂ ಉತ್ತರಕ್ಕಾಗಿ ಕಾಯುತ್ತಿಲ್ಲ.",
        "hi": "अभी कोई खरीदार जवाब का इंतज़ार नहीं कर रहा।",
        "ta": "இப்போது எந்த வாங்குபவரும் பதிலுக்காகக் காத்திருக்கவில்லை.",
    },
    "sell_ask_self": {
        "en": "A buyer is coming for {item}. The code is {code}.",
        "kn": "ಒಬ್ಬ ಖರೀದಿದಾರರು {item} ಗಾಗಿ ಬರುತ್ತಿದ್ದಾರೆ. ಕೋಡ್ {code}.",
        "hi": "एक खरीदार {item} लेने आ रहे हैं। कोड {code} है।",
        "ta": "ஒரு வாங்குபவர் {item} வாங்க வருகிறார். குறியீடு {code}.",
    },
    "sell_ask_sent": {
        "en": "A buyer is sending someone to pick up {item}. Give it to the person who says the code {code}.",
        "kn": "ಒಬ್ಬ ಖರೀದಿದಾರರು {item} ತೆಗೆದುಕೊಂಡು ಹೋಗಲು ಒಬ್ಬರನ್ನು ಕಳುಹಿಸುತ್ತಿದ್ದಾರೆ. {code} ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ.",
        "hi": "एक खरीदार ने {item} लेने के लिए किसी को भेजा है। जो कोड {code} बताए, उसे दीजिए।",
        "ta": "ஒரு வாங்குபவர் {item} எடுத்துச் செல்ல ஒருவரை அனுப்புகிறார். {code} என்ற குறியீட்டைச் சொல்பவரிடம் கொடுங்கள்.",
    },
    "sell_ask_taken": {
        "en": "Code {code}: {item} was picked up.",
        "kn": "ಕೋಡ್ {code}: {item} ತೆಗೆದುಕೊಂಡು ಹೋಗಿದ್ದಾರೆ.",
        "hi": "कोड {code}: {item} ले लिया गया।",
        "ta": "குறியீடு {code}: {item} எடுத்துச் செல்லப்பட்டது.",
    },
    "sell_ask_refused": {
        "en": "Code {code}: {item} was not taken. The person who came said the quality was not good.",
        "kn": "ಕೋಡ್ {code}: {item} ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ. ಬಂದವರು ಗುಣಮಟ್ಟ ಸರಿಯಿಲ್ಲ ಎಂದರು.",
        "hi": "कोड {code}: {item} नहीं लिया गया। आने वाले ने कहा कि गुणवत्ता ठीक नहीं थी।",
        "ta": "குறியீடு {code}: {item} எடுக்கப்படவில்லை. வந்தவர் தரம் சரியில்லை என்றார்.",
    },
    "sell_ask_cancelled": {
        "en": "Code {code}: nobody is coming for {item} after all.",
        "kn": "ಕೋಡ್ {code}: {item} ಗಾಗಿ ಯಾರೂ ಬರುತ್ತಿಲ್ಲ.",
        "hi": "कोड {code}: {item} के लिए अब कोई नहीं आ रहा है।",
        "ta": "குறியீடு {code}: {item} வாங்க யாரும் வரவில்லை.",
    },
    "sell_ask_away": {"en": "{distance} away", "kn": "{distance} ದೂರದಲ್ಲಿ", "hi": "{distance} दूर",
                      "ta": "{distance} தொலைவில்"},
    "yes": {"en": "Yes", "kn": "ಹೌದು", "hi": "हाँ", "ta": "ஆம்"},
    "no": {"en": "No", "kn": "ಇಲ್ಲ", "hi": "नहीं", "ta": "இல்லை"},
    # ---- a price for another district, when the farmer's own has none. Written 9 December 2026; not yet
    # checked by speakers ------------------------------------------------------------------------------------
    "price_none_named": {
        "en": "There is no {crop} price report for {district} district yet. For today's rate, please ask at your "
              "APMC market or call the farmer helpline on {number}. They will be glad to help.",
        "kn": "{district} ಜಿಲ್ಲೆಗೆ {crop} ಬೆಲೆಯ ವರದಿ ಇನ್ನೂ ಬಂದಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ "
              "ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "{district} ज़िले के लिए {crop} के भाव की रिपोर्ट अभी तक नहीं आई है। आज के भाव के लिए कृपया अपनी "
              "एपीएमसी मंडी में पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "{district} மாவட்டத்திற்கு {crop} விலை அறிக்கை இன்னும் வரவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் "
              "ஏபிஎம்சி சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் "
              "மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "price_none_here_live": {
        "en": "data.gov.in has no {crop} price for {district} district in the last {days} days, so here is the "
              "nearest one.",
        "kn": "ಕಳೆದ {days} ದಿನಗಳಲ್ಲಿ data.gov.in ನಲ್ಲಿ {district} ಜಿಲ್ಲೆಗೆ {crop} ಬೆಲೆ ಬಂದಿಲ್ಲ, ಹಾಗಾಗಿ ಹತ್ತಿರದ "
              "ಬೆಲೆಯನ್ನು ಹೇಳುತ್ತಿದ್ದೇನೆ.",
        "hi": "पिछले {days} दिनों में data.gov.in पर {district} ज़िले के लिए {crop} का भाव नहीं आया है, इसलिए सबसे "
              "पास वाला भाव बताया जा रहा है।",
        "ta": "கடந்த {days} நாட்களில் data.gov.in-இல் {district} மாவட்டத்திற்கு {crop} விலை வரவில்லை, அதனால் "
              "அருகிலுள்ள விலையைச் சொல்கிறேன்.",
    },
    "price_service_down": {
        "en": "data.gov.in is not answering just now. Please ask again in a few minutes, or call the farmer "
              "helpline on {number}. They will be glad to help.",
        "kn": "data.gov.in ಈಗ ಉತ್ತರಿಸುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಕೆಲವು ನಿಮಿಷಗಳ ನಂತರ ಮತ್ತೆ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} "
              "ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "data.gov.in से अभी जवाब नहीं मिल रहा है। कृपया कुछ मिनट बाद दोबारा पूछिए, या किसान हेल्पलाइन "
              "{number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "data.gov.in இப்போது பதில் தரவில்லை. தயவுசெய்து சில நிமிடங்கள் கழித்து மீண்டும் கேளுங்கள், அல்லது "
              "{number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "price_none_live": {
        "en": "data.gov.in has no {crop} price for {district} district, or any other Karnataka district, in the "
              "last {days} days. For today's rate, please ask at your APMC market or call the farmer helpline on "
              "{number}. They will be glad to help.",
        "kn": "ಕಳೆದ {days} ದಿನಗಳಲ್ಲಿ data.gov.in ನಲ್ಲಿ {district} ಜಿಲ್ಲೆಗೆ, ಅಥವಾ ಕರ್ನಾಟಕದ ಬೇರೆ ಯಾವುದೇ ಜಿಲ್ಲೆಗೆ, "
              "{crop} ಬೆಲೆ ಬಂದಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ "
              "{number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "पिछले {days} दिनों में data.gov.in पर {district} ज़िले या कर्नाटक के किसी और ज़िले के लिए {crop} का "
              "भाव नहीं आया है। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में पूछिए, या किसान हेल्पलाइन {number} पर "
              "कॉल कीजिए। वे खुशी से आपकी मदद करेंगे।",
        "ta": "கடந்த {days} நாட்களில் data.gov.in-இல் {district} மாவட்டத்திற்கோ கர்நாடகாவின் வேறு எந்த "
              "மாவட்டத்திற்கோ {crop} விலை வரவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் ஏபிஎம்சி சந்தையில் "
              "கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },
    "price_none_here": {
        "en": "There is no {crop} price for {district} district yet, so here is the nearest one.",
        "kn": "{district} ಜಿಲ್ಲೆಗೆ {crop} ಬೆಲೆ ಇನ್ನೂ ಬಂದಿಲ್ಲ, ಹಾಗಾಗಿ ಹತ್ತಿರದ ಬೆಲೆಯನ್ನು ಹೇಳುತ್ತಿದ್ದೇನೆ.",
        "hi": "{district} ज़िले के लिए {crop} का भाव अभी तक नहीं आया है, इसलिए सबसे पास वाला भाव बताया जा रहा है।",
        "ta": "{district} மாவட்டத்திற்கு {crop} விலை இன்னும் வரவில்லை, அதனால் அருகிலுள்ள விலையைச் சொல்கிறேன்.",
    },
    "price_nearest": {
        "en": "It comes from {near} district, about {km} km away.",
        "kn": "ಇದು ಸುಮಾರು {km} ಕಿ.ಮೀ. ದೂರದ {near} ಜಿಲ್ಲೆಯ ಬೆಲೆ.",
        "hi": "यह भाव लगभग {km} किलोमीटर दूर {near} ज़िले का है।",
        "ta": "இது சுமார் {km} கி.மீ. தொலைவில் உள்ள {near} மாவட்டத்தின் விலை.",
    },
    # ---- the farm model (krishi_voice/farm.py), on only when the owner sets one up. Written 9 December 2026;
    # not yet checked by speakers -----------------------------------------------------------------------------
    "farm_name": {"en": "Farm advice (AI)", "kn": "ಕೃಷಿ ಸಲಹೆ (ಎಐ)", "hi": "खेती की सलाह (एआई)",
                  "ta": "விவசாய ஆலோசனை (ஏஐ)"},
    "q_farm": {
        "en": "you want farm advice on this: {words}",
        "kn": "ನಿಮಗೆ ಈ ಬಗ್ಗೆ ಕೃಷಿ ಸಲಹೆ ಬೇಕು: {words}",
        "hi": "आपको इस पर खेती की सलाह चाहिए: {words}",
        "ta": "உங்களுக்கு இதைப் பற்றி விவசாய ஆலோசனை வேண்டும்: {words}",
    },
    "farm_source": {
        "en": "{model}, an AI model; written for this question and not checked by a person",
        "kn": "{model}, ಒಂದು ಎಐ ಮಾದರಿ; ಈ ಪ್ರಶ್ನೆಗೆ ಬರೆದದ್ದು, ಯಾರೂ ಪರಿಶೀಲಿಸಿಲ್ಲ",
        "hi": "{model}, एक एआई मॉडल; इसी सवाल के लिए लिखा गया, किसी व्यक्ति ने नहीं जाँचा",
        "ta": "{model}, ஒரு ஏஐ மாதிரி; இந்தக் கேள்விக்காக எழுதியது, யாரும் சரிபார்க்கவில்லை",
    },
    "farm_check": {
        "en": "This answer is from an AI and can be wrong. Before you spray or spend money, check with your Raitha "
              "Samparka Kendra, or call the farmer helpline on {number}.",
        "kn": "ಈ ಉತ್ತರ ಎಐ ನೀಡಿದ್ದು, ತಪ್ಪಿರಬಹುದು. ಸಿಂಪಡಿಸುವ ಅಥವಾ ಹಣ ಖರ್ಚು ಮಾಡುವ ಮೊದಲು ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರದಲ್ಲಿ "
              "ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ.",
        "hi": "यह जवाब एआई का है और गलत हो सकता है। छिड़काव करने या पैसा लगाने से पहले अपने रैता संपर्क केंद्र से पक्का "
              "कर लीजिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए।",
        "ta": "இந்தப் பதில் ஏஐ தந்தது, தவறாக இருக்கலாம். தெளிப்பதற்கு அல்லது பணம் செலவழிப்பதற்கு முன் உங்கள் ரைத "
              "சம்பர்க கேந்திராவில் உறுதி செய்துகொள்ளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும்.",
    },
    "farm_down": {
        "en": "The farm model is not available just now. Please call the farmer helpline on {number}. They will be "
              "glad to help.",
        "kn": "ಕೃಷಿ ಮಾದರಿ ಈಗ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ.",
        "hi": "खेती का मॉडल अभी उपलब्ध नहीं है। कृपया किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद "
              "करेंगे।",
        "ta": "விவசாய மாதிரி இப்போது கிடைக்கவில்லை. தயவுசெய்து {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் "
              "மகிழ்ச்சியுடன் உதவுவார்கள்.",
    },

    # ---- the voice service router: every customer other than Krishi Voice (krishi_voice/platform.py) ----------
    "pf_about": {
        "en": "your question is about {topic}",
        "kn": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ {topic} ಬಗ್ಗೆ ಇದೆ",
        "hi": "आपका सवाल {topic} के बारे में है",
        "ta": "உங்கள் கேள்வி {topic} பற்றியது",
    },
    "pf_asked": {
        "en": "you asked, {question}",
        "kn": "ನೀವು ಕೇಳಿದ್ದು, {question}",
        "hi": "आपने पूछा, {question}",
        "ta": "நீங்கள் கேட்டது, {question}",
    },
    "pf_check_no": {
        "en": "Thank you for telling me. Please say your question again, in other words.",
        "kn": "ತಿಳಿಸಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಬೇರೆ ಮಾತುಗಳಲ್ಲಿ ಮತ್ತೆ ಹೇಳಿ.",
        "hi": "बताने के लिए धन्यवाद। कृपया अपना सवाल दूसरे शब्दों में दोबारा बोलिए।",
        "ta": "சொன்னதற்கு நன்றி. தயவுசெய்து உங்கள் கேள்வியை வேறு வார்த்தைகளில் மீண்டும் சொல்லுங்கள்.",
    },
    "pf_not_sure": {
        "en": "I can help you with: {services}. Please tell me which one you need.",
        "kn": "ಇವುಗಳಲ್ಲಿ ನಾನು ಸಹಾಯ ಮಾಡಬಹುದು: {services}. ದಯವಿಟ್ಟು ನಿಮಗೆ ಯಾವುದು ಬೇಕು ಎಂದು ಹೇಳಿ.",
        "hi": "इनमें मदद मिल सकती है: {services}। कृपया बताइए कि आपको किसकी ज़रूरत है।",
        "ta": "இவற்றில் நான் உதவ முடியும்: {services}. தயவுசெய்து உங்களுக்கு எது வேண்டும் என்று சொல்லுங்கள்.",
    },
    "pf_use_buttons": {
        "en": "Here is an easy way: please tap one of these buttons.",
        "kn": "ಒಂದು ಸುಲಭ ದಾರಿ: ದಯವಿಟ್ಟು ಇವುಗಳಲ್ಲಿ ಒಂದು ಬಟನ್ ಒತ್ತಿ.",
        "hi": "एक आसान तरीका: कृपया इनमें से कोई एक बटन दबाइए।",
        "ta": "ஒரு எளிய வழி: தயவுசெய்து இவற்றில் ஒரு பட்டனை அழுத்துங்கள்.",
    },
    "pf_other_language": {
        "en": "I work in Kannada, Hindi, Tamil and English for now. Please ask in one of them.",
        "kn": "ಸದ್ಯಕ್ಕೆ ನಾನು ಕನ್ನಡ, ಹಿಂದಿ, ತಮಿಳು ಮತ್ತು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಮಾತ್ರ ಕೆಲಸ ಮಾಡುತ್ತೇನೆ. ದಯವಿಟ್ಟು ಅವುಗಳಲ್ಲಿ ಒಂದರಲ್ಲಿ ಕೇಳಿ.",
        "hi": "अभी यह सेवा सिर्फ़ कन्नड़, हिंदी, तमिल और अंग्रेज़ी में काम करती है। कृपया इनमें से किसी एक भाषा में "
              "पूछिए।",
        "ta": "இப்போதைக்கு நான் கன்னடம், இந்தி, தமிழ், ஆங்கிலம் ஆகிய மொழிகளில் மட்டுமே வேலை செய்கிறேன். தயவுசெய்து "
              "அவற்றில் ஒன்றில் கேளுங்கள்.",
    },
    "pf_greeting": {
        "en": "Namaskara. This is {name}.",
        "kn": "ನಮಸ್ಕಾರ. ಇದು {name}.",
        "hi": "नमस्ते। यह {name} है।",
        "ta": "வணக்கம். இது {name}.",
    },
    "pf_kind": {"en": "Voice helpline", "kn": "ಧ್ವನಿ ಸಹಾಯವಾಣಿ", "hi": "वॉइस हेल्पलाइन", "ta": "குரல் உதவி மையம்"},
    "pf_help_desk": {
        "en": "{name} help desk",
        "kn": "{name} ಸಹಾಯ ಕೇಂದ್ರ",
        "hi": "{name} सहायता केंद्र",
        "ta": "{name} உதவி மையம்",
    },
    "pf_topics": {
        "en": "I can answer questions about: {topics}.",
        "kn": "ಇವುಗಳ ಬಗ್ಗೆ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸಬಲ್ಲೆ: {topics}.",
        "hi": "इनके बारे में सवालों के जवाब दिए जा सकते हैं: {topics}।",
        "ta": "இவற்றைப் பற்றிய கேள்விகளுக்குப் பதில் சொல்ல முடியும்: {topics}.",
    },
    "pf_source_kb": {
        "en": "{customer} knowledge base: {title}",
        "kn": "{customer} ಜ್ಞಾನ ಭಂಡಾರ: {title}",
        "hi": "{customer} नॉलेज बेस: {title}",
        "ta": "{customer} அறிவுத் தளம்: {title}",
    },
    "pf_offer": {
        "en": "Shall I take a request for {request}? Say yes or no.",
        "kn": "{request} ವಿನಂತಿಯನ್ನು ದಾಖಲಿಸಲೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎನ್ನಿ.",
        "hi": "क्या {request} का अनुरोध दर्ज कर दें? हाँ या नहीं बोलिए।",
        "ta": "{request} கோரிக்கையைப் பதிவு செய்யட்டுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "pf_request_check": {
        "en": "I will send this request: {request}. Shall I send it? Say yes or no.",
        "kn": "ಈ ವಿನಂತಿಯನ್ನು ಕಳುಹಿಸುತ್ತೇನೆ: {request}. ಕಳುಹಿಸಲೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎನ್ನಿ.",
        "hi": "यह अनुरोध भेजा जाएगा: {request}। क्या इसे भेज दें? हाँ या नहीं बोलिए।",
        "ta": "இந்தக் கோரிக்கையை அனுப்புகிறேன்: {request}. அனுப்பட்டுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
    },
    "pf_request_sent": {
        "en": "Sent. Your request number is {ref}.",
        "kn": "ಕಳುಹಿಸಲಾಗಿದೆ. ನಿಮ್ಮ ವಿನಂತಿ ಸಂಖ್ಯೆ {ref}.",
        "hi": "भेज दिया गया। आपका अनुरोध नंबर {ref} है।",
        "ta": "அனுப்பப்பட்டது. உங்கள் கோரிக்கை எண் {ref}.",
    },
    "pf_request_cancel": {
        "en": "All right, nothing was sent. Whenever you are ready, just ask again.",
        "kn": "ಸರಿ, ಏನನ್ನೂ ಕಳುಹಿಸಿಲ್ಲ. ನಿಮಗೆ ಬೇಕಾದಾಗ ಮತ್ತೆ ಕೇಳಿ.",
        "hi": "ठीक है, कुछ नहीं भेजा गया। जब भी आप तैयार हों, फिर से पूछिए।",
        "ta": "சரி, எதுவும் அனுப்பப்படவில்லை. உங்களுக்கு வேண்டும்போது மீண்டும் கேளுங்கள்.",
    },
    "pf_all_right": {"en": "All right.", "kn": "ಸರಿ.", "hi": "ठीक है।", "ta": "சரி."},
    "pf_slot_again": {
        "en": "Please say that once more. {ask}",
        "kn": "ದಯವಿಟ್ಟು ಅದನ್ನು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ. {ask}",
        "hi": "कृपया इसे एक बार फिर बोलिए। {ask}",
        "ta": "தயவுசெய்து அதை மீண்டும் ஒருமுறை சொல்லுங்கள். {ask}",
    },
    "pf_request_short": {
        "en": "your own words, confirmed by you",
        "kn": "ನಿಮ್ಮದೇ ಮಾತುಗಳು, ನೀವು ಒಪ್ಪಿದವು",
        "hi": "आपके अपने शब्द, आपकी हाँ के साथ",
        "ta": "உங்கள் சொந்த வார்த்தைகள், நீங்கள் உறுதிசெய்தவை",
    },
    "pf_request_source": {
        "en": "your own words, said back to you and confirmed by you. Demo: the request is kept in this conversation "
              "and sent nowhere",
        "kn": "ನಿಮ್ಮದೇ ಮಾತುಗಳು, ನಿಮಗೆ ಮತ್ತೆ ಹೇಳಿ ನೀವು ಒಪ್ಪಿದವು. ಇದು ಪ್ರಾತ್ಯಕ್ಷಿಕೆ: ವಿನಂತಿ ಈ ಸಂಭಾಷಣೆಯಲ್ಲಿ ಮಾತ್ರ ಇದೆ, "
              "ಎಲ್ಲಿಗೂ ಕಳುಹಿಸಿಲ್ಲ",
        "hi": "आपके अपने शब्द, आपको दोबारा सुनाए गए और आपकी हाँ के बाद लिए गए। डेमो: अनुरोध इसी बातचीत में रखा गया है, "
              "कहीं भेजा नहीं गया",
        "ta": "உங்கள் சொந்த வார்த்தைகள், உங்களிடம் திரும்பச் சொல்லி நீங்கள் உறுதிசெய்தவை. இது செயல்விளக்கம்: கோரிக்கை "
              "இந்த உரையாடலில் மட்டுமே உள்ளது, எங்கும் அனுப்பப்படவில்லை",
    },
    # ---- farm videos on YouTube and Instagram, chosen by the app's owner (krishi_voice/videos.py) ------
    "videos_found": {
        "en": "Here are farm videos about {topic}. Tap one to play it.",
        "kn": "{topic} ಬಗ್ಗೆ ಕೃಷಿ ವಿಡಿಯೋಗಳು ಇಲ್ಲಿವೆ. ನೋಡಲು ಒಂದನ್ನು ಒತ್ತಿ.",
        "hi": "{topic} पर खेती के वीडियो यहाँ हैं। देखने के लिए किसी एक पर टैप कीजिए।",
        "ta": "{topic} பற்றிய விவசாய வீடியோக்கள் இதோ. பார்க்க ஒன்றைத் தொடுங்கள்.",
    },
    "videos_found_any": {
        "en": "Here are farm videos. Tap one to play it.",
        "kn": "ಕೃಷಿ ವಿಡಿಯೋಗಳು ಇಲ್ಲಿವೆ. ನೋಡಲು ಒಂದನ್ನು ಒತ್ತಿ.",
        "hi": "खेती के वीडियो यहाँ हैं। देखने के लिए किसी एक पर टैप कीजिए।",
        "ta": "விவசாய வீடியோக்கள் இதோ. பார்க்க ஒன்றைத் தொடுங்கள்.",
    },
    "videos_which": {
        "en": "Which crop do you want videos about?",
        "kn": "ಯಾವ ಬೆಳೆಯ ಬಗ್ಗೆ ವಿಡಿಯೋ ಬೇಕು?",
        "hi": "किस फ़सल के वीडियो चाहिए?",
        "ta": "எந்தப் பயிரைப் பற்றிய வீடியோ வேண்டும்?",
    },
    "videos_spoken": {
        "en": "The first video is in {language}. It says:",
        "kn": "ಮೊದಲ ವಿಡಿಯೋದ ಭಾಷೆ {language}. ಅದರಲ್ಲಿ ಹೇಳಿರುವುದು:",
        "hi": "पहला वीडियो {language} में है। उसमें बताया गया है:",
        "ta": "முதல் வீடியோவின் மொழி {language}. அதில் சொல்லப்படுவது:",
    },
    # The four languages, named in each language.
    "lang_kn": {"en": "Kannada", "kn": "ಕನ್ನಡ", "hi": "कन्नड़", "ta": "கன்னடம்"},
    "lang_hi": {"en": "Hindi", "kn": "ಹಿಂದಿ", "hi": "हिंदी", "ta": "இந்தி"},
    "lang_ta": {"en": "Tamil", "kn": "ತಮಿಳು", "hi": "तमिल", "ta": "தமிழ்"},
    "lang_en": {"en": "English", "kn": "ಇಂಗ್ಲಿಷ್", "hi": "अंग्रेज़ी", "ta": "ஆங்கிலம்"},
    "videos_none": {
        "en": "I have no videos about {topic} yet. Ask about another crop, or ask your question.",
        "kn": "{topic} ಬಗ್ಗೆ ನನ್ನ ಬಳಿ ಇನ್ನೂ ವಿಡಿಯೋ ಇಲ್ಲ. ಬೇರೆ ಬೆಳೆಯ ಬಗ್ಗೆ ಕೇಳಿ, ಅಥವಾ ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಕೇಳಿ.",
        "hi": "{topic} पर अभी मेरे पास कोई वीडियो नहीं है। किसी और फ़सल के बारे में पूछिए, या अपना सवाल पूछिए।",
        "ta": "{topic} பற்றி என்னிடம் இன்னும் வீடியோ இல்லை. வேறு பயிரைப் பற்றிக் கேளுங்கள், அல்லது உங்கள் கேள்வியைக் கேளுங்கள்.",
    },
}


# Labels on the page (not spoken).
UI: Dict[str, Line] = {
    "title": {"en": "Krishi Voice", "kn": "ಕೃಷಿ ವಾಯ್ಸ್", "hi": "कृषि वॉइस", "ta": "கிருஷி வாய்ஸ்"},
    "tagline": {
        "en": "Ask about your farm by speaking. I take you to the right service.",
        "kn": "ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ಮಾತಿನಲ್ಲಿ ಕೇಳಿ. ಸರಿಯಾದ ಸೇವೆಗೆ ನಾನು ಕರೆದೊಯ್ಯುತ್ತೇನೆ.",
        "hi": "अपनी खेती का सवाल बोलकर पूछिए। सही सेवा तक पहुँचाना मेरा काम है।",
        "ta": "உங்கள் விவசாயக் கேள்வியைப் பேசிக் கேளுங்கள். சரியான சேவைக்கு நான் அழைத்துச் செல்கிறேன்.",
    },
    "mic_idle": {"en": "Press and speak", "kn": "ಒತ್ತಿ ಮಾತನಾಡಿ", "hi": "दबाकर बोलिए", "ta": "அழுத்திப் பேசுங்கள்"},
    "mic_listening": {
        "en": "Listening. Press to stop",
        "kn": "ಕೇಳುತ್ತಿದ್ದೇನೆ. ನಿಲ್ಲಿಸಲು ಒತ್ತಿ",
        "hi": "सुना जा रहा है। रोकने के लिए दबाइए",
        "ta": "கேட்கிறேன். நிறுத்த அழுத்துங்கள்",
    },
    "mic_thinking": {"en": "One moment", "kn": "ಒಂದು ಕ್ಷಣ", "hi": "एक पल रुकिए", "ta": "ஒரு நிமிடம்"},
    "mic_missing": {
        "en": "This browser cannot listen. Use the box below with a voice keyboard such as Wispr Flow, "
              "or open this page in Chrome.",
        "kn": "ಈ ಬ್ರೌಸರ್‌ಗೆ ಕೇಳಲು ಆಗುವುದಿಲ್ಲ. ಕೆಳಗಿನ ಬಾಕ್ಸ್‌ನಲ್ಲಿ ವಿಸ್ಪರ್ ಫ್ಲೋ ತರಹದ ಧ್ವನಿ ಕೀಬೋರ್ಡ್ ಬಳಸಿ, ಅಥವಾ "
              "ಈ ಪುಟವನ್ನು ಕ್ರೋಮ್‌ನಲ್ಲಿ ತೆರೆಯಿರಿ.",
        "hi": "यह ब्राउज़र सुन नहीं सकता। नीचे के बॉक्स में विस्पर फ़्लो जैसे वॉइस कीबोर्ड से लिखिए, या यह पेज क्रोम "
              "में खोलिए।",
        "ta": "இந்த உலாவியால் கேட்க முடியாது. கீழே உள்ள பெட்டியில் விஸ்பர் ஃப்ளோ போன்ற குரல் விசைப்பலகையைப் "
              "பயன்படுத்துங்கள், அல்லது இந்தப் பக்கத்தை குரோமில் திறக்கவும்.",
    },
    "mic_blocked": {
        "en": "The microphone is blocked. Allow it in the browser, or use the box below.",
        "kn": "ಮೈಕ್ರೊಫೋನ್ ತಡೆಯಲಾಗಿದೆ. ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಅನುಮತಿ ನೀಡಿ, ಅಥವಾ ಕೆಳಗಿನ ಬಾಕ್ಸ್ ಬಳಸಿ.",
        "hi": "माइक्रोफ़ोन बंद है। ब्राउज़र में इसकी अनुमति दीजिए, या नीचे का बॉक्स इस्तेमाल कीजिए।",
        "ta": "மைக்ரோஃபோன் தடுக்கப்பட்டுள்ளது. உலாவியில் அனுமதி கொடுங்கள், அல்லது கீழே உள்ள பெட்டியைப் பயன்படுத்துங்கள்.",
    },
    "mic_network": {
        "en": "Listening needs the internet and I cannot reach it. Use the box below.",
        "kn": "ಕೇಳಲು ಇಂಟರ್ನೆಟ್ ಬೇಕು, ಅದು ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ಕೆಳಗಿನ ಬಾಕ್ಸ್ ಬಳಸಿ.",
        "hi": "सुनने के लिए इंटरनेट चाहिए, और वह अभी नहीं मिल रहा है। नीचे का बॉक्स इस्तेमाल कीजिए।",
        "ta": "கேட்பதற்கு இணையம் தேவை, அது இப்போது கிடைக்கவில்லை. கீழே உள்ள பெட்டியைப் பயன்படுத்துங்கள்.",
    },
    "flow_hint": {
        "en": "Wispr Flow: with the Wispr Flow app on this device, put the cursor in the box, hold Fn (Mac) or "
              "Ctrl + Win (Windows), speak, then let go. Your words are sent on their own.",
        "kn": "Wispr Flow: ಈ ಸಾಧನದಲ್ಲಿ Wispr Flow ಆ್ಯಪ್ ಇದ್ದರೆ, ಕರ್ಸರ್ ಅನ್ನು ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಇಟ್ಟು, Fn (Mac) ಅಥವಾ "
              "Ctrl + Win (Windows) ಒತ್ತಿ ಹಿಡಿದು ಮಾತನಾಡಿ, ನಂತರ ಬಿಡಿ. ನಿಮ್ಮ ಮಾತು ತಾನಾಗಿಯೇ ಹೋಗುತ್ತದೆ.",
        "hi": "Wispr Flow: इस डिवाइस पर Wispr Flow ऐप हो तो कर्सर बॉक्स में रखिए, Fn (Mac) या Ctrl + Win (Windows) "
              "दबाए रखकर बोलिए, फिर छोड़ दीजिए। आपकी बात अपने आप भेज दी जाएगी।",
        "ta": "Wispr Flow: இந்தச் சாதனத்தில் Wispr Flow ஆப் இருந்தால், கர்சரைப் பெட்டியில் வைத்து, Fn (Mac) அல்லது "
              "Ctrl + Win (Windows) அழுத்திப் பிடித்துப் பேசுங்கள், பிறகு விடுங்கள். உங்கள் சொற்கள் தானாக அனுப்பப்படும்.",
    },
    "flow_ears": {
        "en": "The microphone button listens through Wispr Flow.",
        "kn": "ಮೈಕ್ ಬಟನ್ Wispr Flow ಮೂಲಕ ಕೇಳುತ್ತದೆ.",
        "hi": "माइक बटन Wispr Flow के ज़रिए सुनता है।",
        "ta": "மைக் பொத்தான் Wispr Flow வழியாகக் கேட்கிறது.",
    },
    "flow_down": {
        "en": "Wispr Flow could not be reached, so I am listening with the browser. Please press and speak again.",
        "kn": "Wispr Flow ಸಿಗುತ್ತಿಲ್ಲ, ಹಾಗಾಗಿ ಬ್ರೌಸರ್ ಮೂಲಕ ಕೇಳುತ್ತೇನೆ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಒತ್ತಿ ಮಾತನಾಡಿ.",
        "hi": "Wispr Flow से संपर्क नहीं हो पाया, इसलिए अब ब्राउज़र से सुना जाएगा। कृपया दोबारा दबाकर बोलिए।",
        "ta": "Wispr Flow-ஐ அணுக முடியவில்லை, அதனால் உலாவி வழியாகக் கேட்கிறேன். தயவுசெய்து மீண்டும் அழுத்திப் "
              "பேசுங்கள்.",
    },
    "rows_market": {"en": "Market", "kn": "ಮಾರುಕಟ್ಟೆ", "hi": "मंडी", "ta": "சந்தை"},
    "rows_variety": {"en": "Variety", "kn": "ತಳಿ", "hi": "किस्म", "ta": "ரகம்"},
    "rows_low": {"en": "Lowest", "kn": "ಕನಿಷ್ಠ", "hi": "सबसे कम", "ta": "குறைந்தது"},
    "rows_high": {"en": "Highest", "kn": "ಗರಿಷ್ಠ", "hi": "सबसे ज़्यादा", "ta": "அதிகபட்சம்"},
    "rows_usual": {"en": "Usual price", "kn": "ಸಾಮಾನ್ಯ ಬೆಲೆ", "hi": "आम भाव", "ta": "வழக்கமான விலை"},
    "rows_unit": {"en": "Rupees per quintal", "kn": "ಕ್ವಿಂಟಾಲ್‌ಗೆ ರೂಪಾಯಿ", "hi": "रुपये प्रति क्विंटल",
                  "ta": "ஒரு குவிண்டாலுக்கு ரூபாய்"},
    "box_label": {
        "en": "What I heard. You can also type or dictate here.",
        "kn": "ನನಗೆ ಕೇಳಿಸಿದ್ದು. ಇಲ್ಲಿ ಟೈಪ್ ಮಾಡಬಹುದು ಅಥವಾ ಧ್ವನಿಯಿಂದ ಬರೆಯಬಹುದು.",
        "hi": "मुझे जो सुनाई दिया। यहाँ टाइप भी कर सकते हैं, या बोलकर लिखवा सकते हैं।",
        "ta": "எனக்குக் கேட்டது. இங்கே தட்டச்சு செய்யலாம், அல்லது குரலால் எழுதலாம்.",
    },
    "send": {"en": "Ask", "kn": "ಕೇಳಿ", "hi": "पूछिए", "ta": "கேளுங்கள்"},
    "you_said": {"en": "You said", "kn": "ನೀವು ಹೇಳಿದ್ದು", "hi": "आपने कहा", "ta": "நீங்கள் சொன்னது"},
    "play_again": {"en": "Play again", "kn": "ಮತ್ತೆ ಕೇಳಿಸಿ", "hi": "फिर से सुनाइए", "ta": "மீண்டும் ஒலிக்க"},
    "play_answer": {"en": "Play the answer", "kn": "ಉತ್ತರ ಕೇಳಿಸಿ", "hi": "जवाब सुनाइए", "ta": "பதிலை ஒலிக்க"},
    "stop_reading": {"en": "Stop", "kn": "ನಿಲ್ಲಿಸಿ", "hi": "रोकिए", "ta": "நிறுத்துங்கள்"},
    "box_placeholder": {
        "en": "Tap here and speak with Wispr Flow",
        "kn": "ಇಲ್ಲಿ ಒತ್ತಿ, Wispr Flow ಮೂಲಕ ಮಾತನಾಡಿ",
        "hi": "यहाँ टैप कीजिए और Wispr Flow से बोलिए",
        "ta": "இங்கே தொட்டு, Wispr Flow மூலம் பேசுங்கள்",
    },
    "flow_hint_phone": {
        "en": "Wispr Flow: tap the box, hold 🌐 on the keyboard and choose Wispr Flow, then tap its mic. Your words "
              "are sent on their own.",
        "kn": "Wispr Flow: ಪೆಟ್ಟಿಗೆಯನ್ನು ಒತ್ತಿ, ಕೀಬೋರ್ಡ್‌ನಲ್ಲಿ 🌐 ಒತ್ತಿ ಹಿಡಿದು Wispr Flow ಆರಿಸಿ, ನಂತರ ಅದರ ಮೈಕ್ ಒತ್ತಿ. "
              "ನಿಮ್ಮ ಮಾತು ತಾನಾಗಿಯೇ ಹೋಗುತ್ತದೆ.",
        "hi": "Wispr Flow: बॉक्स पर टैप कीजिए, कीबोर्ड पर 🌐 दबाए रखकर Wispr Flow चुनिए, फिर उसका माइक दबाइए। "
              "आपकी बात अपने आप भेज दी जाएगी।",
        "ta": "Wispr Flow: பெட்டியைத் தொடுங்கள், கீபோர்டில் 🌐 ஐ அழுத்திப் பிடித்து Wispr Flow ஐத் தேர்ந்தெடுங்கள், "
              "பிறகு அதன் மைக்கைத் தொடுங்கள். உங்கள் சொற்கள் தானாக அனுப்பப்படும்.",
    },
    "lang_follows": {
        "en": "The page changes to the language you speak in.",
        "kn": "ನೀವು ಮಾತನಾಡುವ ಭಾಷೆಗೆ ಪುಟ ಬದಲಾಗುತ್ತದೆ.",
        "hi": "आप जिस भाषा में बोलते हैं, पेज उसी में बदल जाता है।",
        "ta": "நீங்கள் பேசும் மொழிக்குப் பக்கம் மாறும்.",
    },
    "start_over": {"en": "Start over", "kn": "ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ", "hi": "नए सिरे से शुरू कीजिए",
                   "ta": "முதலிலிருந்து தொடங்குங்கள்"},
    "call_helpline": {"en": "Call the farmer helpline", "kn": "ರೈತ ಸಹಾಯವಾಣಿಗೆ ಕರೆ ಮಾಡಿ",
                      "hi": "किसान हेल्पलाइन पर कॉल कीजिए", "ta": "விவசாயி உதவி எண்ணை அழைக்கவும்"},
    "no_own_voice": {
        "en": "This device has no voice for this language, so the answer is read in English.",
        "kn": "ಈ ಸಾಧನದಲ್ಲಿ ಕನ್ನಡ ಧ್ವನಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಉತ್ತರವನ್ನು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಓದಲಾಗುತ್ತದೆ.",
        "hi": "इस डिवाइस में हिंदी आवाज़ नहीं है, इसलिए जवाब अंग्रेज़ी में पढ़ा जा रहा है।",
        "ta": "இந்தச் சாதனத்தில் தமிழ்க் குரல் இல்லை, அதனால் பதில் ஆங்கிலத்தில் படிக்கப்படுகிறது.",
    },
    "no_voice": {
        "en": "This device cannot read answers aloud. Please read the answer on the screen.",
        "kn": "ಈ ಸಾಧನಕ್ಕೆ ಉತ್ತರವನ್ನು ಗಟ್ಟಿಯಾಗಿ ಓದಲು ಆಗುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಪರದೆಯ ಮೇಲಿನ ಉತ್ತರ ಓದಿ.",
        "hi": "यह डिवाइस जवाब बोलकर नहीं सुना सकता। कृपया स्क्रीन पर जवाब पढ़िए।",
        "ta": "இந்தச் சாதனத்தால் பதிலை உரக்கப் படிக்க முடியாது. தயவுசெய்து திரையில் உள்ள பதிலைப் படியுங்கள்.",
    },
    "server_down": {
        "en": "The app is not reachable just now. Please try again in a moment.",
        "kn": "ಆ್ಯಪ್ ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಹೊತ್ತಿನ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "hi": "ऐप से अभी संपर्क नहीं हो पा रहा है। कृपया थोड़ी देर में दोबारा कोशिश कीजिए।",
        "ta": "ஆப் இப்போது கிடைக்கவில்லை. தயவுசெய்து சிறிது நேரத்தில் மீண்டும் முயற்சிக்கவும்.",
    },
    "test_log": {"en": "Test log", "kn": "ಪರೀಕ್ಷಾ ದಾಖಲೆ", "hi": "टेस्ट लॉग", "ta": "சோதனைப் பதிவு"},
    "analysis_link": {"en": "Backend analysis", "kn": "ಹಿನ್ನೆಲೆ ವಿಶ್ಲೇಷಣೆ", "hi": "बैकएंड विश्लेषण",
                      "ta": "பின்புலப் பகுப்பாய்வு"},
    "how_decided": {"en": "How it decided", "kn": "ಹೇಗೆ ನಿರ್ಧರಿಸಿತು?", "hi": "फ़ैसला कैसे हुआ?",
                    "ta": "எப்படி முடிவு செய்தது?"},
    "remembered": {"en": "I remember", "kn": "ನನಗೆ ನೆನಪಿದೆ", "hi": "मुझे याद है", "ta": "எனக்கு நினைவிருப்பது"},
    "can_ask": {"en": "You can ask about", "kn": "ಇವುಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು", "hi": "आप इनके बारे में पूछ सकते हैं",
                "ta": "இவற்றைப் பற்றிக் கேட்கலாம்"},
    "prototype_note": {
        "en": "Prototype. The Kannada, Hindi and Tamil text has not yet been checked by speakers of those languages.",
        "kn": "ಇದು ಮಾದರಿ. ಕನ್ನಡ ಪಠ್ಯವನ್ನು ಕನ್ನಡ ಬಲ್ಲವರು ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ.",
        "hi": "यह प्रोटोटाइप है। हिंदी पाठ की जाँच अभी किसी हिंदी जानकार ने नहीं की है।",
        "ta": "இது முன்மாதிரி. தமிழ் உரையைத் தமிழ் அறிந்தவர் இன்னும் சரிபார்க்கவில்லை.",
    },
    # ---- sellers nearby: labels on the farmer's page and on the buyer's page (/near) ---------------------
    "share": {"en": "Send to buyers", "kn": "ಖರೀದಿದಾರರಿಗೆ ಕಳುಹಿಸಿ", "hi": "खरीदारों को भेजिए",
              "ta": "வாங்குபவர்களுக்கு அனுப்புங்கள்"},
    "share_copied": {"en": "Copied. Paste it in your group.", "kn": "ನಕಲಾಗಿದೆ. ನಿಮ್ಮ ಗುಂಪಿನಲ್ಲಿ ಅಂಟಿಸಿ.",
                     "hi": "कॉपी हो गया। अपने ग्रुप में चिपकाइए।", "ta": "நகலெடுக்கப்பட்டது. உங்கள் குழுவில் ஒட்டுங்கள்."},
    "sell_hint": {
        "en": "Selling today? Say: I am selling pineapple, 40 rupees each.",
        "kn": "ಇಂದು ಮಾರುತ್ತಿದ್ದೀರಾ? ಹೀಗೆ ಹೇಳಿ: ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ.",
        "hi": "आज कुछ बेच रहे हैं? ऐसे बोलिए: हम अनानास बेच रहे हैं, एक का 40 रुपये।",
        "ta": "இன்று விற்கிறீர்களா? இப்படிச் சொல்லுங்கள்: நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய்.",
    },
    "near_link": {"en": "Sellers near me", "kn": "ನನ್ನ ಹತ್ತಿರದ ಮಾರಾಟಗಾರರು", "hi": "मेरे पास के विक्रेता",
                  "ta": "என் அருகிலுள்ள விற்பனையாளர்கள்"},
    "near_title": {"en": "Sellers near you", "kn": "ನಿಮ್ಮ ಹತ್ತಿರದ ಮಾರಾಟಗಾರರು", "hi": "आपके पास के विक्रेता",
                   "ta": "உங்கள் அருகிலுள்ள விற்பனையாளர்கள்"},
    "near_find": {"en": "Show sellers near me", "kn": "ನನ್ನ ಹತ್ತಿರದವರನ್ನು ತೋರಿಸಿ", "hi": "मेरे पास के विक्रेता दिखाइए",
                  "ta": "என் அருகில் உள்ளவர்களைக் காட்டு"},
    "near_looking": {
        "en": "What are you looking for? Type or dictate, for example pineapple",
        "kn": "ಏನು ಬೇಕು? ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಹೇಳಿ, ಉದಾಹರಣೆಗೆ ಅನಾನಸ್",
        "hi": "क्या चाहिए? लिखिए या बोलिए, जैसे अनानास",
        "ta": "என்ன வேண்டும்? தட்டச்சு செய்யுங்கள் அல்லது சொல்லுங்கள், உதாரணமாக அன்னாசி",
    },
    "near_walk": {"en": "Walk there", "kn": "ಅಲ್ಲಿಗೆ ನಡೆದು ಹೋಗಿ", "hi": "वहाँ पैदल जाइए", "ta": "அங்கே நடந்து செல்லுங்கள்"},
    "near_rough": {"en": "The seller's place is rough", "kn": "ಮಾರುವವರ ಜಾಗ ಅಂದಾಜು ಮಾತ್ರ", "hi": "विक्रेता की जगह अंदाज़न है",
                   "ta": "விற்பவரின் இடம் தோராயமானது"},
    "near_note": {
        "en": "Each line is the seller's own words. Krishi Voice has not checked the produce or the price. Your "
              "place is used to work out the distance and is not kept.",
        "kn": "ಪ್ರತಿ ಸಾಲು ಮಾರುವವರದೇ ಮಾತು. ಆ್ಯಪ್ ಉತ್ಪನ್ನ ಅಥವಾ ಬೆಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿಲ್ಲ. ನಿಮ್ಮ ಜಾಗವನ್ನು ದೂರ ಲೆಕ್ಕ ಹಾಕಲು ಮಾತ್ರ "
              "ಬಳಸಲಾಗುತ್ತದೆ, ಇಟ್ಟುಕೊಳ್ಳುವುದಿಲ್ಲ.",
        "hi": "हर पंक्ति विक्रेता के अपने शब्द हैं। ऐप ने उपज या दाम की जाँच नहीं की है। आपकी जगह केवल दूरी निकालने के "
              "लिए ली जाती है, रखी नहीं जाती।",
        "ta": "ஒவ்வொரு வரியும் விற்பவரின் சொந்த வார்த்தைகள். ஆப் பொருளையோ விலையையோ சரிபார்க்கவில்லை. உங்கள் இடம் "
              "தூரத்தைக் கணக்கிட மட்டுமே பயன்படுகிறது, சேமிக்கப்படுவதில்லை.",
    },
    "near_no_place": {
        "en": "This page needs your location to work out who is near. Allow location and press the button again.",
        "kn": "ಹತ್ತಿರ ಯಾರಿದ್ದಾರೆ ಎಂದು ತಿಳಿಯಲು ಈ ಪುಟಕ್ಕೆ ನಿಮ್ಮ ಲೊಕೇಶನ್ ಬೇಕು. ಅನುಮತಿ ಕೊಟ್ಟು ಬಟನ್ ಮತ್ತೆ ಒತ್ತಿ.",
        "hi": "पास में कौन है यह जानने के लिए इस पेज को आपकी लोकेशन चाहिए। अनुमति देकर बटन दोबारा दबाइए।",
        "ta": "அருகில் யார் இருக்கிறார்கள் என்று அறிய இந்தப் பக்கத்திற்கு உங்கள் இருப்பிடம் தேவை. அனுமதி கொடுத்து "
              "பட்டனை மீண்டும் அழுத்துங்கள்.",
    },
    "near_down": {"en": "The server cannot be reached. Trying again.", "kn": "ಸರ್ವರ್ ಸಿಗುತ್ತಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸುತ್ತಿದೆ.",
                  "hi": "सर्वर तक पहुँच नहीं हो रही। फिर कोशिश हो रही है।", "ta": "சர்வரை அடைய முடியவில்லை. மீண்டும் முயல்கிறது."},
    "near_sell": {"en": "Selling something? Say it here", "kn": "ಏನಾದರೂ ಮಾರಬೇಕೇ? ಇಲ್ಲಿ ಹೇಳಿ", "hi": "कुछ बेचना है? यहाँ बोलिए",
                  "ta": "ஏதாவது விற்க வேண்டுமா? இங்கே சொல்லுங்கள்"},
    # ---- picking it up with a code: labels ---------------------------------------------------------------
    "near_keep": {"en": "I am coming. Keep it for me", "kn": "ನಾನು ಬರುತ್ತಿದ್ದೇನೆ. ನನಗಾಗಿ ಇಡಿ",
                  "hi": "खुद आकर लेना है। रख दीजिए", "ta": "நான் வருகிறேன். எனக்காக வையுங்கள்"},
    "near_send": {"en": "Send someone to pick it up", "kn": "ತೆಗೆದುಕೊಂಡು ಬರಲು ಒಬ್ಬರನ್ನು ಕಳುಹಿಸಿ",
                  "hi": "लेने के लिए किसी को भेजना है", "ta": "எடுத்து வர ஒருவரை அனுப்ப"},
    "near_amount": {"en": "How much? For example 5", "kn": "ಎಷ್ಟು ಬೇಕು? ಉದಾಹರಣೆಗೆ 5", "hi": "कितना चाहिए? जैसे 5",
                    "ta": "எவ்வளவு வேண்டும்? உதாரணம் 5"},
    "near_copy": {"en": "Copy the note for the rider", "kn": "ರೈಡರ್‌ಗಾಗಿ ಟಿಪ್ಪಣಿ ನಕಲಿಸಿ",
                  "hi": "राइडर के लिए नोट कॉपी कीजिए", "ta": "ரைடருக்கான குறிப்பை நகலெடு"},
    "near_copied": {"en": "Copied", "kn": "ನಕಲಾಗಿದೆ", "hi": "कॉपी हो गया", "ta": "நகலெடுக்கப்பட்டது"},
    "near_rider_note": {
        "en": "Krishi Voice does not book or pay a rider. Book one in the parcel app you already use, and paste "
              "this note for the rider.",
        "kn": "ಈ ಆ್ಯಪ್ ರೈಡರ್ ಬುಕ್ ಮಾಡುವುದಿಲ್ಲ, ಹಣವನ್ನೂ ಕೊಡುವುದಿಲ್ಲ. ನೀವು ಬಳಸುವ ಪಾರ್ಸೆಲ್ ಆ್ಯಪ್‌ನಲ್ಲಿ ಬುಕ್ ಮಾಡಿ, ಈ "
              "ಟಿಪ್ಪಣಿಯನ್ನು ರೈಡರ್‌ಗಾಗಿ ಅಂಟಿಸಿ.",
        "hi": "यह ऐप राइडर बुक नहीं करता और भुगतान नहीं करता। जिस पार्सल ऐप का आप उपयोग करते हैं उसमें बुक कीजिए, "
              "और यह नोट राइडर के लिए चिपका दीजिए।",
        "ta": "இந்த ஆப் ரைடரைப் பதிவு செய்யாது, பணமும் செலுத்தாது. நீங்கள் பயன்படுத்தும் பார்சல் ஆப்பில் பதிவு செய்து, "
              "இந்தக் குறிப்பை ரைடருக்காக ஒட்டுங்கள்.",
    },
    "near_taken": {"en": "Picked up", "kn": "ತೆಗೆದುಕೊಂಡಾಯಿತು", "hi": "ले लिया गया", "ta": "எடுக்கப்பட்டது"},
    "near_refused": {"en": "Not taken: the quality was not good", "kn": "ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ: ಗುಣಮಟ್ಟ ಸರಿಯಿಲ್ಲ",
                     "hi": "नहीं लिया: गुणवत्ता ठीक नहीं थी", "ta": "எடுக்கவில்லை: தரம் சரியில்லை"},
    "near_cancel": {"en": "Nobody is coming", "kn": "ಯಾರೂ ಬರುತ್ತಿಲ್ಲ", "hi": "कोई नहीं आ रहा", "ta": "யாரும் வரவில்லை"},
    "near_private": {
        "en": "No name and no phone number is asked for. The seller is told only the code.",
        "kn": "ಹೆಸರು ಅಥವಾ ಫೋನ್ ನಂಬರ್ ಕೇಳುವುದಿಲ್ಲ. ಮಾರುವವರಿಗೆ ಕೋಡ್ ಮಾತ್ರ ತಿಳಿಸಲಾಗುತ್ತದೆ.",
        "hi": "नाम या फ़ोन नंबर नहीं माँगा जाता। विक्रेता को केवल कोड बताया जाता है।",
        "ta": "பெயரோ ஃபோன் எண்ணோ கேட்கப்படுவதில்லை. விற்பவருக்குக் குறியீடு மட்டுமே தெரிவிக்கப்படும்.",
    },
    "stall_asks": {"en": "Buyers who have asked", "kn": "ಕೇಳಿರುವ ಖರೀದಿದಾರರು", "hi": "जिन खरीदारों ने माँगा है",
                   "ta": "கேட்டுள்ள வாங்குபவர்கள்"},
    # ---- who is listening, and who wrote the words down. Written 9 December 2026; not yet checked by speakers --
    "wispr_on": {
        "en": "Wispr Flow: on. The round button listens through Wispr Flow.",
        "kn": "Wispr Flow: ಆನ್. ದುಂಡು ಬಟನ್ Wispr Flow ಮೂಲಕ ಕೇಳುತ್ತದೆ.",
        "hi": "Wispr Flow: चालू। गोल बटन Wispr Flow के ज़रिए सुनता है।",
        "ta": "Wispr Flow: இயக்கத்தில். வட்டப் பொத்தான் Wispr Flow வழியாகக் கேட்கிறது.",
    },
    "wispr_off": {
        "en": "Browser mic: this button uses the browser's own speech recognition, not Wispr Flow.",
        "kn": "ಬ್ರೌಸರ್ ಮೈಕ್: ಈ ಬಟನ್ Wispr Flow ಅಲ್ಲ, ಬ್ರೌಸರ್‌ನ ಸ್ವಂತ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆಯನ್ನು ಬಳಸುತ್ತದೆ.",
        "hi": "ब्राउज़र माइक: यह बटन Wispr Flow नहीं, ब्राउज़र की अपनी आवाज़ पहचान इस्तेमाल करता है।",
        "ta": "உலாவி மைக்: இந்தப் பொத்தான் Wispr Flow அல்ல, உலாவியின் சொந்தக் குரல் அறிதலைப் பயன்படுத்துகிறது.",
    },
    "wispr_in_use": {
        "en": "Your last question was dictated into this box, by Wispr Flow or another voice keyboard.",
        "kn": "ನಿಮ್ಮ ಕೊನೆಯ ಪ್ರಶ್ನೆಯನ್ನು Wispr Flow ಅಥವಾ ಬೇರೆ ಧ್ವನಿ ಕೀಬೋರ್ಡ್ ಈ ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಬರೆದಿದೆ.",
        "hi": "आपका पिछला सवाल Wispr Flow या किसी और वॉइस कीबोर्ड ने इस बॉक्स में लिखा।",
        "ta": "உங்கள் கடைசிக் கேள்வியை Wispr Flow அல்லது வேறு குரல் விசைப்பலகை இந்தப் பெட்டியில் எழுதியது.",
    },
    # Wispr Flow first (the demo): the big round button is Wispr Flow's. Pressed, it puts the cursor in the box,
    # where the Flow app types, and says which key starts Flow on this device. A small browser mic sits in the
    # box, so the two can be compared on the same question.
    "mic_flow": {"en": "Speak with Wispr Flow", "kn": "Wispr Flow ಮೂಲಕ ಮಾತನಾಡಿ", "hi": "Wispr Flow से बोलिए",
                 "ta": "Wispr Flow மூலம் பேசுங்கள்"},
    "flow_go_mac": {"en": "Now hold Fn and speak", "kn": "ಈಗ Fn ಒತ್ತಿ ಹಿಡಿದು ಮಾತನಾಡಿ", "hi": "अब Fn दबाए रखकर बोलिए",
                    "ta": "இப்போது Fn-ஐ அழுத்திப் பிடித்துப் பேசுங்கள்"},
    "flow_go_win": {"en": "Now hold Ctrl + Win and speak", "kn": "ಈಗ Ctrl + Win ಒತ್ತಿ ಹಿಡಿದು ಮಾತನಾಡಿ",
                    "hi": "अब Ctrl + Win दबाए रखकर बोलिए", "ta": "இப்போது Ctrl + Win-ஐ அழுத்திப் பிடித்துப் பேசுங்கள்"},
    "flow_go_phone": {"en": "Now switch to the Wispr Flow keyboard (🌐) and tap its mic",
                      "kn": "ಈಗ Wispr Flow ಕೀಬೋರ್ಡ್‌ಗೆ (🌐) ಬದಲಿಸಿ, ಅದರ ಮೈಕ್ ಒತ್ತಿ",
                      "hi": "अब Wispr Flow कीबोर्ड (🌐) चुनिए और उसका माइक दबाइए",
                      "ta": "இப்போது Wispr Flow கீபோர்டுக்கு (🌐) மாறி, அதன் மைக்கைத் தொடுங்கள்"},
    "flow_go_any": {"en": "Now hold your Wispr Flow key and speak", "kn": "ಈಗ Wispr Flow ಕೀ ಒತ್ತಿ ಹಿಡಿದು ಮಾತನಾಡಿ",
                    "hi": "अब Wispr Flow की कुंजी दबाए रखकर बोलिए",
                    "ta": "இப்போது Wispr Flow விசையை அழுத்திப் பிடித்துப் பேசுங்கள்"},
    "wispr_only": {"en": "Voice on this page: Wispr Flow only.", "kn": "ಈ ಪುಟದಲ್ಲಿ ಧ್ವನಿ: Wispr Flow ಮಾತ್ರ.",
                   "hi": "इस पेज पर आवाज़: केवल Wispr Flow।", "ta": "இந்தப் பக்கத்தில் குரல்: Wispr Flow மட்டும்."},
    "wispr_big": {
        "en": "Big button: Wispr Flow. Small mic in the box: the browser's own speech recognition, to compare.",
        "kn": "ದೊಡ್ಡ ಬಟನ್: Wispr Flow. ಪೆಟ್ಟಿಗೆಯಲ್ಲಿನ ಸಣ್ಣ ಮೈಕ್: ಹೋಲಿಕೆಗಾಗಿ ಬ್ರೌಸರ್‌ನ ಸ್ವಂತ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ.",
        "hi": "बड़ा बटन: Wispr Flow। बॉक्स में छोटा माइक: तुलना के लिए ब्राउज़र की अपनी आवाज़ पहचान।",
        "ta": "பெரிய பொத்தான்: Wispr Flow. பெட்டியில் உள்ள சிறிய மைக்: ஒப்பிட, உலாவியின் சொந்தக் குரல் அறிதல்.",
    },
    # The route an answer took, drawn under the question on the answer card.
    "trace_title": {"en": "How the app chose this answer", "kn": "ಈ ಉತ್ತರವನ್ನು ಆ್ಯಪ್ ಹೇಗೆ ಆರಿಸಿತು",
                    "hi": "ऐप ने यह जवाब कैसे चुना", "ta": "இந்தப் பதிலை ஆப் எப்படித் தேர்ந்தெடுத்தது"},
    "trace_found": {"en": "Detected", "kn": "ಗುರುತಿಸಿದ್ದು", "hi": "पहचाना", "ta": "கண்டறிந்தவை"},
    "trace_service": {"en": "Selected", "kn": "ಆಯ್ದ ಸೇವೆ", "hi": "चुनी गई सेवा", "ta": "தேர்ந்தெடுத்த சேவை"},
    "trace_source": {"en": "Source", "kn": "ಮೂಲ", "hi": "स्रोत", "ta": "மூலம்"},
    "trace_answer": {"en": "Answer", "kn": "ಉತ್ತರ", "hi": "जवाब", "ta": "பதில்"},
    "trace_earlier": {"en": "from earlier", "kn": "ಹಿಂದಿನಿಂದ", "hi": "पहले से", "ta": "முன்பிருந்து"},
    "browser_mic": {"en": "Browser mic", "kn": "ಬ್ರೌಸರ್ ಮೈಕ್", "hi": "ब्राउज़र माइक", "ta": "உலாவி மைக்"},
    "browser_mic_on": {"en": "Listening: tap to stop", "kn": "ಕೇಳುತ್ತಿದೆ: ನಿಲ್ಲಿಸಲು ಒತ್ತಿ",
                       "hi": "माइक चालू: रोकने के लिए दबाइए", "ta": "கேட்கிறது: நிறுத்த அழுத்துங்கள்"},
    "flow_wait": {
        "en": "Nothing has come from Wispr Flow yet. Check that the Wispr Flow app is open, then hold its key (Fn on "
              "a Mac) while you speak. The small mic in the box uses the browser instead.",
        "kn": "Wispr Flow ಇಂದ ಇನ್ನೂ ಏನೂ ಬಂದಿಲ್ಲ. Wispr Flow ಆ್ಯಪ್ ತೆರೆದಿದೆಯೇ ಎಂದು ನೋಡಿ, ನಂತರ ಅದರ ಕೀ (Mac ನಲ್ಲಿ Fn) ಒತ್ತಿ "
              "ಹಿಡಿದು ಮಾತನಾಡಿ. ಪೆಟ್ಟಿಗೆಯಲ್ಲಿನ ಸಣ್ಣ ಮೈಕ್ ಬದಲಿಗೆ ಬ್ರೌಸರ್ ಬಳಸುತ್ತದೆ.",
        "hi": "Wispr Flow से अभी तक कुछ नहीं आया। देखिए कि Wispr Flow ऐप खुला है, फिर उसकी कुंजी (Mac पर Fn) दबाए "
              "रखकर बोलिए। बॉक्स का छोटा माइक इसके बजाय ब्राउज़र इस्तेमाल करता है।",
        "ta": "Wispr Flow-இலிருந்து இன்னும் எதுவும் வரவில்லை. Wispr Flow ஆப் திறந்திருக்கிறதா என்று பாருங்கள், பிறகு "
              "அதன் விசையை (Mac-இல் Fn) அழுத்திப் பிடித்துப் பேசுங்கள். பெட்டியில் உள்ள சிறிய மைக் அதற்குப் பதிலாக "
              "உலாவியைப் பயன்படுத்துகிறது.",
    },
    "flow_down_app": {
        "en": "Wispr Flow's listening service could not be reached. Put the cursor in the box and speak with the "
              "Wispr Flow app.",
        "kn": "Wispr Flow ಕೇಳುವ ಸೇವೆ ಸಿಗುತ್ತಿಲ್ಲ. ಕರ್ಸರ್ ಅನ್ನು ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಇಟ್ಟು Wispr Flow ಆ್ಯಪ್ ಮೂಲಕ ಮಾತನಾಡಿ.",
        "hi": "Wispr Flow की सुनने वाली सेवा से संपर्क नहीं हो पाया। कर्सर बॉक्स में रखकर Wispr Flow ऐप से बोलिए।",
        "ta": "Wispr Flow கேட்கும் சேவையை அணுக முடியவில்லை. கர்சரைப் பெட்டியில் வைத்து Wispr Flow ஆப் மூலம் "
              "பேசுங்கள்.",
    },
    "heard_flow_api": {"en": "Written down by Wispr Flow.", "kn": "ಇದನ್ನು Wispr Flow ಬರೆದುಕೊಂಡಿದೆ.",
                       "hi": "इसे Wispr Flow ने लिखा।", "ta": "இதை Wispr Flow எழுதியது."},
    "heard_dictation": {
        "en": "Written into the box by a voice keyboard, such as the Wispr Flow app.",
        "kn": "ಇದನ್ನು Wispr Flow ಆ್ಯಪ್‌ನಂತಹ ಧ್ವನಿ ಕೀಬೋರ್ಡ್ ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಬರೆದಿದೆ.",
        "hi": "इसे Wispr Flow ऐप जैसे किसी वॉइस कीबोर्ड ने बॉक्स में लिखा।",
        "ta": "இதை Wispr Flow ஆப் போன்ற குரல் விசைப்பலகை பெட்டியில் எழுதியது.",
    },
    "heard_browser": {
        "en": "Written down by this browser's speech recognition, not by Wispr Flow.",
        "kn": "ಇದನ್ನು Wispr Flow ಅಲ್ಲ, ಈ ಬ್ರೌಸರ್‌ನ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಬರೆದುಕೊಂಡಿದೆ.",
        "hi": "इसे Wispr Flow ने नहीं, इस ब्राउज़र की आवाज़ पहचान ने लिखा।",
        "ta": "இதை Wispr Flow அல்ல, இந்த உலாவியின் குரல் அறிதல் எழுதியது.",
    },
    "heard_typed": {"en": "Typed into the box.", "kn": "ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಟೈಪ್ ಮಾಡಿದ್ದು.", "hi": "बॉक्स में टाइप किया गया।",
                    "ta": "பெட்டியில் தட்டச்சு செய்யப்பட்டது."},
    "ai_answer": {"en": "AI answer", "kn": "ಎಐ ಉತ್ತರ", "hi": "एआई जवाब", "ta": "ஏஐ பதில்"},
    # The voice service router: the customer row at the top, and the setup page.
    "pf_engine": {"en": "One voice engine, many customers", "kn": "ಒಂದೇ ಧ್ವನಿ ಎಂಜಿನ್, ಹಲವು ಗ್ರಾಹಕರು",
                  "hi": "एक वॉइस इंजन, कई ग्राहक", "ta": "ஒரே குரல் இயந்திரம், பல வாடிக்கையாளர்கள்"},
    "pf_krishi_kind": {
        "en": "Farm services of Karnataka, with the live forecast and mandi prices",
        "kn": "ಕರ್ನಾಟಕದ ಕೃಷಿ ಸೇವೆಗಳು, ನೇರ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಮತ್ತು ಮಂಡಿ ಬೆಲೆಗಳೊಂದಿಗೆ",
        "hi": "कर्नाटक की कृषि सेवाएँ, लाइव मौसम पूर्वानुमान और मंडी भाव के साथ",
        "ta": "கர்நாடகத்தின் வேளாண் சேவைகள், நேரடி வானிலை முன்னறிவிப்பு, மண்டி விலைகளுடன்",
    },
    "pf_made_up": {
        "en": "Demo customer: the company, its answers, prices and numbers are made up for this demo.",
        "kn": "ಪ್ರಾತ್ಯಕ್ಷಿಕೆ ಗ್ರಾಹಕ: ಈ ಕಂಪನಿ, ಇದರ ಉತ್ತರಗಳು, ಬೆಲೆಗಳು ಮತ್ತು ಸಂಖ್ಯೆಗಳು ಈ ಪ್ರಾತ್ಯಕ್ಷಿಕೆಗಾಗಿ ಕಲ್ಪಿಸಿದವು.",
        "hi": "डेमो ग्राहक: यह कंपनी, इसके जवाब, दाम और नंबर इस डेमो के लिए गढ़े गए हैं।",
        "ta": "செயல்விளக்க வாடிக்கையாளர்: இந்த நிறுவனம், இதன் பதில்கள், விலைகள், எண்கள் இந்தச் செயல்விளக்கத்துக்காக "
              "உருவாக்கப்பட்டவை.",
    },
    "pf_own_config": {
        "en": "Set up on the setup page, in this browser.",
        "kn": "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ, ಸೆಟಪ್ ಪುಟದಲ್ಲಿ ಹೊಂದಿಸಿದ್ದು.",
        "hi": "इसी ब्राउज़र में, सेटअप पेज पर जोड़ा गया।",
        "ta": "இந்த உலாவியில், அமைப்புப் பக்கத்தில் அமைக்கப்பட்டது.",
    },
    "pf_setup": {"en": "Set up your own", "kn": "ನಿಮ್ಮದನ್ನು ಹೊಂದಿಸಿ", "hi": "अपना ग्राहक जोड़िए",
                 "ta": "உங்களுடையதை அமைக்கவும்"},
    "pf_no_custom": {
        "en": "No customer has been set up in this browser yet. Open Set up your own.",
        "kn": "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಇನ್ನೂ ಯಾವ ಗ್ರಾಹಕರನ್ನೂ ಹೊಂದಿಸಿಲ್ಲ. ನಿಮ್ಮದನ್ನು ಹೊಂದಿಸಿ ತೆರೆಯಿರಿ.",
        "hi": "इस ब्राउज़र में अभी कोई ग्राहक नहीं जोड़ा गया है। अपना ग्राहक जोड़िए खोलिए।",
        "ta": "இந்த உலாவியில் இன்னும் எந்த வாடிக்கையாளரும் அமைக்கப்படவில்லை. உங்களுடையதை அமைக்கவும் என்பதைத் திறங்கள்.",
    },
    "pf_custom_bad": {
        "en": "The customer set up in this browser cannot be used: {why}",
        "kn": "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಹೊಂದಿಸಿದ ಗ್ರಾಹಕರನ್ನು ಬಳಸಲು ಆಗುವುದಿಲ್ಲ: {why}",
        "hi": "इस ब्राउज़र में जोड़ा गया ग्राहक इस्तेमाल नहीं हो सकता: {why}",
        "ta": "இந்த உலாவியில் அமைக்கப்பட்ட வாடிக்கையாளரைப் பயன்படுத்த முடியாது: {why}",
    },
    "videos_title": {"en": "Farm videos", "kn": "ಕೃಷಿ ವಿಡಿಯೋಗಳು", "hi": "खेती के वीडियो", "ta": "விவசாய வீடியோக்கள்"},
    "videos_found_tag": {"en": "Found on YouTube", "kn": "ಯೂಟ್ಯೂಬ್‌ನಲ್ಲಿ ಸಿಕ್ಕಿದ್ದು", "hi": "यूट्यूब पर मिला",
                         "ta": "யூடியூபில் கிடைத்தது"},
    "videos_official": {"en": "Official source", "kn": "ಅಧಿಕೃತ ಮೂಲ", "hi": "आधिकारिक स्रोत", "ta": "அதிகாரப்பூர்வ மூலம்"},
    "videos_farmer": {"en": "From a farmer", "kn": "ರೈತರಿಂದ", "hi": "किसान की ओर से", "ta": "ஒரு விவசாயியிடமிருந்து"},
    "videos_in": {"en": "This video is in {language}. What it says:",
                  "kn": "ಈ ವಿಡಿಯೋದ ಭಾಷೆ {language}. ಇದರಲ್ಲಿ ಹೇಳಿರುವುದು:",
                  "hi": "यह वीडियो {language} में है। इसमें बताया गया है:",
                  "ta": "இந்த வீடியோவின் மொழி {language}. இதில் சொல்லப்படுவது:"},
    "videos_lang_kn": {"en": "Kannada", "kn": "ಕನ್ನಡ", "hi": "कन्नड़", "ta": "கன்னடம்"},
    "videos_lang_hi": {"en": "Hindi", "kn": "ಹಿಂದಿ", "hi": "हिंदी", "ta": "இந்தி"},
    "videos_lang_ta": {"en": "Tamil", "kn": "ತಮಿಳು", "hi": "तमिल", "ta": "தமிழ்"},
    "videos_lang_en": {"en": "English", "kn": "ಇಂಗ್ಲಿಷ್", "hi": "अंग्रेज़ी", "ta": "ஆங்கிலம்"},
    "videos_listen": {"en": "Hear it in English", "kn": "ಕನ್ನಡದಲ್ಲಿ ಕೇಳಿ", "hi": "हिंदी में सुनिए", "ta": "தமிழில் கேளுங்கள்"},
    "videos_listen_stop": {"en": "Stop", "kn": "ನಿಲ್ಲಿಸಿ", "hi": "रोकिए", "ta": "நிறுத்துங்கள்"},
    "videos_listen_how": {"en": "It starts by itself when you play the video. You can also tap here.",
                          "kn": "ವಿಡಿಯೋ ಪ್ಲೇ ಮಾಡಿದಾಗ ತಾನಾಗಿಯೇ ಶುರುವಾಗುತ್ತದೆ. ಇಲ್ಲಿ ಒತ್ತಲೂಬಹುದು.",
                          "hi": "वीडियो चलाने पर यह अपने आप शुरू होता है। आप यहाँ भी दबा सकते हैं।",
                          "ta": "வீடியோவை இயக்கும்போது தானாகத் தொடங்கும். இங்கேயும் தொடலாம்."},
    "videos_open_youtube": {"en": "Watch on YouTube", "kn": "ಯೂಟ್ಯೂಬ್‌ನಲ್ಲಿ ನೋಡಿ", "hi": "यूट्यूब पर देखिए",
                            "ta": "யூடியூபில் பாருங்கள்"},
    "videos_voice_on": {"en": "English voice: on", "kn": "ಕನ್ನಡ ಧ್ವನಿ: ಆನ್", "hi": "हिंदी आवाज़: चालू",
                        "ta": "தமிழ்க் குரல்: இயக்கத்தில்"},
    "videos_voice_off": {"en": "English voice: off", "kn": "ಕನ್ನಡ ಧ್ವನಿ: ಆಫ್", "hi": "हिंदी आवाज़: बंद",
                         "ta": "தமிழ்க் குரல்: நிறுத்தம்"},
    "videos_voice_how": {"en": "Play the video. The translated voice speaks along with it, and the video's sound goes down.",
                         "kn": "ವಿಡಿಯೋ ಪ್ಲೇ ಮಾಡಿ. ಅನುವಾದಿತ ಧ್ವನಿ ಜೊತೆಜೊತೆಗೆ ಮಾತನಾಡುತ್ತದೆ, ವಿಡಿಯೋದ ಸದ್ದು ಕಡಿಮೆಯಾಗುತ್ತದೆ.",
                         "hi": "वीडियो चलाइए। अनुवाद की आवाज़ साथ-साथ बोलेगी और वीडियो की आवाज़ धीमी हो जाएगी।",
                         "ta": "வீடியோவை இயக்குங்கள். மொழிபெயர்த்த குரல் கூடவே பேசும், வீடியோவின் ஒலி குறையும்."},
    "videos_open": {"en": "Watch on Instagram", "kn": "ಇನ್‌ಸ್ಟಾಗ್ರಾಮ್‌ನಲ್ಲಿ ನೋಡಿ", "hi": "इंस्टाग्राम पर देखिए",
                    "ta": "இன்ஸ்டாகிராமில் பாருங்கள்"},
}


def phrase(key: str, **values) -> Line:
    """One line in every language. A value that is itself a line ({"en": ..., "kn": ...}) is filled per language."""
    out = {}
    for lang in CODES:
        picked = {k: (v[lang] if isinstance(v, dict) else v) for k, v in values.items()}
        out[lang] = STRINGS[key][lang].format(**picked)
    return out


def join(*parts: Line) -> Line:
    """Put several lines one after another, language by language."""
    return {lang: " ".join(p[lang] for p in parts if p) for lang in CODES}


def date_words(iso_date: str) -> Line:
    """2026-11-29 -> {"en": "29 November 2026", "kn": "29 ನವೆಂಬರ್ 2026", "hi": "29 नवंबर 2026", "ta": "29 நவம்பர் 2026"}."""
    year, month, day = (int(x) for x in iso_date.split("-"))
    return {lang: "%d %s %d" % (day, MONTHS[lang][month - 1], year) for lang in CODES}
