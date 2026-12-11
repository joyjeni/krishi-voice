"""The sentences judge mode offers, and the five of the listening check, do what the list says they do."""
import pytest

from krishi_voice import catalogue as cat
from krishi_voice.examples import FIVE, TRY
from krishi_voice.languages import CODES
from krishi_voice.router import understand

SERVICE_BY_NAME = {v["name"]["en"]: k for k, v in cat.SERVICES.items()}


@pytest.mark.parametrize("lang", CODES)
def test_the_judge_list_from_top_to_bottom_does_what_it_says(dialogue, session, lang):
    dialogue.turn(session, "start")
    for item in TRY:
        reply = dialogue.turn(session, "utterance", item[lang], source="typed", new_question=True)
        chosen = SERVICE_BY_NAME.get(reply["explain"]["service"])
        assert (reply["state"], chosen) == (item["state"], item["service"]), (lang, item["id"], reply["say"]["en"])


def test_the_judge_list_shows_each_rule_once(dialogue, session):
    dialogue.turn(session, "start")
    said = {item["id"]: dialogue.turn(session, "utterance", item["en"], source="typed", new_question=True)["say"]["en"]
            for item in TRY}
    assert said["tomorrow"].startswith("Tumakuru, tomorrow")                   # the district was remembered
    assert said["insurance"].startswith("Your last question was about crop damage")
    assert said["two_services"] == "Is this about Pest and disease advisory or Crop insurance?"
    assert said["weak_hint"] == "Is this about Mandi price? Say yes or no."
    assert said["no_price"].startswith("Prices are not loaded in this prototype yet.")
    assert "For your safety, please take the medicine name and dose only from them." in said["dose"]
    assert said["other_language"].startswith("I work in Kannada, Hindi, Tamil, Telugu, Malayalam, Marathi and English for now.")
    assert said["one_word"] == "Is this about Weather and rain? Say yes or no."
    assert said["not_covered"].startswith("I share only checked answers. For questions about loans and subsidies,")
    assert said["nothing_fits"].startswith("For the right answer to this, please call the farmer helpline")
    assert said["two_districts"] == "Did you say Mandya or Mysuru?"


def test_the_list_is_well_formed():
    assert len({item["id"] for item in TRY}) == len(TRY) == 13
    for item in TRY:
        assert all(item[lang].strip() for lang in CODES) and item["shows"].strip() and not item["shows"].endswith(".")
    assert [item["id"] for item in FIVE] == ["rain", "ragi", "claim", "price", "armyworm"]


@pytest.mark.parametrize("item", FIVE, ids=[f["id"] for f in FIVE])
@pytest.mark.parametrize("lang", CODES)
def test_the_five_sentences_of_the_listening_check_are_read_as_stated(item, lang):
    reading = understand(item[lang])
    ranked = reading.ranked()
    assert ranked[0][0] == item["service"] and (len(ranked) == 1 or ranked[0][1] > ranked[1][1])
    assert (reading.district, reading.crop) == (item["district"], item["crop"])


@pytest.mark.parametrize("lang,rain,claim", [
    ("hi", "तुमकुरु, कल, 28 नवंबर 2026", "आपका पिछला सवाल फसल के नुकसान के बारे में था"),
    ("ta", "தும்கூர், நாளை, 28 நவம்பர் 2026", "உங்கள் முந்தைய கேள்வி பயிர் சேதம் பற்றியது"),
    ("kn", "ತುಮಕೂರು, ನಾಳೆ, 28 ನವೆಂಬರ್ 2026", "ನಿಮ್ಮ ಹಿಂದಿನ ಪ್ರಶ್ನೆ ಬೆಳೆ ಹಾನಿಯ ಬಗ್ಗೆ ಇತ್ತು"),
])
def test_the_follow_ups_of_the_list_lean_on_the_turn_before_in_each_language(dialogue, session, lang, rain, claim):
    dialogue.turn(session, "start")
    said = {item["id"]: dialogue.turn(session, "utterance", item[lang], source="typed", new_question=True)["say"][lang]
            for item in TRY[:4]}
    assert said["tomorrow"].startswith(rain)                   # the district of the rain question was remembered
    assert said["insurance"].startswith(claim)                 # the damage of the pest question was remembered
