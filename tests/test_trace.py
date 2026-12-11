"""The route trace on an answer card: what was found in the words, the service chosen, and the source.

The page draws it under the question: Detected, Selected, Source, Answer. Everything in it comes from the
decision the app already made; nothing is worked out again for the picture."""


def test_an_answer_card_carries_the_route_it_took(ask):
    card = ask("Will it rain in Tumakuru this week?")["card"]
    trace = card["trace"]
    assert [(f["kind"], f["name"]["en"], f["earlier"]) for f in trace["found"]] == [("district", "Tumakuru", False)]
    assert "rain" in trace["words"]                       # the farmer's own word that chose the service
    assert trace["service"]["en"] == "Weather and rain" and trace["service_earlier"] is False
    assert trace["source"]["en"].startswith("Open-Meteo")
    assert set(trace["service"]) == set(trace["found"][0]["name"]) == {"en", "kn", "hi", "ta", "te", "ml", "mr"}


def test_what_was_handed_on_from_an_earlier_turn_says_so(ask):
    ask("Will it rain in Tumakuru this week?")
    trace = ask("And tomorrow?")["card"]["trace"]
    assert [(f["name"]["en"], f["earlier"]) for f in trace["found"]] == [("Tumakuru", True)]
    assert trace["words"] == [] and trace["service_earlier"] is True
    assert trace["service"]["en"] == "Weather and rain"


def test_a_crop_and_a_district_said_together_are_both_found(ask):
    trace = ask("What is the price of ragi in Kolar today?")["card"]["trace"]
    found = {f["kind"]: (f["name"]["en"], f["earlier"]) for f in trace["found"]}
    assert found == {"district": ("Kolar", False), "crop": ("ragi", False)}   # the page capitalises it
    assert trace["words"] and trace["service_earlier"] is False
