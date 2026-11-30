"""The conversation, turn by turn. The forecast used here is test data (see conftest.py)."""
import re

from krishi_voice import catalogue as cat
from krishi_voice.languages import CODES

HELPLINE = cat.HELPLINE_NUMBER


def ids(items):
    return [i["id"] for i in items]


# --------------------------------------------------------------------------- the one core journey
def test_the_core_journey_rain_then_pest_then_insurance(dialogue, session, ask):
    hello = dialogue.turn(session, "start")
    assert hello["state"] == "GREET" and "Tell me your problem" in hello["say"]["en"]

    rain = ask("Will it rain in Tumakuru this week?", 0.93)
    assert rain["state"] == "ANSWER"
    assert rain["card"]["answer"]["en"] == ("Tumakuru, next 7 days: rain is forecast on 3 of them, about 18 "
                                            "millimetres in total. The wettest day is 29 November 2026.")
    assert rain["card"]["source"]["en"] == "Source: Open-Meteo forecast, 27 November 2026, 14:05 IST"
    assert rain["say"]["en"].endswith("Do you have another question?")
    assert "ತುಮಕೂರು" in rain["card"]["answer"]["kn"]

    pest = ask("My ragi leaves are turning yellow with dry patches", 0.91)
    assert pest["card"]["service"]["en"] == "Pest and disease advisory"
    assert "Do not spray anything yet" in pest["card"]["answer"]["en"]

    claim = ask("When can I claim crop insurance?", 0.95)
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


# --------------------------------------------------------------------------- repeat-back
def test_a_sentence_the_recogniser_is_unsure_of_is_repeated_back(ask, session):
    back = ask("My ragi leaves are turning yellow", 0.7)
    assert back["state"] == "CONFIRM" and ids(back["options"]) == ["yes", "no"]
    assert back["say"]["en"] == "You said: My ragi leaves are turning yellow. Is that right? Say yes or no."
    yes = ask("ಹೌದು", 0.9)
    assert yes["state"] == "ANSWER" and yes["card"]["service"]["en"] == "Pest and disease advisory"
    assert yes["heard"] == "My ragi leaves are turning yellow"


def test_no_confidence_from_the_browser_also_means_repeat_back(dialogue, session):
    back = dialogue.turn(session, "utterance", "rain in Kolar", confidence=None, source="mic")
    assert back["state"] == "CONFIRM"
    yes = dialogue.turn(session, "button", choice="yes")
    assert yes["state"] == "ANSWER" and "Kolar" in yes["card"]["answer"]["en"]


def test_typed_or_dictated_text_is_not_repeated_back(ask):
    assert ask("rain in Kolar", typed=True)["state"] == "ANSWER"


def test_no_then_no_again_brings_up_the_four_buttons(ask):
    ask("rain in Kolar", 0.6)
    first = ask("no", 0.9)
    assert first["say"]["en"] == "Sorry. Please say it again." and first["buttons"] == []
    ask("rain in Kolar", 0.6)
    second = ask("ಇಲ್ಲ", 0.9)
    assert second["state"] == "BUTTONS"
    assert ids(second["buttons"]) == ["service:weather", "service:pest", "service:price", "service:insurance"]
    assert second["helpline"] == HELPLINE


def test_not_right_at_the_repeat_back_is_a_no_and_never_a_yes(ask):
    for said in ("not right", "ಸರಿಯಿಲ್ಲ"):
        assert ask("rain in Kolar", 0.6)["state"] == "CONFIRM"
        reply = ask(said, 0.9)
        assert reply["card"] is None and reply["state"] in ("LISTEN", "BUTTONS"), said


# --------------------------------------------------------------------------- the eight failure cases of the plan
def test_case_1_unclear_speech_is_asked_again_slowly_once(ask):
    slow = ask("ragi yellow leaves", 0.3)
    assert slow["say"]["en"] == "Please say it again, slowly." and slow["card"] is None
    again = ask("ragi yellow leaves", 0.3)           # still unclear: now repeat it back instead of asking again
    assert again["state"] == "CONFIRM"


def test_case_2_another_language_gets_a_clear_message_and_the_helpline(ask):
    reply = ask("నా పంటకు పురుగు పట్టింది")                    # Telugu, which the app does not serve yet
    assert reply["say"]["en"].startswith("I work in Kannada, Hindi, Tamil and English for now.")
    assert "कन्नड़, हिंदी, तमिल और अंग्रेज़ी" in reply["say"]["hi"] and "கன்னடம், இந்தி, தமிழ், ஆங்கிலம்" in reply["say"]["ta"]
    assert reply["helpline"] == HELPLINE and reply["card"] is None


def test_case_3_no_data_means_no_price_is_spoken(ask):
    reply = ask("What is the tomato price in Kolar today?")
    assert "I will not guess a price" in reply["card"]["answer"]["en"]
    assert not re.search(r"\d+ rupees", reply["say"]["en"])
    assert reply["helpline"] == HELPLINE


def test_case_4_network_failure_is_said_plainly(ask, weather):
    weather.down = True
    reply = ask("Will it rain in Tumakuru this week?")
    assert reply["card"]["answer"]["en"].startswith("I cannot reach the weather forecast right now, so I will not")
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
    assert reply["say"]["en"] == "I do not know what this is about. Please say the full question."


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
    assert "I never give a pesticide name or a dose." in answer
    assert not re.search(r"\d", answer)              # no number of any kind in a pest answer
    bare = ask("which medicine, what dose")          # no pest word at all: still the same safe answer
    assert "I never give a pesticide name or a dose." in bare["card"]["answer"]["en"]


def test_case_8_when_the_source_is_missing_the_card_says_so(ask, weather):
    weather.down = True
    assert "no source available, so no answer is given" in ask("rain in Hassan")["card"]["source"]["en"]
    assert "no source available, so no answer is given" in ask("tomato price in Kolar")["card"]["source"]["en"]


# --------------------------------------------------------------------------- silence, not sure, buttons
def test_silence_twice_brings_up_the_buttons_and_a_tap_answers(dialogue, session):
    first = dialogue.turn(session, "silence")
    assert first["say"]["en"] == "I could not hear you. Please speak again from a quieter place."
    second = dialogue.turn(session, "silence")
    assert second["state"] == "BUTTONS" and len(second["buttons"]) == 4
    asked = dialogue.turn(session, "button", choice="service:weather")
    assert asked["say"]["en"] == "Which district are you in?" and len(asked["options"]) == len(cat.DISTRICTS)
    answer = dialogue.turn(session, "button", choice="district:hassan")
    assert answer["card"]["answer"]["en"].startswith("Hassan, next 7 days")
    assert answer["buttons"] == []                   # the buttons go away once the farmer is served


def test_when_nothing_fits_the_app_says_so_and_gives_the_helpline(ask):
    reply = ask("I want a loan for a new tractor")
    assert reply["say"]["en"] == ("I am not sure who handles this, so I will not guess. Please call the farmer "
                                  "helpline on 1800-180-1551.")
    assert reply["helpline"] == HELPLINE and reply["card"] is None


def test_a_weak_hint_is_checked_with_the_farmer_first(ask):
    reply = ask("I want to sell my tomato")
    assert reply["say"]["en"] == "Is this about Mandi price? Say yes or no."
    assert ask("no")["helpline"] == HELPLINE


def test_fewer_than_three_words_with_no_meaning_is_asked_again_once(ask):
    assert ask("hello")["say"]["en"] == "Please say it again, slowly."
    assert "I am not sure" in ask("hello")["say"]["en"]


def test_weather_asks_for_the_district_and_remembers_it(ask, session):
    asked = ask("Will it rain this week?")
    assert asked["say"]["en"] == "Which district are you in?"
    answer = ask("ಮೈಸೂರು")
    assert answer["card"]["answer"]["en"].startswith("Mysuru, next 7 days") and session.district == "mysuru"
    assert ask("rain tomorrow?")["card"]["answer"]["en"].startswith("Mysuru, tomorrow")


def test_a_district_the_app_does_not_know(ask):
    ask("Will it rain this week?")
    reply = ask("Paris")
    # 31 names are too many to read aloud, so the app asks again and offers them as buttons, in A to Z order.
    assert reply["say"]["en"] == "I did not catch the district. Please say it again, or tap it in the list."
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
    assert old["card"]["answer"]["en"].startswith("No price was reported today. The latest I have")
    assert "20 November 2026" in old["card"]["answer"]["en"]
    none = ask("ragi price in Hassan")
    assert "I have no price for that crop and market" in none["card"]["answer"]["en"]


def test_price_asks_for_what_it_needs(ask, price_file):
    price_file.write_text("market,crop,date,price_rs_per_quintal\nKolar,onion,2026-11-27,2100\n", encoding="utf-8")
    assert ask("what is the mandi rate")["say"]["en"] == "Which crop?"
    assert ask("onion")["say"]["en"] == "Which district are you in?"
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
def test_the_core_journey_in_hindi(dialogue, session, ask):
    assert dialogue.turn(session, "start")["say"]["hi"] == "नमस्ते। अपनी समस्या बताइए। बटन दबाकर बोलिए।"
    rain = ask("क्या इस हफ़्ते तुमकुरु में बारिश होगी?", 0.93)
    assert rain["card"]["answer"]["hi"] == ("तुमकुरु: अगले 7 दिनों में से 3 दिन बारिश का पूर्वानुमान है, कुल लगभग 18 "
                                            "मिलीमीटर। सबसे ज़्यादा बारिश 29 नवंबर 2026 को।")
    assert rain["card"]["source"]["hi"] == "स्रोत: ओपन-मीटियो पूर्वानुमान, 27 नवंबर 2026, 14:05"
    assert rain["card"]["service"]["hi"] == "मौसम और बारिश" and rain["say"]["hi"].endswith("क्या आपका कोई और सवाल है?")
    assert ask("और कल?", 0.9)["card"]["answer"]["hi"].startswith("तुमकुरु, कल, 28 नवंबर 2026: लगभग 4.2 मिलीमीटर")

    back = ask("मेरी रागी के पत्ते पीले पड़ रहे हैं", 0.7)              # not sure: repeated back
    assert back["state"] == "CONFIRM"
    assert back["say"]["hi"] == "आपने कहा: मेरी रागी के पत्ते पीले पड़ रहे हैं। क्या यह सही है? हाँ या नहीं बोलिए।"
    assert [o["label"]["hi"] for o in back["options"]] == ["हाँ", "नहीं"]
    pest = ask("हाँ", 0.9)
    assert pest["card"]["service"]["hi"] == "कीट और रोग सलाह" and "अभी कुछ भी मत छिड़किए" in pest["card"]["answer"]["hi"]

    claim = ask("फसल बीमा का क्लेम कब कर सकते हैं?", 0.95)
    assert claim["card"]["answer"]["hi"].startswith("आपका पिछला सवाल फसल के नुकसान के बारे में था")
    assert (session.district, session.crop, session.last_service) == ("tumakuru", "ragi", "insurance")
    assert claim["remembered"][0]["hi"] == "तुमकुरु" and claim["remembered"][1]["hi"] == "रागी"


def test_the_core_journey_in_tamil(dialogue, session, ask):
    assert dialogue.turn(session, "start")["say"]["ta"].startswith("வணக்கம். உங்கள் பிரச்சினையைச் சொல்லுங்கள்.")
    rain = ask("இந்த வாரம் தும்கூரில் மழை பெய்யுமா?", 0.93)
    assert rain["card"]["answer"]["ta"] == ("தும்கூர்: அடுத்த 7 நாட்களில் 3 நாள் மழை பெய்யும் என்று முன்னறிவிப்பு "
                                            "உள்ளது, மொத்தம் சுமார் 18 மில்லிமீட்டர். அதிக மழை 29 நவம்பர் 2026 அன்று.")
    assert rain["card"]["source"]["ta"] == "மூலம்: ஓபன்-மீட்டியோ முன்னறிவிப்பு, 27 நவம்பர் 2026, 14:05"
    assert rain["card"]["service"]["ta"] == "வானிலை மற்றும் மழை"
    assert ask("நாளை?", 0.9)["card"]["answer"]["ta"].startswith("தும்கூர், நாளை, 28 நவம்பர் 2026: சுமார் 4.2 மில்லிமீட்டர்")

    back = ask("என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன", 0.7)
    assert back["state"] == "CONFIRM" and back["say"]["ta"].startswith("நீங்கள் சொன்னது: என் ராகி இலைகள்")
    assert ask("சரியில்லை", 0.9)["say"]["ta"] == "மன்னிக்கவும். தயவுசெய்து மீண்டும் சொல்லுங்கள்."      # "not right"
    assert ask("என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன", 0.7)["state"] == "CONFIRM"
    pest = ask("ஆமாம்", 0.9)
    assert pest["card"]["service"]["ta"] == "பூச்சி மற்றும் நோய் ஆலோசனை"
    assert "இப்போது எதையும் தெளிக்க வேண்டாம்" in pest["card"]["answer"]["ta"]

    claim = ask("பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்?", 0.95)
    assert claim["card"]["answer"]["ta"].startswith("உங்கள் முந்தைய கேள்வி பயிர் சேதம் பற்றியது")
    assert (session.district, session.crop, session.last_service) == ("tumakuru", "ragi", "insurance")


def test_the_district_can_be_given_in_any_of_the_languages(ask, session):
    for answer, district in (("मैसूरु", "mysuru"), ("ஹாசன்", "hassan"), ("ಕೋಲಾರ", "kolar"), ("Mandya", "mandya")):
        session.forget()
        assert ask("Will it rain this week?")["state"] == "ASK"
        assert ask(answer)["state"] == "ANSWER" and session.district == district, answer


def test_the_refusal_follows_a_request_for_a_chemical_in_hindi_and_tamil(ask):
    hindi = ask("कौन सा कीटनाशक छिड़कूँ, और कितनी मात्रा?")["card"]["answer"]
    assert hindi["hi"].endswith("यह ऐप कभी किसी कीटनाशक का नाम या मात्रा नहीं बताता।")
    tamil = ask("எந்தப் பூச்சிக்கொல்லி தெளிக்க வேண்டும், எவ்வளவு அளவு?")["card"]["answer"]
    assert tamil["ta"].endswith("நான் எந்தப் பூச்சிக்கொல்லியின் பெயரையும் அளவையும் ஒருபோதும் சொல்ல மாட்டேன்.")
    for answer in (hindi, tamil):
        assert not re.search(r"\d", "".join(answer.values()))          # no number of any kind, in any language


def test_a_word_for_an_amount_alone_is_not_taken_for_a_pest_question(ask):
    reply = ask("पानी की मात्रा कितनी हो")                      # "how much water should there be"
    assert reply["card"] is None and reply["say"]["en"].startswith("I am not sure who handles this")
    inside = ask("मेरे धान में कीड़े हैं, दवा की मात्रा क्या हो")       # inside a pest question it brings the refusal
    assert "I never give a pesticide name or a dose." in inside["card"]["answer"]["en"]


def test_the_repeat_back_drops_the_question_mark_of_the_sentence(ask):
    assert ask("Will it rain in Kolar?", 0.7)["say"]["en"] == "You said: Will it rain in Kolar. Is that right? Say yes or no."
    assert ask("आज कोलार में टमाटर का भाव क्या है?", 0.7)["say"]["hi"].startswith("आपने कहा: आज कोलार में टमाटर का भाव क्या है। क्या")


# --------------------------------------------------------------------------- dictated with a voice keyboard
def test_the_core_journey_dictated_in_hindi_with_latin_letters(session, ask):
    # What a voice keyboard set to Hinglish types into the text box (Wispr Flow has such a setting). The text
    # arrives through the box, so the farmer has seen it and it is not repeated back. Not yet dictated for real.
    rain = ask("Tumakuru mein is hafte barish hogi kya")
    assert rain["state"] == "ANSWER"
    assert rain["card"]["answer"]["en"].startswith("Tumakuru, next 7 days: rain is forecast on 3 of them")
    assert ask("aur kal?")["card"]["answer"]["en"].startswith("Tumakuru, tomorrow, 28 November 2026: about 4.2 millimetres")
    pest = ask("meri ragi ke patte peele pad rahe hain")
    assert pest["card"]["service"]["en"] == "Pest and disease advisory"
    assert "Do not spray anything yet" in pest["card"]["answer"]["en"]
    claim = ask("fasal bima ka claim kab kar sakte hain")
    assert claim["card"]["answer"]["en"].startswith("Your last question was about crop damage")
    assert (session.district, session.crop, session.last_service) == ("tumakuru", "ragi", "insurance")
    asks_for_a_chemical = ask("kaun si dawa chhidkun")
    assert "I never give a pesticide name or a dose." in asks_for_a_chemical["card"]["answer"]["en"]
    price = ask("Kolar mein tamatar ka bhav kya hai")
    assert price["say"]["en"].startswith("No price file is loaded in this prototype, so I will not guess a price.")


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
