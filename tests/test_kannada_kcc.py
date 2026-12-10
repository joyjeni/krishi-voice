"""Kannada questions written from real calls in the Kisan Call Centre records (data.gov.in).

tests/kannada_kcc_questions.json holds 36 questions in spoken Kannada. 35 come from Karnataka calls in
"Kisan Call Centre (KCC) - Transcripts of farmers queries & answers" on data.gov.in (the call id is in "kcc");
one (N8) was added to test a known limit. Each says what the app should do with it: answer from one service,
or say plainly that it has no checked source. docs/kannada_voice_test.md tells how they were tested by voice.
"""
import json
import os

import pytest

from krishi_voice import catalogue as cat
from krishi_voice.dialogue import Sessions
from krishi_voice.router import understand

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTIONS = json.load(open(os.path.join(HERE, "kannada_kcc_questions.json"), encoding="utf-8"))["questions"]


def _service(reply):
    route = reply["explain"]["route"] or {}
    return route.get("service")


def _name(key):
    return cat.SERVICES[key]["name"]["en"]


def test_the_set_covers_every_service_and_questions_with_no_source():
    kinds = {q["expect"] for q in QUESTIONS}
    assert kinds == {"weather", "price", "pmkisan", "insurance", "pest", "none"}
    assert len(QUESTIONS) == 36 and len({q["id"] for q in QUESTIONS}) == 36
    assert all(q["kcc"].isdigit() and q["kn"] and q["en"] for q in QUESTIONS)


@pytest.mark.parametrize("q", [q for q in QUESTIONS if q["expect"] != "none"], ids=lambda q: q["id"])
def test_a_question_a_service_covers_reaches_that_service(dialogue, q):
    session = Sessions().get(None)
    reply = dialogue.turn(session, "utterance", q["kn"], source="typed")
    assert _service(reply) == _name(q["expect"]), q["en"]
    assert reply["state"] in ("ANSWER", "ASK")
    if "then" in q:                                    # the app asked for the district; the farmer names it
        assert reply["state"] == "ASK"
        reply = dialogue.turn(session, "utterance", q["then"]["kn"], source="typed")
        assert reply["state"] == "ANSWER" and _service(reply) == _name(q["then"]["expect"])


@pytest.mark.parametrize("q", [q for q in QUESTIONS if q["expect"] == "none"], ids=lambda q: q["id"])
def test_a_question_no_service_covers_is_not_answered_by_one(dialogue, q):
    reply = dialogue.turn(Sessions().get(None), "utterance", q["kn"], source="typed")
    assert _service(reply) is None, q["en"]
    assert reply["state"] != "ANSWER" and reply["card"] is None


def test_the_pest_question_that_asks_for_a_medicine_names_no_chemical(dialogue):
    q = next(q for q in QUESTIONS if q["id"] == "D2")
    reply = dialogue.turn(Sessions().get(None), "utterance", q["kn"], source="typed")
    assert understand(q["kn"]).unsafe
    assert reply["say"]["en"].startswith("This is a pest or disease question. Please do not spray anything yet.")


# ---- the rules these questions led to

@pytest.mark.parametrize("sentence, service", [
    ("ಇವತ್ತು ಕೆಂಪು ಅಡಿಕೆ ಧಾರಣೆ ಎಷ್ಟು?", "price"), ("adike dharane eshtu", "price"),
    ("ಭತ್ತದಲ್ಲಿ ಕಾಂಡ ಕೊರಕದ ಕಾಟ ಜಾಸ್ತಿ ಆಗಿದೆ.", "pest"), ("stem borer in my paddy", "pest"),
    ("ಸೇವಂತಿಗೆ ನಂಜು ಬಂದಿದೆ", "pest"), ("yellow mosaic virus in my crop", "pest"),
    ("ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆಗೆ ಹೆಸರು ನೋಂದಾಯಿಸೋದು ಹೇಗೆ?", "insurance"), ("fasal bhima yojana enrollment", "insurance"),
    # as Chrome's Kannada speech recognition wrote them in the voice test of 4 Dec 2026
    ("ಫಸಲ್ ಭೀಮಾ ಯೋಜನೆಗೆ", "insurance"), ("ಪಿಎನ್ ಕಿಸಾನ್ ಪಲಾನುಭವಿ ಸ್ಟೇಟಸ್ ಹೇಗೆ ನೋಡುವುದು", "pmkisan"),
    ("ಹಾಸನ್ ಭೀಮ ಯೋಜನೆಗೆ ಹೆಸರು ನೊಂದಾಯಿಸೋದು ಹೇರಿ", "insurance"), ("ನನಗೆ ಪಿಎನ್ ಕಿಸಾನ್ ಕಂತಿನ ಹಣ ಬಂದಿಲ್ಲ ಯಾಕೆ", "pmkisan"),
    ("ಪಿ ಎಂ ಕಿಸಾನ್ 18ನೇ ಕಂತು ಯಾವಾಗ ಬರುತ್ತೆ", "pmkisan"), ("ಹೋದ ವರ್ಷದ ಬೆಳೆ ಬಿಮೆ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ", "insurance"),
])
def test_words_farmers_use_that_the_lists_did_not_have(sentence, service):
    best, score = understand(sentence).ranked()[0]
    assert best == service and score >= 2


@pytest.mark.parametrize("sentence", [
    "ಬೆಳೆ ಹಾನಿ ಪರಿಹಾರ ಹಣ ಯಾವಾಗ ಬರುತ್ತೆ?", "When will the compensation for crop loss come?",
    "फसल के नुकसान का मुआवज़ा कब मिलेगा", "பயிர் இழப்பீடு எப்போது கிடைக்கும் நஷ்டம்",
])
def test_loss_and_compensation_words_alone_do_not_get_an_insurance_answer(dialogue, sentence):
    """They ask about the state's relief for crop loss. Without a word such as insurance, the app says it
    cannot answer that. It does not offer the pest line or the insurance line."""
    reading = understand(sentence)
    assert reading.scores["insurance"] == 1 and len(reading.held["insurance"]) >= 2 and reading.topic == "relief"
    reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
    assert reply["state"] == "LISTEN" and _service(reply) is None and reply["card"] is None
    assert reply["explain"]["route"]["rule"] == "not_covered"
    assert reply["say"]["en"].startswith("I share only checked answers. For questions about relief for crop loss,")


@pytest.mark.parametrize("sentence", ["My crop has damage and loss", "ನನ್ನ ಬೆಳೆ ಹಾನಿ ಆಗಿ ನಷ್ಟ ಆಗಿದೆ"])
def test_loss_words_with_no_word_for_a_payment_still_get_a_question_first(dialogue, sentence):
    reading = understand(sentence)
    assert reading.topic is None and reading.scores["insurance"] == 1
    reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
    assert reply["state"] in ("CONFIRM", "ASK") and _service(reply) is None
    assert "matched only weak words" in " ".join(reply["explain"]["steps"])


@pytest.mark.parametrize("sentence", ["ಟೊಮೆಟೊ ಎಲೆ ಚುಕ್ಕೆ ರೋಗಕ್ಕೆ ಪರಿಹಾರ ಏನು?", "ಬೆಳೆ ವಿಮೆ ಪರಿಹಾರ ಹಣ ಯಾವಾಗ ಬರುತ್ತದೆ?"])
def test_a_clear_question_with_a_word_for_relief_in_it_is_still_answered(dialogue, sentence):
    """ಪರಿಹಾರ also means a remedy, and an insurance payment is also called ಪರಿಹಾರ."""
    reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
    assert reply["state"] == "ANSWER" and _service(reply) in (_name("pest"), _name("insurance"))


@pytest.mark.parametrize("sentence", [
    "ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಸ್ಟೇಟಸ್ ಹೇಗೆ ತಿಳ್ಕೊಳ್ಳೋದು?", "When can I claim crop insurance?", "bima claim kab milega",
    "My crop is damaged, can I claim insurance?",
])
def test_a_strong_insurance_word_still_gets_the_insurance_answer(dialogue, sentence):
    assert not understand(sentence).held
    reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
    assert reply["state"] == "ANSWER" and _service(reply) == _name("insurance")


@pytest.mark.parametrize("sentence, crop", [
    ("How much rain does ragi need?", "ragi"), ("How much rainfall is needed for ragi?", "ragi"),
    ("How much rain does a ragi crop need to grow?", "ragi"), ("ರಾಗಿಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು?", "ragi"),
    ("ರಾಗಿ ಬೆಳೆಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು", "ragi"), ("ragi ge eshtu male beku", "ragi"),
    ("ರಾಗಿ ಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು", "ragi"),                    # as speech recognition wrote it: the ending apart
    ("रागी को कितनी बारिश चाहिए", "ragi"), ("ராகிக்கு எவ்வளவு மழை தேவை", "ragi"),
    ("How much rain does sugarcane need?", "sugarcane"),
])
def test_how_much_rain_a_crop_needs_is_a_crop_question_not_a_forecast(dialogue, sentence, crop):
    reading = understand(sentence)
    assert "weather" not in reading.scores and reading.set_aside["weather"]
    reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
    assert reply["explain"]["route"]["rule"] == "no_source" and _service(reply) is None
    assert reply["say"]["en"].startswith("I share only checked answers. For this question about %s," % crop)
    assert "set aside" in " ".join(reply["explain"]["steps"])


@pytest.mark.parametrize("sentence", [
    "How much rain will we get? My ragi needs water", "How much rain in Kolar? My ragi needs it",
    "How much rain tomorrow? ragi needs water", "Will it rain? My tomato needs water",
    "ಚಿತ್ರದುರ್ಗದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ? ರಾಗಿಗೆ ನೀರು ಹಾಯಿಸಬೇಕು.", "ರಾಗಿಗೆ ಮಳೆ ಬೇಕು, ಈ ವಾರ ಎಷ್ಟು ಮಳೆ ಬರುತ್ತೆ?",
    "ದಾವಣಗೆರೆಯಲ್ಲಿ ಮೆಕ್ಕೆಜೋಳ ಬಿತ್ತನೆಗೆ ಮಳೆ ಸಾಕಾಗುತ್ತಾ?",
])
def test_a_forecast_question_that_mentions_a_crop_is_still_a_forecast_question(dialogue, sentence):
    reading = understand(sentence)
    assert reading.scores.get("weather", 0) >= 2 and not reading.set_aside
    reply = dialogue.turn(Sessions().get(None), "utterance", sentence, source="typed")
    assert _service(reply) == _name("weather")
