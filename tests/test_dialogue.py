"""The conversation, turn by turn. The forecast used here is test data (see conftest.py)."""
import re

import pytest

from krishi_voice import catalogue as cat
from krishi_voice.languages import CODES

HELPLINE = cat.HELPLINE_NUMBER


def ids(items):
    return [i["id"] for i in items]


# --------------------------------------------------------------------------- the one core journey
def test_the_core_journey_rain_then_pest_then_insurance(dialogue, session, hear):
    hello = dialogue.turn(session, "start")
    assert hello["state"] == "GREET" and "Tell me your problem" in hello["say"]["en"]

    rain = hear("Will it rain in Tumakuru this week?", 0.93)
    assert hear.check["say"]["en"] == ("I understood this: you want the rain forecast for Tumakuru district for "
                                       "the coming days. Is that right? Say yes or no.")
    assert rain["state"] == "ANSWER"
    assert rain["card"]["answer"]["en"] == ("Tumakuru, next 7 days: rain is forecast on 3 of them, about 18 "
                                            "millimetres in total. The wettest day is 29 November 2026.")
    assert rain["card"]["source"]["en"] == "Source: Open-Meteo forecast, 27 November 2026, 14:05 IST"
    assert rain["say"]["en"].endswith("Do you have another question?")
    assert "ತುಮಕೂರು" in rain["card"]["answer"]["kn"]

    pest = hear("My ragi leaves are turning yellow with dry patches", 0.91)
    assert pest["card"]["service"]["en"] == "Pest and disease advisory"
    assert "Please do not spray anything yet" in pest["card"]["answer"]["en"]

    claim = hear("When can I claim crop insurance?", 0.95)
    assert hear.check["say"]["en"].startswith("I understood this: your question is about crop insurance.")
    assert claim["card"]["service"]["en"] == "Crop insurance"
    assert claim["card"]["answer"]["en"].startswith("Your last question was about crop damage")
    assert session.district == "tumakuru" and session.crop == "ragi" and session.last_service == "insurance"


def test_insurance_without_an_earlier_damage_question_has_no_such_line(ask):
    claim = ask("When can I claim crop insurance?")
    assert claim["card"]["answer"]["en"].startswith("Crop insurance claims go through")


def test_every_answer_names_its_source_in_every_language(ask):
    for sentence in ("Will it rain in Tumakuru this week?", "There is armyworm on my maize",
                     "When can I claim crop insurance?", "pm kisan installment not received",
                     "What is the tomato price in Kolar today?", "farmer helpline number"):
        reply = ask(sentence)
        assert reply["card"]["source"]["en"].startswith("Source: ")
        assert reply["card"]["source"]["kn"].startswith("ಮೂಲ: ")
        assert reply["card"]["source"]["hi"].startswith("स्रोत: ")
        assert reply["card"]["source"]["ta"].startswith("மூலம்: ")
        assert "Source: " in reply["say"]["en"]


# --------------------------------------------------------------------------- said back before a spoken answer
def test_a_spoken_question_is_said_back_as_the_app_understood_it_before_it_is_answered(ask, session):
    back = ask("My ragi leaves are turning yellow", 0.7)
    assert back["state"] == "CONFIRM" and ids(back["options"]) == ["yes", "no"] and back["card"] is None
    assert back["say"]["en"] == ("I understood this: your ragi crop has a pest or disease problem. Is that right? "
                                 "Say yes or no.")
    assert back["say"]["kn"] == ("ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನಿಮ್ಮ ರಾಗಿ ಬೆಳೆಗೆ ಕೀಟ ಅಥವಾ ರೋಗದ ಸಮಸ್ಯೆ ಇದೆ. ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ "
                                 "ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.")
    yes = ask("ಹೌದು", 0.9)
    assert yes["state"] == "ANSWER" and yes["card"]["service"]["en"] == "Pest and disease advisory"
    assert yes["heard"] == "My ragi leaves are turning yellow"


@pytest.mark.parametrize("confidence", [0.5, 0.72, 0.9, 0.99, None])
def test_the_check_does_not_depend_on_the_browsers_confidence(dialogue, session, confidence):
    back = dialogue.turn(session, "utterance", "Will it rain in Kolar tomorrow?", confidence=confidence, source="mic")
    assert back["state"] == "CONFIRM" and back["card"] is None
    assert back["say"]["en"] == ("I understood this: you want tomorrow's rain forecast for Kolar district. Is that "
                                 "right? Say yes or no.")


def test_the_check_names_the_crop_and_the_district_of_a_price_question(dialogue, session, price_file, ask):
    price_file.write_text("market,crop,date,price_rs_per_quintal\nkolar,tomato,2026-11-27,1850\n", encoding="utf-8")
    back = ask("ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?", 0.85)
    assert back["say"]["en"] == ("I understood this: you want the mandi price of tomato in Kolar district. Is that "
                                 "right? Say yes or no.")
    assert back["say"]["kn"].startswith("ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನಿಮಗೆ ಕೋಲಾರ ಜಿಲ್ಲೆಯಲ್ಲಿ ಟೊಮೆಟೊ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಬೇಕು.")
    assert "1850" in ask("ಹೌದು", 0.9)["card"]["answer"]["en"]


def test_a_no_drops_what_the_app_took_from_that_question(ask, session, hear):
    hear("Will it rain in Tumakuru this week?")
    assert session.district == "tumakuru"
    back = ask("Will it rain in Mandya this week?", 0.9)        # say the farmer said Tumakuru and Mandya was heard
    assert "Mandya" in back["say"]["en"] and session.district == "mandya"
    no = ask("ಇಲ್ಲ", 0.9)
    assert no["card"] is None and no["state"] == "LISTEN"
    assert session.district == "tumakuru" and session.origins["district"]["turn"] == 1
    assert "is dropped" in no["explain"]["steps"][-1]
    assert hear("and tomorrow?")["card"]["answer"]["en"].startswith("Tumakuru, tomorrow")


def test_a_longer_yes_that_agrees_is_a_yes_and_one_that_names_another_place_is_a_new_question(ask):
    ask("Will it rain in Kolar this week?", 0.9)
    assert ask("yes tell me about the rain in Kolar", 0.9)["state"] == "ANSWER"
    ask("Will it rain in Kolar this week?", 0.9)
    other = ask("yes tell me about the rain in Mandya", 0.9)
    assert other["state"] == "CONFIRM" and "Mandya district" in other["say"]["en"]


def test_a_yes_that_names_another_district_or_crop_is_not_taken_as_a_yes(ask):
    first = ask("Will it rain in Kolar this week?", 0.9)
    again = ask("yes Mandya", 0.9)
    assert again["state"] == "CONFIRM" and again["card"] is None and again["say"] == first["say"]
    assert ask("yes Kolar", 0.9)["card"]["answer"]["en"].startswith("Kolar, next 7 days")


def test_a_new_question_at_the_check_takes_the_place_of_the_old_one(ask, session):
    ask("Will it rain in Kolar this week?", 0.9)
    back = ask("There is armyworm on my maize", 0.9)
    assert back["say"]["en"].startswith("I understood this: your maize crop has a pest or disease problem.")
    assert session.district is None                              # Kolar was never confirmed
    assert ask("yes", 0.9)["card"]["service"]["en"] == "Pest and disease advisory"


def test_something_that_is_neither_yes_nor_no_gets_the_check_again(ask):
    first = ask("Will it rain in Kolar this week?", 0.9)
    again = ask("hmm what", 0.9)
    assert again["state"] == "CONFIRM" and again["say"] == first["say"] and ids(again["options"]) == ["yes", "no"]


def test_one_word_is_never_answered_straight_away(ask, dialogue, session):
    for word, service in (("rain", "Weather and rain"), ("ಮಳೆ", "Weather and rain"), ("insurance", "Crop insurance"),
                          ("ಬೆಲೆ", "Mandi price"), ("बीमा", "Crop insurance"), ("பூச்சி", "Pest and disease advisory")):
        for confidence in (None, 0.95):                          # typed, and heard
            reply = dialogue.turn(session, "utterance", word, confidence=confidence,
                                  source="mic" if confidence else "typed", new_question=True)
            assert reply["state"] == "CONFIRM" and reply["card"] is None, word
            assert reply["say"]["en"] == "Is this about %s? Say yes or no." % service, word
            assert reply["explain"]["route"]["rule"] == "one_word"
    assert ask("yes")["state"] == "ANSWER"                        # the last one: the pest line


def test_one_spoken_word_then_yes_then_the_district_is_still_said_back(ask):
    assert ask("ಮಳೆ", 0.9)["say"]["en"] == "Is this about Weather and rain? Say yes or no."
    assert ask("ಹೌದು", 0.9)["say"]["en"].startswith("Which district are you in? Say the name with the word district.")
    back = ask("ಕೋಲಾರ", 0.9)
    assert back["state"] == "CONFIRM" and "rain forecast for Kolar district" in back["say"]["en"]
    assert ask("ಹೌದು", 0.9)["card"]["answer"]["en"].startswith("Kolar, next 7 days")


def test_a_one_word_follow_up_is_still_carried_over(ask, hear):
    ask("Will it rain in Tumakuru this week?")
    assert ask("tomorrow?")["card"]["answer"]["en"].startswith("Tumakuru, tomorrow")
    assert hear("Mandya?")["card"]["answer"]["en"].startswith("Mandya, next 7 days")
    assert "rain forecast for Mandya district" in hear.check["say"]["en"]


def test_a_yes_to_is_this_about_x_is_not_asked_a_second_time_when_the_answer_uses_nothing_else(ask):
    assert ask("I want to claim", 0.9)["say"]["en"] == "Is this about Crop insurance? Say yes or no."
    yes = ask("yes", 0.9)
    assert yes["state"] == "ANSWER" and yes["card"]["service"]["en"] == "Crop insurance"
    assert "does not ask a second time" in " ".join(yes["explain"]["steps"])


def test_a_question_asked_by_taps_alone_is_not_said_back(dialogue, session):
    dialogue.turn(session, "button", choice="service:weather")
    assert dialogue.turn(session, "button", choice="district:hassan")["state"] == "ANSWER"


def test_a_reply_that_gives_no_answer_is_not_held_back_by_the_check(ask):
    assert ask("What is the tomato price in Kolar today?", 0.9)["card"]["answer"]["en"].startswith(
        "Prices are not loaded in this prototype yet.")
    assert ask("How do I grow arecanut?", 0.9)["say"]["en"].startswith(
        "I share only checked answers. For this question about arecanut,")
    assert ask("Which fertilizer for my groundnut?", 0.9)["say"]["en"].startswith(
        "I share only checked answers. For questions about fertilizer and nutrients,")


def test_no_confidence_from_the_browser_is_said_back_too(dialogue, session):
    back = dialogue.turn(session, "utterance", "rain in Kolar", confidence=None, source="mic")
    assert back["state"] == "CONFIRM"
    yes = dialogue.turn(session, "button", choice="yes")
    assert yes["state"] == "ANSWER" and "Kolar" in yes["card"]["answer"]["en"]


def test_typed_or_dictated_text_is_not_said_back(ask):
    assert ask("rain in Kolar", typed=True)["state"] == "ANSWER"


def test_no_then_no_again_brings_up_the_four_buttons(ask):
    ask("rain in Kolar", 0.6)
    first = ask("no", 0.9)
    assert first["say"]["en"] == ("Thank you for telling me. Please say your question again, with the name "
                                  "of the crop and the district.") and first["buttons"] == []
    ask("rain in Kolar", 0.6)
    second = ask("ಇಲ್ಲ", 0.9)
    assert second["state"] == "BUTTONS"
    assert ids(second["buttons"]) == ["service:weather", "service:pest", "service:price", "service:insurance"]
    assert second["helpline"] == HELPLINE


def test_not_right_at_the_check_is_a_no_and_never_a_yes(ask):
    for said in ("not right", "ಸರಿಯಿಲ್ಲ"):
        assert ask("rain in Kolar", 0.6)["state"] == "CONFIRM"
        reply = ask(said, 0.9)
        assert reply["card"] is None and reply["state"] in ("LISTEN", "BUTTONS"), said


# --------------------------------------------------------------------------- the eight failure cases of the plan
def test_case_1_unclear_speech_is_asked_again_slowly_once(ask):
    slow = ask("ragi yellow leaves", 0.3)
    assert slow["say"]["en"] == "Please say it again, slowly." and slow["card"] is None
    again = ask("ragi yellow leaves", 0.3)           # still unclear: read it, and say back what was understood
    assert again["state"] == "CONFIRM"


def test_case_2_another_language_gets_a_clear_message_and_the_helpline(ask):
    reply = ask("আমার ফসলে পোকা লেগেছে")                    # Bengali, which the app does not serve yet
    assert reply["say"]["en"].startswith("I work in Kannada, Hindi, Tamil, Telugu, Malayalam, Marathi and English for now.")
    assert "कन्नड़, हिंदी, तमिल, तेलुगु, मलयालम, मराठी और अंग्रेज़ी" in reply["say"]["hi"]
    assert "கன்னடம், இந்தி, தமிழ், தெலுங்கு, மலையாளம், மராத்தி, ஆங்கிலம்" in reply["say"]["ta"]
    assert reply["helpline"] == HELPLINE and reply["card"] is None


def test_case_3_no_data_means_no_price_is_spoken(ask):
    reply = ask("What is the tomato price in Kolar today?")
    assert reply["card"]["answer"]["en"].startswith("Prices are not loaded in this prototype yet.")
    assert not re.search(r"\d+ rupees", reply["say"]["en"])
    assert reply["helpline"] == HELPLINE


def test_case_4_network_failure_is_said_plainly(ask, weather):
    weather.down = True
    reply = ask("Will it rain in Tumakuru this week?")
    assert reply["card"]["answer"]["en"] == ("The weather forecast is not available just now. Please ask again in "
                                             "a little while.")
    assert "millimetres" not in reply["say"]["en"]


def test_case_5_an_ambiguous_request_is_asked_about_not_guessed(ask, dialogue, session):
    reply = ask("my crop is damaged")
    assert reply["state"] == "ASK"
    assert reply["say"]["en"] == "Is this about Pest and disease advisory or Crop insurance?"
    assert ids(reply["options"]) == ["service:pest", "service:insurance"]
    spoken = ask("insurance")
    assert spoken["card"]["service"]["en"] == "Crop insurance" and spoken["heard"] == "my crop is damaged"


def test_case_6_a_follow_up_with_nothing_before_it(ask):
    reply = ask("and tomorrow?")
    assert reply["say"]["en"] == "Please tell me the full question, and I will find the right service for you."


def test_case_6b_a_follow_up_after_a_weather_answer_uses_it(ask):
    ask("Will it rain in Tumakuru this week?")
    tomorrow = ask("and tomorrow?")
    assert tomorrow["card"]["answer"]["en"] == ("Tumakuru, tomorrow, 28 November 2026: about 4.2 millimetres of "
                                                "rain is forecast. Chance of rain: 60 percent.")
    other = ask("what about Mandya")
    assert other["card"]["answer"]["en"].startswith("Mandya, next 7 days")


def test_case_7_no_chemical_name_and_no_dose_ever(ask):
    reply = ask("which pesticide should I spray on ragi and what dose")
    answer = reply["card"]["answer"]["en"]
    assert "For your safety, please take the medicine name and dose only from them." in answer
    assert not re.search(r"\d", answer)              # no number of any kind in a pest answer
    bare = ask("which medicine, what dose")          # no pest word at all: still the same safe answer
    assert "For your safety, please take the medicine name and dose only from them." in bare["card"]["answer"]["en"]


def test_case_8_when_the_source_is_missing_the_card_says_so(ask, weather):
    weather.down = True
    assert "no checked source for this yet" in ask("rain in Hassan")["card"]["source"]["en"]
    assert "no checked source for this yet" in ask("tomato price in Kolar")["card"]["source"]["en"]


# --------------------------------------------------------------------------- silence, not sure, buttons
def test_silence_twice_brings_up_the_buttons_and_a_tap_answers(dialogue, session):
    first = dialogue.turn(session, "silence")
    assert first["say"]["en"] == "Please say it once more, from a quieter place if you can."
    second = dialogue.turn(session, "silence")
    assert second["state"] == "BUTTONS" and len(second["buttons"]) == 4
    asked = dialogue.turn(session, "button", choice="service:weather")
    assert asked["say"]["en"].startswith("Which district are you in? Say the name with the word district.") and len(asked["options"]) == len(cat.DISTRICTS)
    answer = dialogue.turn(session, "button", choice="district:hassan")
    assert answer["card"]["answer"]["en"].startswith("Hassan, next 7 days")
    assert answer["buttons"] == []                   # the buttons go away once the farmer is served


def test_when_nothing_fits_the_app_says_so_and_gives_the_helpline(ask):
    reply = ask("Where do I get my land papers?")
    assert reply["say"]["en"] == ("For the right answer to this, please call the farmer helpline on 1800-180-1551. "
                                  "They will be glad to help.")
    assert reply["helpline"] == HELPLINE and reply["card"] is None


def test_a_topic_no_service_covers_is_named_and_not_answered(ask):
    reply = ask("I want a loan for a new tractor")
    assert reply["say"]["en"] == ("I share only checked answers. For questions about loans and subsidies, please "
                                  "call the farmer helpline on 1800-180-1551. They will be glad to help.")
    assert reply["say"]["kn"].startswith("ನಾನು ಪರಿಶೀಲಿಸಿದ ಉತ್ತರಗಳನ್ನು ಮಾತ್ರ ಹೇಳುತ್ತೇನೆ. ಸಾಲ ಮತ್ತು ಸಹಾಯಧನ ಬಗ್ಗೆ ಇರುವ "
                                         "ಪ್ರಶ್ನೆಗಳಿಗೆ")
    assert reply["helpline"] == HELPLINE and reply["card"] is None and reply["state"] == "LISTEN"


def test_a_weak_hint_is_checked_with_the_farmer_first(ask):
    reply = ask("I want to sell my tomato")
    assert reply["say"]["en"] == "Is this about Mandi price? Say yes or no."
    assert ask("no")["helpline"] == HELPLINE


def test_fewer_than_three_words_with_no_meaning_is_asked_again_once(ask):
    assert ask("hello")["say"]["en"] == "Please say it again, slowly."
    assert ask("hello")["say"]["en"].startswith("For the right answer to this")


def test_weather_asks_for_the_district_and_remembers_it(ask, session):
    asked = ask("Will it rain this week?")
    assert asked["say"]["en"].startswith("Which district are you in? Say the name with the word district.")
    answer = ask("ಮೈಸೂರು")
    assert answer["card"]["answer"]["en"].startswith("Mysuru, next 7 days") and session.district == "mysuru"
    assert ask("rain tomorrow?")["card"]["answer"]["en"].startswith("Mysuru, tomorrow")


def test_a_district_the_app_does_not_know(ask):
    ask("Will it rain this week?")
    reply = ask("Paris")
    # 31 names are too many to read aloud, so the app asks again and offers them as buttons, in A to Z order.
    assert reply["say"]["en"] == "Please tell me the district once more, or tap it in the list."
    assert len(reply["options"]) == len(cat.DISTRICTS) == 31
    labels = [option["label"]["en"] for option in reply["options"]]
    assert labels == sorted(labels) and labels[:3] == ["Bagalkote", "Ballari", "Belagavi"]


def test_two_districts_are_offered_as_a_choice(ask, dialogue, session):
    reply = ask("rain in Mandya or Mysuru")
    assert reply["say"]["en"] == "Did you say Mandya or Mysuru?"
    assert ids(reply["options"]) == ["district:mandya", "district:mysuru"]
    assert dialogue.turn(session, "button", choice="district:mandya")["card"]["answer"]["en"].startswith("Mandya")


# --------------------------------------------------------------------------- prices from the owner's file
def test_price_is_read_from_the_file_and_dated(ask, price_file):
    price_file.write_text("market,crop,date,price_rs_per_quintal\nKolar,tomato,2026-11-27,1650\n"
                          "Mandya,tomato,2026-11-20,1400\n", encoding="utf-8")
    today = ask("What is the tomato price in Kolar today?")
    assert today["card"]["answer"]["en"] == ("tomato in Kolar market: 1650 rupees per quintal, reported on "
                                             "27 November 2026.")
    assert "row dated 27 November 2026" in today["card"]["source"]["en"]
    old = ask("tomato price in Mandya")
    assert old["card"]["answer"]["en"].startswith("The latest tomato price for Mandya market is 1400 rupees")
    assert "20 November 2026" in old["card"]["answer"]["en"]
    none = ask("ragi price in Hassan")
    assert none["card"]["answer"]["en"].startswith("There is no ragi price report for Hassan district yet.")


def test_price_asks_for_what_it_needs(ask, price_file):
    price_file.write_text("market,crop,date,price_rs_per_quintal\nKolar,onion,2026-11-27,2100\n", encoding="utf-8")
    assert ask("what is the mandi rate")["say"]["en"] == "Which crop?"
    assert ask("onion")["say"]["en"].startswith("Which district are you in? Say the name with the word district.")
    assert "2100 rupees" in ask("Kolar")["card"]["answer"]["en"]


# --------------------------------------------------------------------------- housekeeping
def test_start_over_forgets_the_farmer_but_keeps_the_test_log(dialogue, session, ask):
    ask("Will it rain in Tumakuru this week?")
    dialogue.turn(session, "start")
    assert session.district is None and session.last_service is None
    assert [t["outcome"] for t in session.log] == ["weather for tumakuru", "start"]


def test_the_log_records_what_was_heard_and_what_was_chosen(ask, session):
    ask("There is armyworm on my maize", 0.88)
    row = session.log[-1]
    assert (row["heard"], row["confidence"], row["service"], row["input"]) == \
           ("There is armyworm on my maize", 0.88, "pest", "mic")


def test_every_reply_is_in_every_language(dialogue, session, ask):
    replies = [dialogue.turn(session, "start"), ask("rain in Kolar", 0.6), ask("yes"), ask("my crop is damaged"),
               ask("pest"), dialogue.turn(session, "silence"), dialogue.turn(session, "silence")]
    script = {"kn": "[\u0c80-\u0cff]", "hi": "[\u0900-\u097f]", "ta": "[\u0b80-\u0bff]"}
    for reply in replies:
        for part in [reply["say"], reply["message"]] + [o["label"] for o in reply["options"] + reply["buttons"]]:
            assert set(part) == set(CODES)
        for lang, letters in script.items():
            assert re.search(letters, reply["say"][lang]), lang
            assert not re.search(letters, reply["say"]["en"].replace(reply["heard"] or "", "")), lang


# --------------------------------------------------------------------------- the same journey in Hindi and Tamil
def test_the_core_journey_in_hindi(dialogue, session, ask, hear):
    assert dialogue.turn(session, "start")["say"]["hi"] == "नमस्ते। अपनी समस्या बताइए। बोलिए, या बॉक्स में टाइप कीजिए।"
    rain = hear("क्या इस हफ़्ते तुमकुरु में बारिश होगी?", 0.93, yes="हाँ")
    assert hear.check["say"]["hi"] == ("मैंने यह समझा: आपको तुमकुरु ज़िले के आने वाले दिनों का बारिश का पूर्वानुमान चाहिए। "
                                       "क्या यह सही है? हाँ या नहीं बोलिए।")
    assert rain["card"]["answer"]["hi"] == ("तुमकुरु: अगले 7 दिनों में से 3 दिन बारिश का पूर्वानुमान है, कुल लगभग 18 "
                                            "मिलीमीटर। सबसे ज़्यादा बारिश 29 नवंबर 2026 को।")
    assert rain["card"]["source"]["hi"] == "स्रोत: ओपन-मीटियो पूर्वानुमान, 27 नवंबर 2026, 14:05"
    assert rain["card"]["service"]["hi"] == "मौसम और बारिश" and rain["say"]["hi"].endswith("क्या आपका कोई और सवाल है?")
    assert hear("और कल?", yes="हाँ")["card"]["answer"]["hi"].startswith("तुमकुरु, कल, 28 नवंबर 2026: लगभग 4.2 मिलीमीटर")
    assert hear.check["say"]["hi"].startswith("मैंने यह समझा: आपको तुमकुरु ज़िले का कल का बारिश का पूर्वानुमान चाहिए।")

    back = ask("मेरी रागी के पत्ते पीले पड़ रहे हैं", 0.7)              # said back as understood
    assert back["state"] == "CONFIRM"
    assert back["say"]["hi"] == ("मैंने यह समझा: आपकी रागी की फसल में कीट या रोग की समस्या है। क्या यह सही है? हाँ या नहीं "
                                 "बोलिए।")
    assert [o["label"]["hi"] for o in back["options"]] == ["हाँ", "नहीं"]
    pest = ask("हाँ", 0.9)
    assert pest["card"]["service"]["hi"] == "कीट और रोग सलाह" and "कृपया अभी कुछ भी न छिड़किए" in pest["card"]["answer"]["hi"]

    claim = hear("फसल बीमा का क्लेम कब कर सकते हैं?", 0.95, yes="हाँ")
    assert claim["card"]["answer"]["hi"].startswith("आपका पिछला सवाल फसल के नुकसान के बारे में था")
    assert (session.district, session.crop, session.last_service) == ("tumakuru", "ragi", "insurance")
    assert claim["remembered"][0]["hi"] == "तुमकुरु" and claim["remembered"][1]["hi"] == "रागी"


def test_the_core_journey_in_tamil(dialogue, session, ask, hear):
    assert dialogue.turn(session, "start")["say"]["ta"].startswith("வணக்கம். உங்கள் பிரச்சினையைச் சொல்லுங்கள்.")
    rain = hear("இந்த வாரம் தும்கூரில் மழை பெய்யுமா?", 0.93, yes="ஆம்")
    assert hear.check["say"]["ta"] == ("நான் புரிந்துகொண்டது: உங்களுக்கு தும்கூர் மாவட்டத்தின் வரும் நாட்களுக்கான மழை "
                                       "முன்னறிவிப்பு வேண்டும். இது சரியா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.")
    assert rain["card"]["answer"]["ta"] == ("தும்கூர்: அடுத்த 7 நாட்களில் 3 நாள் மழை பெய்யும் என்று முன்னறிவிப்பு "
                                            "உள்ளது, மொத்தம் சுமார் 18 மில்லிமீட்டர். அதிக மழை 29 நவம்பர் 2026 அன்று.")
    assert rain["card"]["source"]["ta"] == "மூலம்: ஓபன்-மீட்டியோ முன்னறிவிப்பு, 27 நவம்பர் 2026, 14:05"
    assert rain["card"]["service"]["ta"] == "வானிலை மற்றும் மழை"
    assert hear("நாளை?", yes="ஆமாம்")["card"]["answer"]["ta"].startswith("தும்கூர், நாளை, 28 நவம்பர் 2026: சுமார் 4.2 "
                                                                      "மில்லிமீட்டர்")

    back = ask("என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன", 0.7)
    assert back["state"] == "CONFIRM"
    assert back["say"]["ta"].startswith("நான் புரிந்துகொண்டது: உங்கள் ராகி பயிரில் பூச்சி அல்லது நோய் பிரச்சனை உள்ளது.")
    assert ask("சரியில்லை", 0.9)["say"]["ta"].startswith("சொன்னதற்கு நன்றி.")      # "not right"
    assert ask("என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன", 0.7)["state"] == "CONFIRM"
    pest = ask("ஆமாம்", 0.9)
    assert pest["card"]["service"]["ta"] == "பூச்சி மற்றும் நோய் ஆலோசனை"
    assert "இப்போது எதையும் தெளிக்க வேண்டாம்" in pest["card"]["answer"]["ta"]

    claim = hear("பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்?", 0.95, yes="ஆம்")
    assert claim["card"]["answer"]["ta"].startswith("உங்கள் முந்தைய கேள்வி பயிர் சேதம் பற்றியது")
    assert (session.district, session.crop, session.last_service) == ("tumakuru", "ragi", "insurance")


def test_the_district_can_be_given_in_any_of_the_languages(ask, session):
    for answer, district in (("मैसूरु", "mysuru"), ("ஹாசன்", "hassan"), ("ಕೋಲಾರ", "kolar"), ("Mandya", "mandya")):
        session.forget()
        assert ask("Will it rain this week?")["state"] == "ASK"
        assert ask(answer)["state"] == "ANSWER" and session.district == district, answer


def test_the_refusal_follows_a_request_for_a_chemical_in_hindi_and_tamil(ask):
    hindi = ask("कौन सा कीटनाशक छिड़कूँ, और कितनी मात्रा?")["card"]["answer"]
    assert hindi["hi"].endswith("आपकी सुरक्षा के लिए, कृपया दवा का नाम और मात्रा सिर्फ़ उन्हीं से लीजिए।")
    tamil = ask("எந்தப் பூச்சிக்கொல்லி தெளிக்க வேண்டும், எவ்வளவு அளவு?")["card"]["answer"]
    assert tamil["ta"].endswith("உங்கள் பாதுகாப்புக்காக, தயவுசெய்து மருந்தின் பெயரையும் அளவையும் அவர்களிடமிருந்து "
                               "மட்டுமே பெறுங்கள்.")
    for answer in (hindi, tamil):
        assert not re.search(r"\d", "".join(answer.values()))          # no number of any kind, in any language


def test_a_word_for_an_amount_alone_is_not_taken_for_a_pest_question(ask):
    reply = ask("पानी की मात्रा कितनी हो")                      # "how much water should there be"
    assert reply["card"] is None and reply["say"]["en"].startswith("For the right answer to this")
    inside = ask("मेरे धान में कीड़े हैं, दवा की मात्रा क्या हो")       # inside a pest question it brings the refusal
    assert "For your safety, please take the medicine name and dose only from them." in inside["card"]["answer"]["en"]


def test_what_the_app_says_back_is_a_full_sentence_in_each_language(ask):
    said = ask("Will it rain in Kolar?", 0.7)["say"]
    assert said["en"] == ("I understood this: you want the rain forecast for Kolar district for the coming days. "
                          "Is that right? Say yes or no.")
    assert said["kn"] == ("ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನಿಮಗೆ ಕೋಲಾರ ಜಿಲ್ಲೆಯ ಮುಂದಿನ ದಿನಗಳ ಮಳೆ ಮುನ್ಸೂಚನೆ ಬೇಕು. ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ "
                          "ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.")
    assert said["hi"].startswith("मैंने यह समझा: आपको कोलार ज़िले के आने वाले दिनों का बारिश का पूर्वानुमान चाहिए।")
    assert said["ta"].startswith("நான் புரிந்துகொண்டது: உங்களுக்கு கோலார் மாவட்டத்தின் வரும் நாட்களுக்கான மழை")


# --------------------------------------------------------------------------- dictated with a voice keyboard
def test_the_core_journey_dictated_in_hindi_with_latin_letters(session, ask):
    # What a voice keyboard set to Hinglish types into the text box (Wispr Flow has such a setting). The text
    # arrives through the box, so the farmer has seen it and it is not said back. Not yet dictated for real.
    rain = ask("Tumakuru mein is hafte barish hogi kya")
    assert rain["state"] == "ANSWER"
    assert rain["card"]["answer"]["en"].startswith("Tumakuru, next 7 days: rain is forecast on 3 of them")
    assert ask("aur kal?")["card"]["answer"]["en"].startswith("Tumakuru, tomorrow, 28 November 2026: about 4.2 millimetres")
    pest = ask("meri ragi ke patte peele pad rahe hain")
    assert pest["card"]["service"]["en"] == "Pest and disease advisory"
    assert "Please do not spray anything yet" in pest["card"]["answer"]["en"]
    claim = ask("fasal bima ka claim kab kar sakte hain")
    assert claim["card"]["answer"]["en"].startswith("Your last question was about crop damage")
    assert (session.district, session.crop, session.last_service) == ("tumakuru", "ragi", "insurance")
    asks_for_a_chemical = ask("kaun si dawa chhidkun")
    assert "For your safety, please take the medicine name and dose only from them." in asks_for_a_chemical["card"]["answer"]["en"]
    price = ask("Kolar mein tamatar ka bhav kya hai")
    assert price["say"]["en"].startswith("Prices are not loaded in this prototype yet.")


# --------------------------------------------------------------------------- just after midnight
def test_just_after_midnight_tomorrow_is_the_day_after_today(weather, price_file):
    # Seen live at 00:05 in India on 30 November 2026: the forecast service's list still began with the 29th
    # (it starts at the UTC date), and the app called the 30th "tomorrow". The days are now read by date.
    import datetime as dt
    from krishi_voice.dialogue import Dialogue, Sessions
    from krishi_voice.prices import PriceBook
    from krishi_voice.weather import IST, Forecasts
    weather.daily = {
        "time": ["2026-11-29", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05",
                 "2026-12-06"],
        "precipitation_sum": [9.0, 0.0, 2.5, 1.7, 0.0, 0.0, 0.0, 4.0],
        "precipitation_probability_max": [90, 0, 40, 30, 5, 5, 5, 60],
    }
    clock = lambda: dt.datetime(2026, 11, 30, 0, 5, tzinfo=IST)
    talk = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock)
    session = Sessions().get(None)
    week = talk.turn(session, "utterance", "Will it rain in Tumakuru this week?", source="typed")
    assert week["card"]["answer"]["en"] == ("Tumakuru, next 7 days: rain is forecast on 3 of them, about 8.2 "
                                            "millimetres in total. The wettest day is 6 December 2026.")
    tomorrow = talk.turn(session, "utterance", "And tomorrow?", source="typed")
    assert tomorrow["card"]["answer"]["en"] == ("Tumakuru, tomorrow, 1 December 2026: about 2.5 millimetres of "
                                                "rain is forecast. Chance of rain: 40 percent.")
    assert "ನಾಳೆ, 1 ಡಿಸೆಂಬರ್ 2026" in tomorrow["card"]["answer"]["kn"]


# --------------------------------------------------------------------------- what the voice test of 5 Dec 2026 led to
@pytest.mark.parametrize("reply", ["ಹೌದು ಸರಿ", "ಹೌದು ಸೇ", "ಹೌದು ಹೌದು", "ಹೌದು ಅಲಿ", "ಸರಿ ಹಾವು", "ಸರಿ ಹಮ್", "ಹೌ", "ಹೌದು"])
def test_a_yes_as_chrome_wrote_it_is_a_yes(ask, reply):
    assert ask("Will it rain in Kolar this week?", 0.9)["state"] == "CONFIRM"
    assert ask(reply, 0.6)["state"] == "ANSWER", reply


@pytest.mark.parametrize("reply", ["ಇಲ್ಲ ತಪ್ಪು", "ಇಲ್ಲ", "ಇಲ್ಲ ಇಲ್ಲ", "ಇಲ್ಲದಿಲ್ಲಾ"])
def test_a_no_as_chrome_wrote_it_is_a_no(ask, reply):
    assert ask("Will it rain in Kolar this week?", 0.9)["state"] == "CONFIRM"
    no = ask(reply, 0.6)
    assert no["state"] == "LISTEN" and no["card"] is None, reply


@pytest.mark.parametrize("reply", ["ಲೇ", "ಹಲೋ"])
def test_a_reply_that_was_lost_in_hearing_gets_the_check_again_and_no_answer(ask, reply):
    first = ask("Will it rain in Kolar this week?", 0.9)
    again = ask(reply, 0.6)
    assert again["state"] == "CONFIRM" and again["say"] == first["say"] and again["card"] is None


def test_the_app_asks_for_the_district_with_the_word_district_and_two_word_replies_in_kannada(ask):
    asked = ask("ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", 0.9)
    assert asked["say"]["kn"] == ("ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿ ಇದ್ದೀರಿ? ಹೆಸರಿನ ಜೊತೆ ಜಿಲ್ಲೆ ಎಂದು ಸೇರಿಸಿ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: ಕೋಲಾರ "
                                  "ಜಿಲ್ಲೆ.")
    back = ask("ಹಾಸನ ಜಿಲ್ಲೆ", 0.79)
    assert back["say"]["kn"].endswith("ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ.")
    assert ask("ಹೌದು ಸರಿ", 0.7)["card"]["answer"]["en"].startswith("Hassan, next 7 days")


@pytest.mark.parametrize("heard, district", [("ಕೋಲಾ", "Kolar"), ("ದಾರವ", "Dharwad"), ("ಚಿಕ್ಕಮಗಳೂ", "Chikkamagaluru"),
                                             ("ಚಿತ್ರ ದೊರೆ", "Chitradurga"), ("ಬೀದೆ", "Bidar"), ("ಉತ್ತರಕನ್ನ", "Uttara Kannada")])
def test_a_spoken_district_that_was_cut_short_is_taken_as_the_nearest_name_and_said_back(ask, heard, district):
    ask("ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", 0.9)
    back = ask(heard, 0.6)
    assert back["state"] == "CONFIRM", back["say"]["en"]
    assert back["say"]["en"] == ("I understood this: you want the rain forecast for %s district for the coming days. "
                                 "Is that right? Say yes or no." % district)
    assert "The nearest name is %s" % district in " ".join(back["explain"]["steps"])


@pytest.mark.parametrize("heard", ["ಹೋಗ್ಲಾ", "ಕಾಲ್", "ಮರುನಾಳ ರೀ", "ಕರು", "ಕೊಳ", "ದುಡ್ಡು", "ಲಾರಿ ತೂ", "ಮೀಸೇನ"])
def test_a_spoken_district_that_is_like_no_name_is_asked_for_again(ask, heard):
    ask("ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", 0.9)
    again = ask(heard, 0.6)
    assert again["state"] == "ASK" and again["card"] is None
    assert again["say"]["en"] == "Please tell me the district once more, or tap it in the list."


def test_bengaluru_with_more_said_after_it_is_taken_as_the_longer_name_it_is_nearest_to(ask):
    ask("ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", 0.9)
    back = ask("ಬೆಂಗಳೂರು ದಕ್ಷೆ", 0.72)                           # Chrome's hearing of ಬೆಂಗಳೂರು ದಕ್ಷಿಣ on 5 Dec 2026
    assert "rain forecast for Bengaluru South district" in back["say"]["en"]
    for said, name in (("ಬೆಂಗಳೂರು", "Bengaluru Urban"), ("ಬೆಂಗಳೂರು ಜಿಲ್ಲೆ", "Bengaluru Urban"),
                       ("ಬೆಂಗಳೂರು ಉತ್ತರ ಜಿಲ್ಲೆಯೇ", "Bengaluru North")):
        ask("no", 0.9)
        ask("ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", 0.9)
        assert "rain forecast for %s district" % name in ask(said, 0.79)["say"]["en"], said


def test_a_typed_district_is_never_guessed(ask):
    ask("Will it rain this week?")
    assert ask("ಕೋಲಾ")["state"] == "ASK"                          # typed: no check follows, so no guess is made


def test_two_names_that_are_equally_near_are_offered_as_a_choice(ask):
    ask("ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?", 0.9)
    which = ask("ವಿಜಯ", 0.6)
    assert which["say"]["en"] == "Did you say Vijayapura or Vijayanagara?" and len(which["options"]) == 2


# ---- "Do you have another question?" (Jeni, 12 Dec: the app asked it and did not wait for the reply)
def test_an_answer_waits_for_the_reply_to_another_question(hear, ask):
    answer = hear("Will it rain in Tumakuru this week?")
    assert answer["state"] == "ANSWER" and answer["waits"] is True and answer["more"] is True
    assert answer["say"]["en"].endswith("Do you have another question?")
    yes = ask("ಹೌದು", 0.9)
    assert yes["state"] == "LISTEN" and yes["waits"] is True and yes["say"]["en"] == "Please tell me your question."
    nxt = ask("Will it rain in Mysuru this week?", 0.9)
    assert nxt["state"] == "CONFIRM"                           # the next question is said back as usual


def test_a_no_to_another_question_thanks_the_farmer(hear, ask):
    hear("Will it rain in Tumakuru this week?")
    no = ask("ಇಲ್ಲ", 0.9)
    assert no["state"] == "LISTEN" and not no.get("waits") and no["say"]["en"] == "Thank you. Namaskara."
    again = ask("ಇಲ್ಲ", 0.9)                                    # only the reply right after the answer is taken so
    assert again["say"]["en"] != "Thank you. Namaskara."


def test_a_question_said_with_a_yes_is_read_as_the_next_question(hear, ask):
    hear("Will it rain in Tumakuru this week?")
    nxt = ask("yes, will it rain in Mysuru this week?", 0.9)
    assert nxt["state"] == "CONFIRM" and "Mysuru" in nxt["say"]["en"]
