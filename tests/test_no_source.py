"""Questions the app has no checked source for must never get a service answer.

The case that started this: "How to cultivate ragi?" names a crop and has no service word. It used to be
taken for a follow-up, so after a weather question it was answered with the forecast again.
"""
import pytest

from krishi_voice import catalogue as cat
from krishi_voice.dialogue import ROUTES, Sessions
from krishi_voice.router import spare_words, understand

CANNOT = ("I share only checked answers. For this question about ragi, please call the farmer helpline on "
          "1800-180-1551. They will be glad to help.")

GROW_RAGI = ["How to cultivate ragi?", "ರಾಗಿ ಹೇಗೆ ಬೆಳೆಯುವುದು", "रागी की खेती कैसे करें", "ராகி எப்படி பயிரிடுவது",
             "ragi kaise ugaye", "ragi hege beleyuvudu"]

# One question that each service answers, to stand before the question that is tested.
BEFORE = {
    "as the first question": [],
    "after a weather question": ["Will it rain in Tumakuru this week?"],
    "after a price question": ["What is the tomato price in Kolar today?"],
    "after a pest question": ["My ragi leaves are turning yellow"],
    "after an insurance question": ["When can I claim crop insurance?"],
    "after a PM-KISAN question": ["When will my PM-KISAN money come?"],
}

# Nothing in the app can answer these. Most name a crop; four do not.
NO_SOURCE = GROW_RAGI + [
    "When should I sow maize?", "Which variety of paddy is best?", "How to grow tomato in summer?",
    "What is the seed rate for ragi?", "How many days does groundnut take to harvest?",
    "How to store onion after harvest?", "Best month to plant arecanut?", "How to do drip irrigation for cotton?",
    "Where can I buy ragi seeds?", "How much water does sugarcane need?", "Which fertilizer is good for ragi?",
    "How to get a tractor loan?", "How to test my soil?", "How to start organic farming?",
    "How do I get a Kisan credit card?",
    "ಟೊಮೆಟೊ ಯಾವಾಗ ನಾಟಿ ಮಾಡಬೇಕು", "ಮೆಕ್ಕೆಜೋಳ ಬಿತ್ತನೆ ಯಾವಾಗ", "ಕಬ್ಬಿಗೆ ಎಷ್ಟು ನೀರು ಬೇಕು",
    "मक्का कब बोएं", "प्याज का भंडारण कैसे करें", "टमाटर की कौन सी किस्म अच्छी है",
    "நெல் எப்போது விதைக்க வேண்டும்", "தக்காளி வளர்ப்பது எப்படி", "வெங்காயத்தை எப்படி சேமிப்பது",
]


def test_the_openings_are_answered_by_five_different_services(dialogue):
    services = set()
    for opening in BEFORE.values():
        for sentence in opening:
            reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
            assert reply["state"] in ("ANSWER", "ASK"), sentence
            services.add(reply["explain"]["service"])
    assert len(services) == 5


@pytest.mark.parametrize("question", GROW_RAGI)
@pytest.mark.parametrize("situation", list(BEFORE))
def test_how_to_grow_ragi_gets_a_plain_i_cannot_answer_and_the_reason(dialogue, question, situation):
    session = Sessions().get(None)
    for sentence in BEFORE[situation]:
        dialogue.turn(session, "utterance", sentence, source="typed")
    reply = dialogue.turn(session, "utterance", question, source="typed")
    x = reply["explain"]
    assert reply["say"]["en"] == CANNOT
    assert reply["state"] == "LISTEN" and reply["card"] is None and reply["helpline"] == cat.HELPLINE_NUMBER
    assert x["route"]["rule"] == "no_source" and x["route"]["label"] == ROUTES["no_source"]
    assert x["route"]["service"] is None and x["evidence"] == []
    assert all(row["total"] == 0 for row in x["ranking"]["rows"])
    assert "says more than a follow-up does" in " ".join(x["steps"])


def test_the_reply_is_in_the_language_of_the_page_and_names_the_crop(ask):
    reply = ask("ರಾಗಿ ಹೇಗೆ ಬೆಳೆಯುವುದು")
    assert reply["say"]["kn"].startswith("ನಾನು ಪರಿಶೀಲಿಸಿದ ಉತ್ತರಗಳನ್ನು ಮಾತ್ರ ಹೇಳುತ್ತೇನೆ. ರಾಗಿ ಬಗ್ಗೆ ಇರುವ ಈ ಪ್ರಶ್ನೆಗೆ")
    assert reply["say"]["hi"].startswith("यह ऐप सिर्फ़ जाँचे हुए जवाब देता है। रागी के बारे में इस सवाल के लिए")
    assert reply["say"]["ta"].startswith("நான் சரிபார்க்கப்பட்ட பதில்களை மட்டுமே சொல்வேன். ராகி பற்றிய இந்தக் கேள்விக்கு,")
    assert all("1800-180-1551" in reply["say"][lang] for lang in ("en", "kn", "hi", "ta", "te", "ml"))
    assert ask("How to store onion after harvest?")["say"]["en"].startswith("I share only checked answers. For this question about onion,")


def test_no_question_without_a_source_gets_a_service_answer_in_any_situation(dialogue):
    turns = 0
    for question in NO_SOURCE:
        for situation, opening in BEFORE.items():
            session = Sessions().get(None)
            for sentence in opening:
                dialogue.turn(session, "utterance", sentence, source="typed")
            reply = dialogue.turn(session, "utterance", question, source="typed")
            turns += 1
            assert reply["state"] == "LISTEN" and reply["card"] is None, (question, situation)
            assert reply["explain"]["route"]["rule"] in ("no_source", "not_covered", "none"), (question, situation)
            assert "1800-180-1551" in reply["say"]["en"], (question, situation)
    assert (len(NO_SOURCE), len(BEFORE), turns) == (30, 6, 180)        # the numbers the README quotes


def test_a_real_follow_up_still_works_before_and_after_a_question_with_no_source(ask):
    ask("Will it rain in Tumakuru this week?")
    assert ask("How to cultivate ragi?")["state"] == "LISTEN"
    reply = ask("And tomorrow?")                                  # still leans on the weather question
    assert reply["state"] == "ANSWER" and reply["card"]["answer"]["en"].startswith("Tumakuru, tomorrow")
    assert reply["explain"]["route"]["rule"] == "carried"


@pytest.mark.parametrize("sentence", [
    "And in Mandya?", "Mandya?", "Mandya district?", "Then Mandya?", "for Mandya please", "Bengaluru North?",
    "ಮಂಡ್ಯದಲ್ಲಿ?", "ಮಂಡ್ಯ ಜಿಲ್ಲೆಯಲ್ಲಿ?", "ಮತ್ತು ಮಂಡ್ಯದಲ್ಲಿ?", "और मांड्या में?", "मांड्या ज़िले में?", "மண்டியாவில்?",
    "aur Mandya mein?", "tomorrow in Mandya",
])
def test_a_place_with_only_joining_words_is_still_a_follow_up(ask, sentence):
    ask("Will it rain in Tumakuru this week?")
    reply = ask(sentence)
    assert spare_words(sentence) == []
    assert reply["state"] == "ANSWER" and reply["explain"]["route"]["rule"] == "carried", sentence
    assert reply["card"]["answer"]["en"].startswith(("Mandya,", "Bengaluru North,"))


@pytest.mark.parametrize("sentence,spare", [
    ("How to cultivate ragi?", ["to", "cultivate"]),              # "how" is a joining word; these two are not
    ("grow ragi", ["grow"]),
    ("ರಾಗಿ ಹೇಗೆ ಬೆಳೆಯುವುದು", ["ಬೆಳೆಯುವುದು"]),
    ("रागी की खेती कैसे करें", ["खेती", "कैसे", "करें"]),       # कैसे opens a how-to question: not a joining word
    ("ராகி எப்படி பயிரிடுவது", ["பயிரிடுவது"]),
    ("Mandya farmers meeting", ["farmers", "meeting"]),
    ("How much water does sugarcane need?", ["water", "does", "need"]),
    ("what about onion", []), ("And tomorrow?", []), ("ನಾಳೆ?", []), ("और कल?", []), ("நாளை?", []),
    ("What about tomorrow?", []), ("What about next week?", []),  # two follow-up words: neither hides the other
    ("tomato and onion", []), ("Kolar and Mandya", []), ("ದಕ್ಷಿಣ ಕನ್ನಡದಲ್ಲಿ?", []),
    ("How much is tomato in Kolar today?", []), ("ಮಂಡ್ಯದಲ್ಲಿ ಹೇಗಿದೆ?", []), ("कल कैसा रहेगा?", []),
])
def test_the_spare_words_of_a_sentence(sentence, spare):
    assert spare_words(sentence) == spare


def test_a_place_with_other_words_and_no_service_word_is_not_answered_with_the_last_forecast(ask):
    ask("Will it rain in Tumakuru this week?")
    reply = ask("Mandya farmers meeting when")
    assert reply["state"] == "LISTEN" and reply["card"] is None
    assert reply["explain"]["route"]["rule"] == "none"
    assert reply["say"]["en"].startswith("For the right answer to this, please call the farmer helpline")


def test_a_bare_crop_as_the_first_thing_said_is_still_asked_for_the_full_question(ask):
    reply = ask("ragi")
    assert reply["explain"]["route"]["rule"] == "no_topic"
    assert reply["say"]["en"] == "Please tell me the full question, and I will find the right service for you."


def test_seed_rate_is_not_a_price():
    assert "price" not in understand("What is the seed rate for ragi?").scores
    assert "price" not in understand("What is the interest rate?").scores
    assert understand("What is the rate for ragi in Kolar?").scores.get("price") == 2
    assert understand("seed rate and market rate of ragi").scores.get("price", 0) >= 2


# ------------------------------------------------------------------ follow-ups worded the way people say them
@pytest.mark.parametrize("sentence", [
    "How about Mandya?", "What about Mandya?", "And what about Mandya?", "Same for Mandya", "Is it the same in Mandya?",
    "Mandya today?", "What about in Mandya tomorrow?", "How about tomorrow?", "What about tomorrow?",
    "What about next week?", "ಮಂಡ್ಯದಲ್ಲಿ ಹೇಗಿದೆ?", "ಮಂಡ್ಯದಲ್ಲಿ ಹೇಗೆ?", "ನಾಳೆ ಹೇಗೆ?", "मांड्या में कैसा रहेगा?",
    "कल कैसा रहेगा?", "மண்டியாவில் எப்படி?", "நாளை எப்படி?", "Mandya mein kya?",
])
def test_a_follow_up_after_a_weather_question_is_carried_over_however_it_is_joined(ask, sentence):
    ask("Will it rain in Tumakuru this week?")
    reply = ask(sentence)
    assert reply["state"] == "ANSWER" and reply["explain"]["route"]["rule"] == "carried", sentence
    assert reply["explain"]["service"] == "Weather and rain"


@pytest.mark.parametrize("sentence", ["And onion?", "What about onion?", "onion?", "Onion in Mandya?", "ಈರುಳ್ಳಿ?",
                                      "और प्याज?", "வெங்காயம்?", "What about my ragi?", "ragi"])
def test_a_crop_follow_up_is_carried_to_a_price_and_never_to_a_forecast(dialogue, sentence):
    after_price = Sessions().get(None)
    dialogue.turn(after_price, "utterance", "What is the tomato price in Kolar today?", source="typed")
    reply = dialogue.turn(after_price, "utterance", sentence, source="typed")
    assert reply["state"] == "ANSWER" and reply["explain"]["route"]["rule"] == "carried", sentence
    assert reply["explain"]["service"] == "Mandi price"

    after_weather = Sessions().get(None)
    dialogue.turn(after_weather, "utterance", "Will it rain in Tumakuru this week?", source="typed")
    reply = dialogue.turn(after_weather, "utterance", sentence, source="typed")
    assert reply["state"] == "LISTEN" and reply["card"] is None, sentence
    assert reply["explain"]["route"]["rule"] == "no_topic"
    assert reply["say"]["en"] == "Please tell me the full question, and I will find the right service for you."
    assert "it names a crop, and a forecast has no crop" in " ".join(reply["explain"]["steps"])


@pytest.mark.parametrize("sentence", ["And tomorrow?", "Tomorrow?", "What about next week?", "tomorrow in Mandya",
                                      "ನಾಳೆ?", "और कल?", "நாளை?"])
def test_a_day_follow_up_is_carried_to_a_forecast_and_never_to_a_price(dialogue, sentence):
    session = Sessions().get(None)
    dialogue.turn(session, "utterance", "What is the tomato price in Kolar today?", source="typed")
    reply = dialogue.turn(session, "utterance", sentence, source="typed")
    assert reply["state"] == "LISTEN" and reply["card"] is None, sentence
    assert reply["explain"]["route"]["rule"] == "no_topic"
    assert "the app has no price for a later day" in " ".join(reply["explain"]["steps"])


# ------------------------------------------------------------------ "how much is tomato?" has no price word
HOW_MUCH = ["How much is tomato in Kolar?", "How much is tomato in Kolar today?", "tomato how much",
            "ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಎಷ್ಟು?", "कोलार में टमाटर कितने का है?", "கோலாரில் தக்காளி எவ்வளவு?",
            "tamatar kitne ka hai", "What does tomato cost in Kolar?"]


@pytest.mark.parametrize("sentence", HOW_MUCH)
def test_how_much_with_a_crop_is_a_weak_hint_of_a_price_so_the_app_asks_first(ask, sentence):
    reply = ask(sentence)
    assert reply["state"] == "CONFIRM" and reply["explain"]["route"]["rule"] == "weak", sentence
    assert reply["say"]["en"] == "Is this about Mandi price? Say yes or no."
    price = [row for row in reply["explain"]["ranking"]["rows"] if row["id"] == "price"][0]
    assert price["total"] == 1 and len(price["matched"]) == 1 and price["matched"][0]["weight"] == 1
    reply = ask("yes")
    assert reply["state"] in ("ANSWER", "ASK") and reply["explain"]["service"] == "Mandi price"


@pytest.mark.parametrize("sentence", HOW_MUCH)
def test_after_a_price_question_how_much_is_answered_without_asking(ask, sentence):
    ask("What is the onion price in Mandya today?")
    reply = ask(sentence)
    assert reply["state"] == "ANSWER" and reply["explain"]["route"]["rule"] == "backed", sentence
    assert reply["explain"]["service"] == "Mandi price"


@pytest.mark.parametrize("sentence", ["How much water does sugarcane need?", "ಕಬ್ಬಿಗೆ ಎಷ್ಟು ನೀರು ಬೇಕು",
                                      "गन्ने को कितना पानी चाहिए", "கரும்புக்கு எவ்வளவு தண்ணீர் தேவை",
                                      "How much seed for ragi?", "How much fertilizer for one acre of paddy?"])
def test_how_much_counts_for_nothing_when_the_sentence_says_more(ask, sentence):
    ask("What is the tomato price in Kolar today?")
    reply = ask(sentence)
    assert understand(sentence).scores == {}
    assert reply["state"] == "LISTEN" and reply["card"] is None, sentence
    assert reply["explain"]["route"]["rule"] == ("not_covered" if understand(sentence).topic else "no_source")
