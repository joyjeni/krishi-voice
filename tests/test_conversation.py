"""A conversation of several turns: the ranking, the routing rule, the evidence and the record.

Judge mode shows these four for every turn. The tests hold them to what the app actually did.
"""
import pytest

from krishi_voice import catalogue as cat
from krishi_voice.dialogue import CLEAR_SCORE, ROUTES


def points(x):
    """The ranking of one turn as (service, words, conversation, total), services with no points left out."""
    return [(r["name"], r["words"], r["conversation"], r["total"]) for r in x["ranking"]["rows"] if r["total"]]


def evidence(x):
    return {e["fact"]: e for e in x["evidence"]}


def with_prices(price_file, *rows):
    """Put made-up test rows into the price file (the real file ships with no rows)."""
    price_file.write_text("market,crop,date,price_rs_per_quintal\n" + "\n".join(rows) + "\n", encoding="utf-8")


def test_every_turn_ranks_all_six_services_best_first(ask):
    x = ask("Will it rain in Kolar this week?")["explain"]
    rows = x["ranking"]["rows"]
    assert [r["id"] for r in rows] == ["weather", "pest", "price", "insurance", "pmkisan", "helpline"]
    assert [r["total"] for r in rows] == sorted((r["total"] for r in rows), reverse=True)
    assert rows[0]["matched"] == [{"word": "rain", "weight": 2}]
    assert all(r["total"] == r["words"] + r["conversation"] for r in rows)
    assert points(x) == [("Weather and rain", 2, 0, 2)]
    assert x["route"] == {"rule": "clear", "label": ROUTES["clear"], "turn": 1, "service": "Weather and rain"}


def test_a_follow_up_is_carried_by_the_conversation_and_says_which_turn_it_leans_on(ask):
    ask("Will it rain in Kolar this week?")
    x = ask("and tomorrow?")["explain"]
    assert points(x) == [("Weather and rain", 0, CLEAR_SCORE, CLEAR_SCORE)]
    assert x["ranking"]["rows"][0]["why"] == ("carried over from turn 1: no service word here, and it has a "
                                              "follow-up word")
    assert x["route"]["rule"] == "carried" and x["route"]["service"] == "Weather and rain"
    seen = evidence(x)
    assert seen["Service"]["handed_on"] and "turn 1" in seen["Service"]["origin"]
    assert seen["District"] == {"fact": "District", "value": "Kolar", "handed_on": True,
                                "origin": "the conversation record: said in the sentence in turn 1"}
    assert seen["Day"] == {"fact": "Day", "value": "tomorrow", "origin": "this sentence", "handed_on": False}
    assert not seen["Answer text"]["handed_on"]


def test_the_record_keeps_each_fact_with_the_turn_it_came_from(ask, price_file):
    with_prices(price_file, "Mysuru,tomato,2026-11-27,1850")
    ask("Will it rain in Kolar this week?")
    ask("Mysuru?")
    x = ask("tomato price")["explain"]
    assert x["record"] == [
        {"fact": "District", "value": "Mysuru", "turn": 2, "how": "said in the sentence"},
        {"fact": "Crop", "value": "tomato", "turn": 3, "how": "said in the sentence"},
        {"fact": "Last service answered", "value": "Mandi price", "turn": 3, "how": "answered"},
    ]
    seen = evidence(x)
    assert seen["District"]["handed_on"] and seen["District"]["origin"].endswith("in turn 2")
    assert not seen["Crop"]["handed_on"] and seen["Crop"]["origin"] == "this turn: said in the sentence"


def test_a_weak_word_is_backed_by_the_question_before_it(ask, dialogue, session):
    ask("My crop is damaged")                                   # pest 1, insurance 1: the app asks which
    dialogue.turn(session, "button", choice="service:pest")
    x = ask("can I claim")["explain"]
    assert points(x) == [("Crop insurance", 1, 1, 2)]
    assert x["ranking"]["rows"][0]["why"] == "backed by turn 2, which was about crop damage"
    assert x["route"]["rule"] == "backed"
    assert evidence(x)["What the claim is for"]["handed_on"]


def test_the_conversation_never_breaks_a_tie(ask):
    ask("ragi leaves have yellow spots and insects")            # a pest question: pest is the last service
    x = ask("My crop is damaged")["explain"]                    # pest 1, insurance 1
    assert points(x) == [("Pest and disease advisory", 1, 0, 1), ("Crop insurance", 1, 0, 1)]
    assert x["route"]["rule"] == "tie" and x["route"]["service"] is None and x["state"] == "ASK"


def test_a_tap_between_two_services_shows_the_ranking_it_settled(ask, dialogue, session):
    ask("My crop is damaged")
    x = dialogue.turn(session, "button", choice="service:insurance")["explain"]
    assert x["ranking"]["turn"] == 1 and x["ranking"]["sentence"] == "My crop is damaged"
    assert x["route"] == {"rule": "picked", "label": ROUTES["picked"], "turn": 2, "service": "Crop insurance"}
    assert evidence(x)["Service"]["origin"] == ("this turn: a tap on one of the two services the app offered in "
                                                "turn 1")


def test_a_yes_to_a_weak_hint_is_the_route_and_the_crop_stays_with_its_sentence(ask, price_file):
    with_prices(price_file, "Kolar,tomato,2026-11-27,1850")
    ask("Will it rain in Kolar this week?")
    asked = ask("I want to sell my tomato")["explain"]
    assert points(asked) == [("Mandi price", 1, 0, 1)] and asked["route"]["rule"] == "weak"
    x = ask("yes")["explain"]
    assert x["route"]["rule"] == "yes" and x["ranking"]["turn"] == 2
    seen = evidence(x)
    assert seen["Crop"]["origin"] == "the sentence of turn 2, which this turn completes"
    assert not seen["Crop"]["handed_on"]
    assert seen["District"]["handed_on"] and seen["District"]["origin"].endswith("in turn 1")
    assert {"fact": "Crop", "value": "tomato", "turn": 2, "how": "said in the sentence"} in x["record"]


def test_a_district_given_in_reply_is_evidence_of_this_turn_and_the_route_is_the_first_turns(ask):
    asked = ask("Will it rain this week?")["explain"]
    assert asked["route"]["rule"] == "clear" and asked["waiting_for"] == "the district"
    x = ask("Hassan")["explain"]
    assert x["route"] == asked["route"] and x["ranking"] == asked["ranking"]
    seen = evidence(x)
    assert seen["Service"]["origin"] == "the question of turn 1, which this reply completes"
    assert seen["District"]["origin"] == "this turn: given in reply to the app's question"
    assert not any(e["handed_on"] for e in x["evidence"])


def test_a_tapped_district_is_recorded_as_tapped(ask, dialogue, session):
    ask("Will it rain this week?")
    x = dialogue.turn(session, "button", choice="district:udupi")["explain"]
    assert x["record"][0] == {"fact": "District", "value": "Udupi", "turn": 2, "how": "tapped on a button"}


def test_a_spoken_question_is_ranked_and_routed_in_the_turn_it_was_said_in(ask):
    back = ask("Will it rain in Kolar this week?", 0.9)["explain"]     # said back as understood: yes or no
    assert back["route"]["rule"] == "clear" and back["route"]["turn"] == 1
    x = ask("yes", 0.95)["explain"]
    assert x["ranking"] == back["ranking"] and x["route"] == back["route"] and x["ranking"]["turn"] == 1
    assert {"fact": "District", "value": "Kolar", "turn": 1, "how": "said in the sentence"} in x["record"]
    seen = evidence(x)
    assert seen["Service"]["origin"] == "the sentence of turn 1: rain (2)"
    assert seen["District"]["origin"] == "the sentence of turn 1, which this turn completes"
    assert seen["The farmer's yes"] == {
        "fact": "The farmer's yes", "handed_on": False, "origin": "this turn: the reply to the app's check in turn 1",
        "value": "you want the rain forecast for Kolar district for the coming days"}


def test_a_district_given_in_reply_to_a_spoken_question_is_part_of_that_question(ask):
    assert ask("Will it rain this week?", 0.9)["explain"]["waiting_for"] == "the district"
    back = ask("Hassan", 0.9)
    assert back["say"]["en"] == ("I understood this: you want the rain forecast for Hassan district for the coming "
                                 "days. Is that right? Say yes or no.")
    x = ask("yes", 0.9)["explain"]
    seen = evidence(x)
    assert seen["District"]["origin"] == ("turn 2, part of the question of turn 1: given in reply to the app's "
                                          "question")
    assert not any(e["handed_on"] for e in x["evidence"])
    assert "District: Hassan, given in reply to the app's question in turn 2." in x["steps"]


def test_the_safety_rule_is_shown_as_a_rule_and_not_as_a_word_match(ask):
    x = ask("which medicine and what dose")["explain"]
    assert points(x) == [("Pest and disease advisory", 0, CLEAR_SCORE, CLEAR_SCORE)]
    assert x["route"]["rule"] == "safety"


@pytest.mark.parametrize("sentence,rule,state", [
    ("and tomorrow?", "no_topic", "LISTEN"),                    # a follow-up with nothing before it
    ("hello", "short", "LISTEN"),
    ("I want a loan for a new tractor", "not_covered", "LISTEN"),
    ("Where do I get my land papers?", "none", "LISTEN"),
    ("rain", "one_word", "CONFIRM"),
])
def test_a_sentence_that_is_not_routed_says_why(ask, sentence, rule, state):
    x = ask(sentence)["explain"]
    assert x["route"] == {"rule": rule, "label": ROUTES[rule], "turn": 1, "service": None}
    assert x["state"] == state and x["evidence"] == []
    assert points(x) == ([("Weather and rain", 2, 0, 2)] if rule == "one_word" else [])


def test_the_decision_is_read_off_the_ranking_for_every_example_sentence(dialogue):
    # Whatever is sent, a routed turn goes to the top row, and a top row is alone and has CLEAR_SCORE points.
    from krishi_voice.dialogue import Sessions
    from krishi_voice.examples import TRY
    from krishi_voice.languages import CODES
    for lang in CODES:
        session = Sessions().get(None)
        for item in TRY:
            x = dialogue.turn(session, "utterance", item[lang], source="typed", new_question=True)["explain"]
            if not x["ranking"] or not x["route"] or x["route"]["turn"] != x["turn"]:
                continue
            rows = x["ranking"]["rows"]
            if x["route"]["service"]:
                assert rows[0]["name"] == x["route"]["service"], (lang, item["id"])
                assert rows[0]["total"] >= CLEAR_SCORE > rows[1]["total"] or rows[0]["total"] > rows[1]["total"]
            elif x["route"]["rule"] == "tie":
                assert rows[0]["total"] == rows[1]["total"] > 0
            elif x["route"]["rule"] == "weak":
                assert 0 < rows[0]["total"] < CLEAR_SCORE
            elif x["route"]["rule"] == "one_word":                 # clear, but one word: asked first
                assert rows[0]["total"] >= CLEAR_SCORE > rows[1]["total"]
            elif x["route"]["rule"] == "not_covered":              # a topic no service covers
                assert rows[0]["words"] < CLEAR_SCORE
            else:
                assert rows[0]["total"] == 0


def test_read_on_its_own_a_follow_up_has_nothing_to_lean_on(dialogue, session):
    def alone(text):
        return dialogue.turn(session, "utterance", text, source="typed", alone=True)
    assert alone("Will it rain in Kolar this week?")["state"] == "ANSWER"
    reply = alone("and tomorrow?")
    x = reply["explain"]
    assert reply["state"] == "LISTEN" and x["route"]["rule"] == "no_topic" and x["record"] == [] and x["alone"]
    assert "read on its own" in " | ".join(x["steps"])
    assert reply["say"]["en"] == "Please tell me the full question, and I will find the right service for you."


def test_read_on_its_own_a_reply_to_the_apps_own_question_still_counts(dialogue, session):
    def alone(text):
        return dialogue.turn(session, "utterance", text, source="typed", alone=True)
    assert alone("Will it rain this week?")["state"] == "ASK"
    reply = alone("Hassan")
    assert reply["state"] == "ANSWER" and reply["card"]["answer"]["en"].startswith("Hassan, next 7 days")
    assert alone("Will it rain tomorrow?")["state"] == "ASK"    # Hassan is not handed on: the app asks again


def test_the_test_log_keeps_the_route_and_what_was_handed_on(ask, session):
    ask("Will it rain in Kolar this week?")
    ask("and tomorrow?")
    first, second = session.log
    assert (first["n"], first["route"], first["handed_on"]) == (1, ROUTES["clear"], [])
    assert second["route"] == ROUTES["carried"] and len(second["handed_on"]) == 2
    assert second["handed_on"][1] == "District: Kolar (the conversation record: said in the sentence in turn 1)"


def test_start_over_empties_the_record_and_its_origins(ask, dialogue, session):
    ask("Will it rain in Kolar this week?")
    x = dialogue.turn(session, "start")["explain"]
    assert x["record"] == [] and session.origins == {} and x["turn"] == 2
    assert ask("and tomorrow?")["explain"]["route"]["rule"] == "no_topic"
