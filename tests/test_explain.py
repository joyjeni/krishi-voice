"""How it decided: every reply explains itself, and the explanation matches what the app did."""
from krishi_voice import catalogue as cat
from krishi_voice.dialogue import LOW_CONFIDENCE


def test_a_weather_answer_explains_each_step_and_names_its_source(ask):
    back = ask("ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?", 0.92)["explain"]
    assert (back["input"], back["confidence"], back["state"]) == ("mic", 0.92, "CONFIRM")
    assert back["limits"] == {"say_again_below": LOW_CONFIDENCE}
    assert back["steps"][0] == ("Heard by the microphone, confidence 0.92. Nothing is answered from speech until "
                                "the farmer has said yes to what the app understood.")
    assert "Weather and rain fits with a score of 2" in " | ".join(back["steps"])
    assert back["steps"][-1] == ("The question came by voice, so before answering the app says back what it "
                                 "understood (you want the rain forecast for Tumakuru district for the coming "
                                 "days) and waits for a yes or a no.")
    assert back["source"] is None and back["waiting_for"] == "a yes or a no (did the app understand the question)"
    x = ask("ಹೌದು", 0.9)["explain"]
    assert (x["input"], x["state"], x["service"]) == ("mic", "ANSWER", "Weather and rain")
    scored = x["reading"]["services"]
    assert [(s["name"], s["score"]) for s in scored] == [("Weather and rain", 2)]
    assert scored[0]["words"] == [{"word": "ಮಳೆ", "weight": 2}]
    assert x["reading"]["district"] == "Tumakuru"
    steps = " | ".join(x["steps"])
    assert "The farmer said yes to what the app understood" in steps
    assert "District: Tumakuru, from the sentence" in steps
    assert "fetched from Open-Meteo for this question" in steps
    assert "7 days, 3 of them with 1 mm of rain or more, 18 mm in total, most on 29 November 2026" in steps
    assert x["source"] == {"kind": "live", "how": "fetched from the live service for this question",
                           "name": "Open-Meteo forecast", "time": "27 November 2026, 14:05 IST"}
    assert x["memory"] == {"district": "Tumakuru", "crop": None, "last_service": "Weather and rain"}
    assert x["model"] == "none" and x["waiting_for"] is None


def test_a_follow_up_says_what_it_leaned_on_and_that_the_forecast_was_a_kept_copy(ask):
    ask("Will it rain in Tumakuru this week?")
    x = ask("and tomorrow?")["explain"]
    steps = " | ".join(x["steps"])
    assert "leans on the last question, so Weather and rain answers again" in steps
    assert "District: Tumakuru, remembered from earlier in this conversation" in steps
    assert "the copy fetched from Open-Meteo at 14:05 is used" in steps
    assert "for tomorrow (28 November 2026): 4.2 mm of rain, chance 60 percent" in steps
    assert x["source"]["kind"] == "copy"
    assert x["reading"]["flags"] == ["says tomorrow", "has a follow-up word"]


def test_the_check_and_the_yes_are_both_explained(ask):
    back = ask("My ragi leaves are turning yellow", 0.7)["explain"]
    assert back["state"] == "CONFIRM" and back["waiting_for"] == "a yes or a no (did the app understand the question)"
    assert "Heard by the microphone, confidence 0.70" in back["steps"][0] and back["source"] is None
    yes = ask("ಹೌದು", 0.9)["explain"]
    assert yes["arrived"] == "ಹೌದು" and yes["sentence"] == "My ragi leaves are turning yellow"
    assert yes["reading"]["text"] == "My ragi leaves are turning yellow"       # the sentence that is answered
    assert [w["word"] for w in yes["reading"]["services"][0]["words"]] == ["yellow", "leaves"]
    assert "The farmer said yes" in yes["steps"][1]
    assert yes["source"]["kind"] == "fixed" and yes["memory"]["crop"] == "ragi"


def test_the_rules_for_low_confidence_ties_weak_hints_and_no_match_are_spelled_out(ask):
    assert "below 0.50: ask once to say it again slowly" in ask("ragi yellow leaves", 0.3)["explain"]["steps"][0]
    tie = ask("my crop is damaged")["explain"]
    assert "Pest and disease advisory and Crop insurance both score 1: ask which one, do not pick." in tie["steps"]
    assert tie["waiting_for"] == "a choice between two services"
    assert [s["score"] for s in tie["reading"]["services"]] == [1, 1]


def test_a_weak_hint_and_a_sentence_nothing_fits(ask):
    weak = ask("I want to sell my tomato")["explain"]
    assert "Mandi price is the best match with a score of only 1" in weak["steps"][-1]
    assert "does not try a second guess" in ask("no")["explain"]["steps"][-1]
    none = ask("Where do I get my land papers?")["explain"]             # the second miss in a row
    assert none["reading"]["services"] == [] and "The app does not guess" in none["steps"][-2]
    assert none["state"] == "BUTTONS" and "second turn in a row" in none["steps"][-1]


def test_refusals_and_missing_data_say_where_nothing_came_from(ask):
    dose = ask("which pesticide should I spray on ragi and what dose")["explain"]
    assert dose["reading"]["flags"] == ["asks for a chemical or a dose"]
    assert "never names a chemical or a dose" in dose["steps"][-2] and "refusal line is added" in dose["steps"][-1]
    price = ask("What is the tomato price in Kolar today?")["explain"]
    assert price["source"]["kind"] == "none" and "has no rows" in price["steps"][-1]


def test_another_script_and_silence_are_explained(dialogue, session, ask):
    bengali = ask("আমার ফসলে পোকা লেগেছে")["explain"]
    assert bengali["reading"]["flags"] == ["is written in Bengali script"]
    assert bengali["steps"][0].startswith("Most letters are in Bengali script. The app serves Kannada, Hindi, Tamil, Telugu")
    quiet = dialogue.turn(session, "silence")["explain"]
    assert quiet["input"] == "silence" and quiet["steps"] == ["The microphone heard nothing."]
    again = dialogue.turn(session, "silence")["explain"]
    assert again["state"] == "BUTTONS" and "second turn in a row" in again["steps"][-1]


def test_a_tap_is_recorded_as_a_tap(ask, dialogue, session):
    ask("rain in Mandya or Mysuru")
    x = dialogue.turn(session, "button", choice="district:mandya")["explain"]
    assert (x["input"], x["arrived"], x["sentence"]) == ("button", "Mandya", "rain in Mandya or Mysuru")
    assert x["steps"][:2] == ["Tapped: Mandya.", "District given: Mandya. The earlier sentence is answered with it."]
    assert not any("from the sentence" in step for step in x["steps"])        # it came from the tap


def test_the_test_log_keeps_the_steps(ask, session):
    reply = ask("There is armyworm on my maize", 0.88)
    assert session.log[-1]["steps"] == reply["explain"]["steps"] and len(session.log[-1]["steps"]) >= 3
    assert reply["explain"]["turn"] == session.log[-1]["n"]


def test_the_reply_names_what_is_remembered_for_the_page(ask):
    ragi = {"en": "ragi", "kn": "ರಾಗಿ", "hi": "रागी", "ta": "ராகி", "te": "రాగులు", "ml": "റാഗി", "mr": "नाचणी"}
    assert ask("my ragi leaves are yellow")["remembered"] == [ragi]
    reply = ask("rain in Kolar")
    assert reply["remembered"] == [{"en": "Kolar", "kn": "ಕೋಲಾರ", "hi": "कोलार", "ta": "கோலார்", "te": "కోలార్",
                                   "ml": "കോലാർ", "mr": "कोलार"}, ragi]


# --------------------------------------------------------------------------- the three judge-mode switches
def test_a_stand_in_for_the_microphone_is_marked_as_one(dialogue, session):
    reply = dialogue.turn(session, "utterance", "rain in Kolar", confidence=0.7, source="mic", simulated=True)
    assert reply["state"] == "CONFIRM"                                        # the same rule as a real microphone
    assert reply["explain"]["input"] == "mic (simulated)" and session.log[-1]["input"] == "mic (simulated)"
    assert reply["explain"]["steps"][0] == "Sent from judge mode in place of the microphone."


def test_the_forecast_switch_gives_the_real_failure_answer_for_that_turn_only(dialogue, session, weather):
    down = dialogue.turn(session, "utterance", "rain in Hassan", source="typed", forecast_down=True)
    assert down["card"]["answer"]["en"].startswith("The weather forecast is not available just now.")
    assert "no checked source for this yet" in down["card"]["source"]["en"] and weather.calls == []
    assert "Judge mode asked to treat the forecast service as unreachable for this turn." in down["explain"]["steps"]
    up = dialogue.turn(session, "utterance", "rain in Hassan", source="typed")
    assert up["card"]["answer"]["en"].startswith("Hassan, next 7 days") and len(weather.calls) == 1


def test_a_sentence_from_the_judge_list_is_read_as_a_new_question(dialogue, session, ask):
    assert ask("my crop is damaged")["state"] == "ASK"                         # the app now waits for a choice
    waited = dialogue.turn(session, "utterance", "What is the tomato price in Kolar today?", source="typed")
    assert waited["state"] == "ASK"                                           # normally it is taken as the reply
    fresh = dialogue.turn(session, "utterance", "What is the tomato price in Kolar today?", source="typed",
                          new_question=True)
    assert fresh["card"]["service"]["en"] == "Mandi price"
    assert "the question the app was waiting on is dropped" in fresh["explain"]["steps"][0]


def test_every_service_has_a_name_the_panel_can_show():
    for key, service in cat.SERVICES.items():
        assert service["name"]["en"] and all(isinstance(w, str) and isinstance(n, int) for w, n in service["keywords"])


def test_hindi_and_tamil_turns_are_explained_in_english_with_the_words_that_counted(ask):
    hindi = ask("आज कोलार में टमाटर का भाव क्या है?", 0.91)["explain"]
    assert [(s["name"], s["score"]) for s in hindi["reading"]["services"]] == [("Mandi price", 2)]
    assert hindi["reading"]["services"][0]["words"] == [{"word": "भाव", "weight": 2}]
    assert (hindi["reading"]["district"], hindi["reading"]["crop"]) == ("Kolar", "tomato")
    tamil = ask("என் பயிர் சேதமாகிவிட்டது")["explain"]
    assert "Pest and disease advisory and Crop insurance both score 1: ask which one, do not pick." in tamil["steps"]
    assert [s["words"][0]["word"] for s in tamil["reading"]["services"]] == ["சேத", "சேத"]


def test_a_forecast_failure_gives_its_reason_to_the_tester(ask, weather):
    weather.down = True
    steps = ask("rain in Hassan")["explain"]["steps"]
    assert steps[-1] == ("The forecast could not be fetched or read (test: network is down), so the app says so "
                         "and gives no numbers.")
