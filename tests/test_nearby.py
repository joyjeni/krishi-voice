"""Sellers nearby: a seller's offer is said back, listed only after a yes and with a place, and shown to buyers
within two kilometres as the seller's own words (krishi_voice/nearby.py)."""
import datetime as dt
import threading

import pytest

from conftest import NOW, FakeWeather
from karnataka_set import CASES
from krishi_voice import catalogue as cat
from krishi_voice import nearby
from krishi_voice.dialogue import Dialogue, Sessions
from krishi_voice.examples import FIVE, TRY
from krishi_voice.flow import MAX_DICTIONARY, dictionary_context
from krishi_voice.nearby import Offer, Place, Stall, read_offer
from krishi_voice.prices import PriceBook
from krishi_voice.server import App, make_server
from krishi_voice.strings import STRINGS
from krishi_voice.weather import Forecasts

from test_server import get, post

HERE = {"lat": 12.84512345, "lon": 77.66012345, "accuracy": 18}      # a street corner in Electronic City
FIFTY_METRES_NORTH = {"lat": 12.84557, "lon": 77.66012}


class Clock:
    def __init__(self):
        self.now = NOW

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def market(price_file, clock):
    """A dialogue that takes offers, a fresh conversation, and a way to say something in it."""
    dialogue = Dialogue(Forecasts(fetch=FakeWeather(), clock=clock), PriceBook(price_file), clock=clock,
                        stall=Stall())
    session = Sessions().get(None)

    def say(text, source="mic", place=None):
        return dialogue.turn(session, "utterance", text, confidence=0.9 if source == "mic" else None,
                             source=source, place=place)

    say.dialogue, say.session, say.stall = dialogue, session, dialogue.stall
    say.tap = lambda choice, place=None: dialogue.turn(session, "button", choice=choice, place=place)
    return say


# ---------------------------------------------------------------- reading the seller's sentence
@pytest.mark.parametrize("sentence, offer", [
    ("ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ", Offer(("pineapple",), 40, "each")),
    ("ನಾನು ೪೦ ರೂಪಾಯಿಗೆ ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ", Offer(("pineapple",), 40, None)),
    ("ನಾನು ಟೊಮೆಟೊ ಮಾರುತ್ತಿದ್ದೇನೆ, ಕೆಜಿಗೆ 30 ರೂಪಾಯಿ", Offer(("tomato",), 30, "kg")),
    ("मैं अनानास बेच रही हूँ, एक का 40 रुपये", Offer(("pineapple",), 40, "each")),
    ("हम केला बेच रहे हैं, 60 रुपये दर्जन", Offer(("banana",), 60, "dozen")),
    ("நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய்", Offer(("pineapple",), 40, "each")),
    ("நான் தக்காளி விற்கிறேன், கிலோ 30 ரூபாய்", Offer(("tomato",), 30, "kg")),
    ("I'm selling pineapple, forty rupees each", Offer(("pineapple",), 40, "each")),
    ("I am selling oranges at 80 a dozen", Offer(("orange",), 80, "dozen")),
    ("I am selling custard apple 1 kg 120", Offer(("custardapple",), 120, "kg")),
    ("We are selling mangoes, Rs. 150 per kg", Offer(("mango",), 150, "kg")),
    ("I am selling 20 pineapples at 40 rupees each", Offer(("pineapple",), 40, "each")),   # the number by the rupee word
    ("I am selling papaya", Offer(("papaya",), None, None)),
    ("I am selling mango and banana", Offer(("banana", "mango"), None, None)),
    ("We are selling ₹60 a kilo", Offer((), 60, "kg")),
])
def test_an_offer_is_read_for_its_item_its_price_and_its_unit(sentence, offer):
    assert read_offer(sentence) == offer


@pytest.mark.parametrize("sentence", [
    "I am selling tomatoes 2 kg for 50 rupees",       # a price for several cannot be said as a price for one
    "I am selling bananas, three dozen for a hundred rupees",
    "ನಾನು ಟೊಮೆಟೊ ಮಾರುತ್ತಿದ್ದೇನೆ, 2 ಕೆಜಿ 50 ರೂಪಾಯಿ",
    "I am selling guava, 30 or 40",                   # two numbers, and neither is marked as the price
])
def test_a_price_that_cannot_be_read_as_one_number_for_one_unit_is_left_out_not_guessed(sentence):
    offer = read_offer(sentence)
    assert offer is not None and len(offer.items) == 1 and offer.price is None and offer.unit is None


@pytest.mark.parametrize("sentence", [
    "selling price of onion in Kolar", "where can I sell tomato", "what is the price of pineapple",
    "ನಾನು ಟೊಮೆಟೊ ಮಾರುತ್ತಿದ್ದೇನೆ, ಬೆಲೆ ಎಷ್ಟು?", "ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?", "टमाटर बेच रहे हैं, भाव क्या है",
    "நான் தக்காளி விற்கிறேன், விலை என்ன", "I am selling tomato, what is the mandi price", "pineapple 40 rupees", "",
])
def test_a_question_or_a_sentence_without_i_am_selling_is_never_an_offer(sentence):
    assert read_offer(sentence) is None


def test_no_sentence_of_the_karnataka_set_or_of_the_test_lists_is_taken_for_an_offer():
    spoken = [line for case in CASES for line in case["say"]]
    listed = [item[lang] for item in TRY + FIVE for lang in ("kn", "hi", "ta", "te", "ml", "mr", "en")]
    assert len(spoken) > 1400 and not [line for line in spoken + listed if read_offer(line) is not None]


def test_the_extra_fruit_is_named_in_all_six_languages_and_clashes_with_no_crop():
    assert not set(nearby.EXTRA) & set(cat.CROPS) and len(nearby.ITEMS) == len(cat.CROPS) + len(nearby.EXTRA)
    for key, item in nearby.EXTRA.items():
        for lang in ("kn", "hi", "ta", "te", "ml", "mr", "en"):
            assert nearby.find_items(item[lang]) == [key], (key, lang)
    for crop in cat.CROPS.values():                    # no crop's own name is read as one of the extra fruit
        assert not set(nearby.find_items(crop["en"])) & set(nearby.EXTRA), crop["en"]


# ---------------------------------------------------------------- fresh fruit, vegetables and flowers
SAYING = {"kn": "ನಾನು %s ಮಾರುತ್ತಿದ್ದೇನೆ, ಕೆಜಿಗೆ 30 ರೂಪಾಯಿ", "hi": "हम %s बेच रहे हैं, 30 रुपये किलो",
          "ta": "நான் %s விற்கிறேன், கிலோ 30 ரூபாய்", "en": "I am selling %s, 30 rupees a kilo"}


def test_what_is_sold_fresh_is_sorted_into_fruit_vegetables_and_flowers():
    kinds = nearby.FRESH
    keys = [key for group in kinds.values() for key in group]
    assert sorted(kinds) == ["flower", "fruit", "vegetable"] and len(keys) == len(set(keys)) == 78
    assert (len(kinds["fruit"]), len(kinds["vegetable"]), len(kinds["flower"])) == (31, 36, 11)
    assert set(keys) <= set(nearby.ITEMS) and set(nearby.EXTRA) <= set(keys)     # every added item has a kind
    assert not set(keys) & {"tobacco", "cotton", "cocoon", "copra", "coffee"}        # what is not sold fresh has none


@pytest.mark.parametrize("key", [key for group in nearby.FRESH.values() for key in group])
def test_each_fresh_item_is_read_from_a_sellers_sentence_in_all_four_languages(key):
    for lang, saying in SAYING.items():
        assert read_offer(saying % nearby.ITEMS[key][lang]) == Offer((key,), 30, "kg"), (key, lang)


@pytest.mark.parametrize("sentence, items", [
    ("ನಾನು ದೊಣ್ಣೆ ಮೆಣಸಿನಕಾಯಿ ಮಾರುತ್ತಿದ್ದೇನೆ", ["capsicum"]),                # not capsicum and chilli
    ("हम शिमला मिर्च बेच रहे हैं", ["capsicum"]),
    ("I am selling bell pepper", ["capsicum"]),                                # not capsicum and pepper
    ("நான் குடை மிளகாய் விற்கிறேன்", ["capsicum"]),
    ("I am selling sweet potato", ["sweetpotato"]),                            # not sweet potato and potato
    ("ನಾನು ಮರ ಗೆಣಸು ಮಾರುತ್ತಿದ್ದೇನೆ", ["tapioca"]),                          # not tapioca and sweet potato
    ("I am selling tender coconut", ["tendercoconut"]),                        # not tender coconut and coconut
    ("हम नारियल पानी बेच रहे हैं", ["tendercoconut"]),
    ("हम पत्ता गोभी बेच रहे हैं", ["cabbage"]),                                 # cabbage, not cauliflower
    ("हम गोभी बेच रहे हैं", ["cauliflower"]),
    ("हम गांठ गोभी बेच रहे हैं", ["knolkhol"]),
    ("I am selling broad beans", ["avare"]),                                   # not field beans and beans
    ("I am selling beans", ["beans"]),
    ("நான் மல்லிகை விற்கிறேன்", ["jasmine"]),
    ("ನಾನು ಸೇವಂತಿಗೆ ಮತ್ತು ಕನಕಾಂಬರ ಮಾರುತ್ತಿದ್ದೇನೆ", ["chrysanthemum", "crossandra"]),
    ("I am selling tomato, cucumber and coriander", ["tomato", "coriander", "cucumber"]),
])
def test_a_name_inside_a_longer_name_is_one_item_not_two(sentence, items):
    assert nearby.find_items(sentence) == items


@pytest.mark.parametrize("sentence", [
    "நான் அவரை நேற்று பார்த்தேன்",            # "him", not field beans (அவரைக்காய்)
    "ಪಾಲಕರು ಶಾಲೆಗೆ ಬಂದರು",                   # "parents", not spinach (ಪಾಲಕ್)
    "ಅವರೆಲ್ಲ ಇಲ್ಲಿ ಇದ್ದಾರೆ",                  # "all of them", not field beans (ಅವರೆಕಾಯಿ)
    "सेम रेट है",                              # "same rate", not field beans (सेम फली)
    "पानी नहीं आ रहा है",                      # "water", not betel leaves (पान का पत्ता)
    "ಕಮಲಾ ಅವರ ಅಂಗಡಿ",                        # a name, not lotus
])
def test_everyday_words_are_not_taken_for_produce(sentence):
    assert not set(nearby.find_items(sentence)) & set(nearby.EXTRA)


def test_a_vegetable_and_a_flower_are_listed_and_found_like_fruit(market):
    for words, key in (("ನಾನು ಸೌತೆಕಾಯಿ ಮಾರುತ್ತಿದ್ದೇನೆ, ಕೆಜಿಗೆ 40 ರೂಪಾಯಿ", "cucumber"),
                       ("நான் மல்லிகை விற்கிறேன், கிலோ 400 ரூபாய்", "jasmine")):
        asked = market(words)
        assert asked["state"] == "CONFIRM" and asked.get("wants_place") and not market.stall.live(NOW)[1:]
        done = market("yes right", place=HERE)
        assert done["state"] == "ANSWER" and done["card"]["service"]["en"] == "Selling nearby"
        assert key in [listing.item for listing in market.stall.live(NOW)]


@pytest.mark.parametrize("given", [None, {}, {"lat": "x", "lon": 77.6}, {"lat": 91, "lon": 77.6}, {"lat": 12.8},
                                   {"lat": float("nan"), "lon": 77.6}, {"lat": 12.8, "lon": 181}, "12.8,77.6"])
def test_a_place_that_is_not_a_place_is_no_place(given):
    assert nearby.read_place(given) is None


def test_a_place_is_kept_to_about_a_metre_and_a_bad_accuracy_is_dropped():
    assert nearby.read_place(HERE) == Place(12.84512, 77.66012, 18.0)
    assert nearby.read_place({"lat": 12.8, "lon": 77.6, "accuracy": -4}) == Place(12.8, 77.6, None)


def test_distance_is_worked_out_on_the_ground_and_said_roughly():
    here, north = nearby.read_place(HERE), nearby.read_place(FIFTY_METRES_NORTH)
    assert 45 < nearby.metres_between(here, north) < 55
    assert nearby.distance_words(49.6)["en"] == "about 50 m" and nearby.distance_words(3)["en"] == "about 10 m"
    assert nearby.distance_words(1240)["en"] == "about 1.2 km" and "ಮೀಟರ್" in nearby.distance_words(50)["kn"]


# ---------------------------------------------------------------- the listings
def test_a_listing_ends_by_itself_after_four_hours():
    stall, here = Stall(), nearby.read_place(HERE)
    listing = stall.add("s1", Offer(("pineapple",), 40, "each"), here, NOW)
    assert listing.until - listing.at == dt.timedelta(hours=nearby.LISTING_HOURS) == dt.timedelta(hours=4)
    assert len(stall.live(NOW + dt.timedelta(hours=3, minutes=59))) == 1
    assert stall.live(NOW + dt.timedelta(hours=4)) == []


def test_saying_the_same_item_again_replaces_the_listing_and_a_seller_holds_five_at_most():
    stall, here = Stall(), nearby.read_place(HERE)
    stall.add("s1", Offer(("pineapple",), 40, "each"), here, NOW)
    stall.add("s1", Offer(("pineapple",), 35, "each"), here, NOW + dt.timedelta(minutes=5))
    assert [(x.item, x.price) for x in stall.live(NOW + dt.timedelta(minutes=6))] == [("pineapple", 35)]
    for n, item in enumerate(["mango", "banana", "papaya", "guava", "orange", "apple"]):
        stall.add("s1", Offer((item,), 10, "kg"), here, NOW + dt.timedelta(minutes=10 + n))
    mine = [x.item for x in stall.live(NOW + dt.timedelta(minutes=30))]
    assert len(mine) == nearby.MAX_PER_SELLER == 5 and "pineapple" not in mine and mine[-1] == "apple"
    assert stall.stop("s1") == 5 and stall.live(NOW + dt.timedelta(minutes=31)) == []


def test_a_buyer_is_shown_sellers_within_two_kilometres_nearest_first():
    stall, me = Stall(), nearby.read_place(HERE)
    stall.add("far", Offer(("mango",), 100, "kg"), Place(12.84512, 77.69, None), NOW)          # about 3.2 km east
    stall.add("mid", Offer(("pineapple",), 45, "each"), Place(12.8521, 77.66012, None), NOW)    # about 780 m north
    stall.add("close", Offer(("pineapple",), 40, "each"), nearby.read_place(FIFTY_METRES_NORTH), NOW)
    found = stall.near(me, NOW)
    assert [listing.seller for listing, _ in found] == ["close", "mid"]
    assert 45 < found[0][1] < 55 and 700 < found[1][1] < 850
    assert [listing.seller for listing, _ in stall.near(me, NOW, item="mango")] == []
    assert [listing.seller for listing, _ in stall.near(me, NOW, item="mango", km=5)] == ["far"]


def test_what_a_buyer_sees_is_the_item_the_price_the_distance_the_time_and_a_walking_link_and_nothing_else():
    stall = Stall()
    listing = stall.add("the-seller", Offer(("pineapple",), 40, "each"), nearby.read_place(HERE), NOW)
    view = nearby.seller_view(listing, 49.6)
    assert set(view) == {"id", "item", "price", "unit", "metres", "away", "listed", "rough", "walk"}
    assert view["unit"] is None                                    # sold each: a buyer's amount is a plain count
    assert "the-seller" not in str(view)
    assert view["item"]["kn"] == "ಅನಾನಸ್" and view["price"]["en"] == "40 rupees each"
    assert view["away"]["en"] == "about 50 m from you" and view["rough"] is False
    assert view["listed"]["en"] == "Said by the seller at 14:05. Here until 18:05."
    assert view["walk"] == "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=12.84512,77.66012"


# ---------------------------------------------------------------- the conversation with the seller
def test_an_offer_is_said_back_and_nothing_is_listed_until_the_seller_says_yes(market):
    out = market("ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ")
    assert out["state"] == "CONFIRM" and not out["card"] and out["wants_place"] is True
    assert [o["id"] for o in out["options"]] == ["yes", "no"]
    assert out["message"]["en"] == ("I understood this: you are selling pineapple, 40 rupees each. Shall I show this "
                                    "to buyers nearby, with the place where you are now, until 18:05? Say yes or no.")
    assert "ಅನಾನಸ್" in out["message"]["kn"] and "ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ" in out["message"]["kn"]
    assert out["explain"]["route"]["rule"] == "offer" and "shall the app show" in out["explain"]["waiting_for"]
    assert market.stall.live(NOW) == []


def test_typed_words_are_said_back_too_because_a_listing_shows_where_the_seller_is(market):
    out = market("I am selling pineapple, 40 rupees each", source="typed")
    assert out["state"] == "CONFIRM" and out["wants_place"] is True and market.stall.live(NOW) == []


def test_a_yes_without_a_place_lists_nothing_and_asks_for_location(market):
    market("I am selling pineapple, 40 rupees each")
    out = market("yes")
    assert out["state"] == "CONFIRM" and out["wants_place"] is True and not out["card"]
    assert out["message"]["en"].startswith("To show you to buyers nearby, the app needs your location.")
    assert market.stall.live(NOW) == [] and market.session.offer is not None
    out = market("yes right", place=HERE)                              # location allowed: the same offer is listed
    assert out["state"] == "ANSWER" and len(market.stall.live(NOW)) == 1


def test_a_yes_with_a_place_lists_the_offer_and_the_card_says_what_buyers_see(market):
    market("நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய்")
    out = market("ஆம் சரி", place=HERE)
    assert out["state"] == "ANSWER" and "wants_place" not in out
    card = out["card"]
    assert card["service"]["en"] == "Selling nearby"
    assert card["answer"]["en"] == ("Done. Buyers within 2 km can now see this: pineapple, 40 rupees each, at the "
                                    "place where you are, until 18:05.")
    assert "அன்னாசி" in card["answer"]["ta"] and "ஒன்று 40 ரூபாய்" in card["answer"]["ta"]
    assert "your own words" in card["source"]["en"] and "has not checked the produce or the price" in card["source"]["en"]
    assert card["share"]["en"] == ("pineapple for sale, 40 rupees each. The seller is here until 18:05: "
                                   "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=12.84512,77.66012")
    assert out["options"] == [{"id": "stall:stop", "label": STRINGS["sell_stop"]}]
    assert out["heard"] == "நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய்"
    assert out["explain"]["source"]["kind"] == "seller" and out["explain"]["waiting_for"] is None
    (listing,) = market.stall.live(NOW)
    assert (listing.item, listing.price, listing.unit, listing.place) == ("pineapple", 40, "each",
                                                                         Place(12.84512, 77.66012, 18.0))
    assert listing.seller == market.session.id and market.session.offer is None


def test_a_no_drops_the_offer_and_nothing_was_shown(market):
    market("I am selling pineapple, 40 rupees each")
    out = market("no", place=HERE)
    assert out["state"] == "LISTEN" and out["message"]["en"].startswith("All right. Nothing was shown to anyone.")
    assert market.stall.live(NOW) == [] and market.session.offer is None
    assert market("yes", place=HERE)["state"] != "ANSWER" and market.stall.live(NOW) == []   # a stray yes lists nothing


def test_the_yes_and_no_buttons_work_as_the_words_do(market):
    market("I am selling pineapple, 40 rupees each")
    assert market.tap("yes", place=HERE)["state"] == "ANSWER" and len(market.stall.live(NOW)) == 1
    market("I am selling mango, 150 rupees a kilo")
    assert market.tap("no")["state"] == "LISTEN" and [x.item for x in market.stall.live(NOW)] == ["pineapple"]


def test_stop_showing_me_ends_the_sellers_listings_at_once(market):
    market("I am selling pineapple, 40 rupees each")
    market("yes", place=HERE)
    out = market.tap("stall:stop")
    assert out["state"] == "LISTEN" and out["message"]["en"] == "You are no longer shown to buyers."
    assert market.stall.live(NOW) == []
    assert market.tap("stall:stop")["message"]["en"] == "Nothing of yours is being shown to buyers."


def test_a_reply_that_is_neither_yes_nor_no_is_asked_once_more_then_the_offer_is_dropped(market):
    market("I am selling pineapple, 40 rupees each")
    out = market("maybe later")
    assert out["state"] == "CONFIRM" and out["message"]["en"].startswith("Please say yes or no. I understood this:")
    out = market("Will it rain in Mandya this week?", place=HERE)
    assert market.session.offer is None and market.stall.live(NOW) == []
    assert out["state"] == "CONFIRM" and "Mandya" in out["message"]["en"]      # read as the weather question it is
    out = market("yes", place=HERE)                                            # this yes is to the weather question
    assert out["state"] == "ANSWER" and out["card"]["service"]["en"] != "Selling nearby"
    assert market.stall.live(NOW) == []


def test_a_new_offer_replaces_the_one_that_was_waiting(market):
    market("I am selling pineapple, 40 rupees each")
    out = market("I am selling pineapple, 35 rupees each")
    assert out["state"] == "CONFIRM" and "35 rupees each" in out["message"]["en"]
    market("yes", place=HERE)
    assert [(x.item, x.price) for x in market.stall.live(NOW)] == [("pineapple", 35)]


def test_an_offer_without_an_item_or_with_two_is_not_listed(market):
    out = market("We are selling ₹60 a kilo")
    assert out["state"] == "LISTEN" and out["message"]["en"].startswith("Please tell me what you are selling, in one sentence.")
    out = market("I am selling mango and banana")
    assert out["state"] == "LISTEN" and out["message"]["en"] == "One at a time, please. Say one item and its price."
    assert market.session.offer is None and market.stall.live(NOW) == []


def test_an_offer_with_a_price_for_several_is_said_back_without_a_price(market):
    out = market("I am selling tomatoes 2 kg for 50 rupees")
    assert out["state"] == "CONFIRM" and "you are selling tomato, without a price." in out["message"]["en"]


def test_a_tap_on_a_service_button_leaves_the_offer_and_a_later_yes_lists_nothing(market):
    market("I am selling pineapple, 40 rupees each")
    market.tap("service:helpline")
    assert market.session.offer is None
    market("yes", place=HERE)
    assert market.stall.live(NOW) == []


def test_the_six_services_answer_as_before_when_offers_are_taken(market):
    out = market("ಮಂಡ್ಯದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ?")
    assert out["state"] == "CONFIRM" and "wants_place" not in out and "ಮಂಡ್ಯ" in out["message"]["kn"]
    assert market("ಹೌದು ಸರಿ")["state"] == "ANSWER"
    assert market("selling price of onion in Kolar", source="typed")["explain"]["route"]["rule"] != "offer"


def test_without_a_stall_an_offer_is_read_as_any_other_sentence(ask):
    out = ask("I am selling pineapple, 40 rupees each", 0.9)
    assert "wants_place" not in out and out["explain"]["route"]["rule"] != "offer"


def test_starting_over_forgets_an_offer_that_was_waiting(market):
    market("I am selling pineapple, 40 rupees each")
    market.dialogue.turn(market.session, "start")
    assert market.session.offer is None
    market("yes", place=HERE)
    assert market.stall.live(NOW) == []


def test_the_backend_record_says_how_the_offer_was_handled(market):
    market("I am selling pineapple, 40 rupees each")
    out = market("yes", place=HERE)
    steps, evidence = " ".join(out["explain"]["steps"]), {e["fact"]: e for e in out["explain"]["evidence"]}
    assert "The seller said yes and the phone sent its place" in steps and "has not checked the produce" in steps
    assert evidence["Item for sale"]["value"] == "pineapple" and evidence["Price"]["value"] == "40 rupees each"
    assert evidence["Place"]["value"] == "the phone's location at the yes, good to about 18 m"
    assert "12.845" not in str(out["explain"])                       # the record names no coordinates


# ---------------------------------------------------------------- over HTTP: the seller, then the buyer
@pytest.fixture
def served(market):
    app = App(market.dialogue)
    server = make_server("127.0.0.1", 0, app)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % server.server_address[1], app
    server.shutdown()
    server.server_close()


def test_a_seller_lists_over_http_and_a_buyer_fifty_metres_away_sees_it(served):
    base, app = served
    _, said = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "confidence": 0.9,
                                        "text": "ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ"})
    assert said["state"] == "CONFIRM" and said["wants_place"] is True
    _, listed = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "confidence": 0.9, "text": "ಹೌದು ಸರಿ",
                                          "session_id": said["session_id"], "place": HERE})
    assert listed["state"] == "ANSWER" and listed["card"]["share"]["kn"].startswith("ಅನಾನಸ್ ಮಾರಾಟಕ್ಕಿದೆ")

    sessions = len(app.sessions.all())
    status, near = post(base + "/api/near", dict(FIFTY_METRES_NORTH, text="pineapple"))
    assert status == 200 and near["ok"] is True and near["km"] == 2.0 and near["hours"] == 4
    (seller,) = near["sellers"]
    assert seller["item"]["en"] == "pineapple" and seller["price"]["en"] == "40 rupees each"
    assert seller["away"]["en"] == "about 50 m from you" and seller["walk"].endswith("destination=12.84512,77.66012")
    assert near["looked_for"]["en"] == "pineapple" and near["none"] is None and near["unknown"] is None
    # the buyer's place is used and not kept: no conversation was made for it, and the reply does not repeat it
    assert len(app.sessions.all()) == sessions and "12.84557" not in str(near)
    assert said["session_id"] not in str(near)


def test_a_buyer_asking_for_something_else_or_from_far_away_is_told_plainly(served):
    base, _ = served
    _, said = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": "I am selling pineapple 40 rupees each"})
    post(base + "/api/turn", {"kind": "button", "choice": "yes", "session_id": said["session_id"], "place": HERE})
    _, mango = post(base + "/api/near", dict(FIFTY_METRES_NORTH, text="ಮಾವು"))
    assert mango["sellers"] == [] and mango["none"]["en"] == "No seller within 2 km of you has listed mango."
    _, far = post(base + "/api/near", {"lat": 13.0, "lon": 77.6})
    assert far["sellers"] == [] and far["none"]["en"] == ("No seller has listed anything within 2 km of you in the "
                                                         "last 4 hours.")
    _, odd = post(base + "/api/near", dict(FIFTY_METRES_NORTH, text="umbrella"))
    assert len(odd["sellers"]) == 1 and odd["unknown"]["en"].startswith("That item is not on the list")
    for bad in ({}, {"lat": 12.8}, {"lat": 200, "lon": 77.6}, {"lat": "here", "lon": "there"}):
        assert post(base + "/api/near", bad)[0] == 400


def test_the_buyers_page_and_its_files_are_served_and_the_page_keeps_no_place(served):
    base, _ = served
    for path, kind in (("/near", "text/html"), ("/static/near.js", "text/javascript"), ("/static/near.css", "text/css")):
        status, sent, body = get(base + path)
        assert status == 200 and sent.startswith(kind), path
    script = get(base + "/static/near.js")[2]
    assert "localStorage" not in script and "sessionStorage" not in script and "document.cookie" not in script
    assert 'send("/api/near", { lat: page.place.lat' in script and "?lat" not in script   # the place goes in the body
    ui = __import__("json").loads(get(base + "/api/ui")[2])
    assert (ui["stall"]["on"], ui["stall"]["km"], ui["stall"]["hours"]) == (True, 2.0, 4)
    assert ui["stall"]["lead"]["en"].startswith("Small businesses that said, in the last 4 hours, that they are selling fresh "
                                                "fruits, vegetables or flowers")


def test_flow_is_handed_the_extra_fruit_and_the_yes_and_no_words_while_an_offer_waits(market):
    for lang in ("kn", "hi", "ta", "te", "ml", "mr", "en"):
        words = dictionary_context(lang)
        assert nearby.EXTRA["pineapple"][lang] in words and len(words) <= MAX_DICTIONARY
    assert dictionary_context("kn", "crop") == [c["kn"] for c in cat.CROPS.values()]      # the crop reply is unchanged


# ---------------------------------------------------------------- picking it up with a code: no names, no numbers
def listed(stall, seller="the-seller", item="pineapple", at=NOW):
    return stall.add(seller, Offer((item,), 40, "each"), nearby.read_place(HERE), at)


def test_a_buyer_who_asks_is_given_a_four_digit_code_and_the_request_holds_nothing_about_the_buyer():
    stall = Stall()
    listing = listed(stall)
    ask = stall.ask(listing.id, "sent", NOW, metres=49.6)
    assert len(ask.code) == 4 and ask.code.isdigit() and len(ask.key) >= 20 and ask.key != ask.code
    assert set(vars(ask)) == {"key", "code", "listing", "how", "metres", "at", "until", "outcome",
                              "amount", "unit", "state"}                 # no name, no number, no place
    assert (ask.state, ask.amount, ask.unit) == ("asked", None, None)    # it waits for the seller's yes
    assert ask.metres == 50 and ask.until - ask.at == dt.timedelta(minutes=nearby.ASK_MINUTES)
    with pytest.raises(ValueError):
        stall.ask(listing.id, "phone me", NOW)
    with pytest.raises(LookupError):
        stall.ask("no-such-listing", "self", NOW)


def test_codes_for_one_listing_never_repeat_and_a_listing_holds_twenty_requests_at_most():
    stall = Stall()
    listing = listed(stall)
    codes = [stall.ask(listing.id, "self", NOW).code for _ in range(nearby.MAX_ASKS_PER_LISTING)]
    assert len(set(codes)) == 20
    with pytest.raises(LookupError):
        stall.ask(listing.id, "self", NOW)


def test_the_seller_is_told_the_code_and_what_became_of_it_and_never_the_buyers_key():
    stall = Stall()
    listing = listed(stall)
    ask = stall.ask(listing.id, "sent", NOW, metres=49.6)
    (pair,) = stall.asks_of("the-seller", NOW)
    view = nearby.ask_for_seller(*pair)
    assert set(view) == {"code", "state", "how", "item", "wants", "time", "away", "outcome", "say"}
    assert ask.key not in str(view) and view["state"] == "asked"
    assert view["say"]["en"] == "A buyer asks for pineapple. Can you keep it? Say yes or no."
    spaced = " ".join(ask.code)
    assert stall.answer("the-seller", True, NOW)[0] is ask
    view = nearby.ask_for_seller(*stall.asks_of("the-seller", NOW)[0])
    assert view["say"]["en"] == ("A buyer is sending someone to pick up pineapple. Give it to the person who says "
                                 "the code %s." % spaced)
    assert view["away"]["en"] == "about 50 m away" and view["outcome"] is None
    settled, _ = stall.settle(ask.key, "refused", NOW + dt.timedelta(minutes=5))
    assert settled.outcome == "refused"
    view = nearby.ask_for_seller(*stall.asks_of("the-seller", NOW + dt.timedelta(minutes=6))[0])
    assert view["say"]["en"] == ("Code %s: pineapple was not taken. The person who came said the quality was not "
                                 "good." % spaced)
    assert stall.settle(ask.key, "taken", NOW + dt.timedelta(minutes=7))[0].outcome == "refused"   # said once
    assert stall.asks_of("another-seller", NOW) == []


def test_what_the_buyer_is_given_is_the_code_and_for_someone_sent_a_note_to_hand_them():
    stall = Stall()
    listing = listed(stall)
    waiting = nearby.ask_for_buyer(stall.ask(listing.id, "sent", NOW), listing)
    assert waiting["code"] is None and waiting["note"] is None and waiting["state"] == "asked"   # no code before the yes
    assert waiting["told"]["en"] == "Asked: pineapple. Waiting for the seller to say yes."
    assert len([d for d in str(waiting).replace(waiting["key"], "") if d.isdigit()]) < 30 and "code is" not in str(waiting)
    ask, _ = stall.answer("the-seller", True, NOW)
    sent = nearby.ask_for_buyer(ask, listing)
    assert sent["code"] == ask.code and sent["state"] == "agreed"
    assert sent["told"]["en"] == "Your code is %s. The seller hands the item to the person who says it." % sent["code"]
    note = sent["note"]["en"]
    assert "Pick up pineapple from the seller at this place" in note and "destination=12.84512,77.66012" in note
    assert "street" not in note and "fruit" not in note            # the same note serves vegetables and flowers
    assert "Say the code %s to the seller" % sent["code"] in note and "If it is not good, do not take it." in note
    assert "the-seller" not in str(sent)
    stall.ask(listing.id, "self", NOW)
    assert nearby.ask_for_buyer(stall.answer("the-seller", True, NOW)[0], listing)["note"] is None


def test_a_code_ends_after_forty_five_minutes_or_with_the_listing_and_survives_a_change_of_price():
    stall = Stall()
    listing = listed(stall)
    ask = stall.ask(listing.id, "self", NOW)
    again = listed(stall, at=NOW + dt.timedelta(minutes=10))                  # the seller says the item again
    assert again.id != listing.id
    assert [a.code for a, x in stall.asks_of("the-seller", NOW + dt.timedelta(minutes=11)) if x.id == again.id] == [ask.code]
    assert stall.asks_of("the-seller", NOW + dt.timedelta(minutes=46)) == []
    with pytest.raises(LookupError):
        stall.settle(ask.key, "taken", NOW + dt.timedelta(minutes=46))
    late = stall.ask(again.id, "self", NOW + dt.timedelta(hours=4))            # ten minutes before the listing ends
    assert late.until == again.until
    fresh = stall.ask(again.id, "self", NOW + dt.timedelta(hours=4, minutes=5))
    stall.stop("the-seller")
    with pytest.raises(LookupError):
        stall.settle(fresh.key, "taken", NOW + dt.timedelta(hours=4, minutes=6))


def test_a_pickup_over_http_from_the_request_to_the_refusal(served):
    base, app = served
    _, said = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": "I am selling soursop, 120 rupees a kilo"})
    assert "you are selling soursop, 120 rupees a kilo" in said["message"]["en"]
    post(base + "/api/turn", {"kind": "button", "choice": "yes", "session_id": said["session_id"], "place": HERE})
    (seller,) = post(base + "/api/near", FIFTY_METRES_NORTH)[1]["sellers"]

    sessions = len(app.sessions.all())
    status, mine = post(base + "/api/ask", dict(FIFTY_METRES_NORTH, listing=seller["id"], how="sent", amount="2 kilos"))
    assert status == 200 and mine["ok"] is True and mine["state"] == "asked" and mine["code"] is None
    assert mine["told"]["en"] == "Asked: soursop, 2 kg. Waiting for the seller to say yes." and mine["note"] is None
    assert said["session_id"] not in str(mine) and "12.84557" not in str(mine) and len(app.sessions.all()) == sessions
    assert post(base + "/api/ask/status", {"key": mine["key"]})[1]["state"] == "asked"

    _, stall = post(base + "/api/stall", {"session_id": said["session_id"]})
    assert stall["listings"] == 1 and [a["state"] for a in stall["asks"]] == ["asked"]
    assert stall["asks"][0]["say"]["en"] == "A buyer asks for soursop, 2 kg. Can you keep it? Say yes or no."
    assert stall["asks"][0]["away"]["en"] == "about 50 m away" and mine["key"] not in str(stall)
    assert "12.84557" not in str(stall)                                   # the buyer's place is nowhere in it
    assert post(base + "/api/stall", {"session_id": "someone-else"})[1]["asks"] == []

    # the seller says yes, as a spoken word: only now is there a code, and it is the same on both sides
    _, kept = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "confidence": 0.9, "text": "Yes",
                                        "session_id": said["session_id"]})
    code = kept["ask_answered"]["code"]
    assert kept["ask_answered"]["state"] == "agreed" and kept["state"] == "LISTEN"
    assert kept["say"]["en"] == ("Kept: soursop, 2 kg. The code is %s. Hand it over to the person who says this "
                                 "code." % " ".join(code))
    _, mine = post(base + "/api/ask/status", {"key": mine["key"]})
    assert mine["state"] == "agreed" and mine["code"] == code and mine["note"]["en"].count(code) == 1
    assert mine["wants"]["en"] == "2 kg"

    _, done = post(base + "/api/ask/done", {"key": mine["key"], "outcome": "refused"})
    assert done == {"ok": True, "outcome": "refused", "say": STRINGS_FILLED("ask_done_refused")}
    _, stall = post(base + "/api/stall", {"session_id": said["session_id"]})
    assert stall["asks"][0]["outcome"] == "refused" and "quality was not good" in stall["asks"][0]["say"]["en"]


# ---------------------------------------------------------------- how much, and the seller's yes
@pytest.mark.parametrize("sentence, offer", [
    ("I am selling tomato, 20 kilos, 30 rupees a kilo", Offer(("tomato",), 30, "kg", 20, "kg")),
    ("I am selling tomato, 30 rupees a kilo, 20 kg", Offer(("tomato",), 30, "kg", 20, "kg")),
    ("ನಾನು ಟೊಮೆಟೊ ಮಾರುತ್ತಿದ್ದೇನೆ, 20 ಕೆಜಿ ಇದೆ, ಕೆಜಿಗೆ 30 ರೂಪಾಯಿ", Offer(("tomato",), 30, "kg", 20, "kg")),
    ("हम टमाटर बेच रहे हैं, 20 किलो है, 30 रुपये किलो", Offer(("tomato",), 30, "kg", 20, "kg")),
    ("நான் தக்காளி விற்கிறேன், 20 கிலோ இருக்கு, கிலோ 30 ரூபாய்", Offer(("tomato",), 30, "kg", 20, "kg")),
    ("I am selling banana, 5 dozen, 40 rupees a dozen", Offer(("banana",), 40, "dozen", 5, "dozen")),
    ("I am selling pineapple, 10 kg, 40 rupees each", Offer(("pineapple",), 40, "each", 10, "kg")),
    ("I am selling tomato, 2 kg for 50 rupees", Offer(("tomato",), None, None)),          # a price for several
    ("I am selling tomato, 20 kilos, 30 a kilo", Offer(("tomato",), None, None)),         # no rupee word: not sure
    ("I am selling tomato, 20 kilos and 5 kilos, 30 rupees a kilo", Offer(("tomato",), None, None)),
    ("I am selling tomato 1 kilo 30 rupees", Offer(("tomato",), 30, "kg")),
])
def test_how_much_there_is_is_read_apart_from_the_price_and_a_price_for_several_is_still_not_a_price(sentence, offer):
    assert read_offer(sentence) == offer


def test_how_much_there_is_is_said_back_and_shown_to_buyers_as_said(market):
    asked = market("I am selling tomato, 20 kilos, 30 rupees a kilo")
    assert "you are selling tomato, 30 rupees a kilo, 20 kg in all." in asked["say"]["en"]
    assert "ನೀವು ಟೊಮೆಟೊ ಮಾರುತ್ತಿದ್ದೀರಿ, ಕೆಜಿಗೆ 30 ರೂಪಾಯಿ, ಒಟ್ಟು 20 ಕೆಜಿ." in asked["say"]["kn"]
    market("yes right", place=HERE)
    (listing,) = market.stall.live(NOW)
    assert (listing.price, listing.unit, listing.stock, listing.stock_unit) == (30, "kg", 20, "kg")
    view = nearby.seller_view(listing, 50)
    assert view["price"]["en"] == "30 rupees a kilo, 20 kg in all" and view["unit"]["en"] == "1 kg"


@pytest.mark.parametrize("typed, listed_in, amount", [
    ("5", "kg", (5, "kg")), ("5 kilos", None, (5, "kg")), ("೫ ಕೆಜಿ", "each", (5, "kg")), ("five", "kg", (5, "kg")),
    ("I want 5 kilo", None, (5, "kg")), ("2 dozen", "kg", (2, "dozen")), ("3", "each", (3, None)),
    ("12", "dozen", (12, "dozen")), ("", "kg", (None, None)), ("0", "kg", (None, None)),
    ("1500", "kg", (None, None)), ("some", "kg", (None, None)),
])
def test_how_much_a_buyer_asks_for_is_the_first_number_and_the_sellers_unit_when_none_is_said(typed, listed_in, amount):
    assert nearby.read_amount(typed, listed_in) == amount


def test_the_seller_answers_the_oldest_request_once_and_a_no_gives_nobody_a_code():
    stall = Stall()
    listing = listed(stall)
    first = stall.ask(listing.id, "self", NOW, amount=3)
    second = stall.ask(listing.id, "self", NOW + dt.timedelta(seconds=5), amount=1)
    assert [a.code for a, _ in stall.waiting_of("the-seller", NOW)] == [first.code, second.code]
    assert stall.answer("another-seller", True, NOW) is None             # only the seller's own word counts
    assert stall.answer("the-seller", False, NOW)[0] is first and first.state == "declined"
    declined = nearby.ask_for_buyer(first, listing)
    assert declined["code"] is None and first.code not in str(declined).replace(first.key, "")
    assert declined["told"]["en"] == "The seller cannot keep pineapple for you now. Nothing is booked."
    assert stall.answer("the-seller", True, NOW, code=first.code) is None                # said once
    assert stall.answer("the-seller", True, NOW, code=second.code)[0] is second and second.state == "agreed"
    assert stall.waiting_of("the-seller", NOW) == [] and stall.answer("the-seller", True, NOW) is None
    assert nearby.ask_for_seller(first, listing)["say"]["en"] == "You said no to a buyer who asked for pineapple."
    assert stall.look(second.key, NOW)[0] is second
    with pytest.raises(LookupError):
        stall.look("not-a-key", NOW)


def test_a_spoken_yes_or_no_answers_a_waiting_buyer_and_only_when_the_app_has_no_question_of_its_own(market):
    market("I am selling tomato, 30 rupees a kilo")
    market("yes right", place=HERE)
    (listing,) = market.stall.live(NOW)
    nobody = market("yes")                                               # no buyer has asked: an ordinary yes
    assert "ask_answered" not in nobody
    ask = market.stall.ask(listing.id, "self", NOW, metres=50, amount=5, unit="kg")
    other = market("What is the tomato price in Kolar?")                 # a question of the seller's own comes first
    assert "ask_answered" not in other and ask.state == "asked"
    while market.session.pending:                                        # the app's own question is answered first
        assert "ask_answered" not in market("no")
    said = market("ಹೌದು ಸರಿ")
    assert said["ask_answered"] == {"code": ask.code, "state": "agreed"} and ask.state == "agreed"
    assert said["say"]["kn"] == "ಇಡಲಾಗಿದೆ: ಟೊಮೆಟೊ, 5 ಕೆಜಿ. ಕೋಡ್ %s. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ." % " ".join(ask.code)
    assert said["options"] == [{"id": "stall:stop", "label": STRINGS_FILLED("sell_stop")}]
    again = market.stall.ask(listing.id, "sent", NOW, amount=2, unit="kg")
    declined = market("no")
    assert declined["ask_answered"] == {"code": again.code, "state": "declined"}
    assert declined["say"]["en"] == "All right. The buyer is told that you cannot keep tomato. No code was given."
    assert again.code not in str(declined["say"])


def test_a_tap_on_yes_beside_a_request_answers_that_request_and_a_tap_with_nobody_waiting_says_so(market):
    market("I am selling tomato, 30 rupees a kilo")
    market("yes right", place=HERE)
    (listing,) = market.stall.live(NOW)
    first = market.stall.ask(listing.id, "self", NOW)
    second = market.stall.ask(listing.id, "self", NOW + dt.timedelta(seconds=1))
    tapped = market.tap("ask:yes:" + second.code)
    assert tapped["ask_answered"] == {"code": second.code, "state": "agreed"} and first.state == "asked"
    assert tapped["say"]["en"].startswith("Kept: tomato. The code is %s." % " ".join(second.code))
    market.tap("ask:no:" + first.code)
    assert first.state == "declined"
    assert market.tap("ask:yes:" + first.code)["say"]["en"] == "No buyer is waiting for an answer now."


def test_asking_a_seller_who_has_gone_or_ending_with_a_wrong_key_is_told_plainly(served):
    base, _ = served
    _, gone = post(base + "/api/ask", {"listing": "no-such-listing", "how": "self"})
    assert gone["ok"] is False and gone["say"]["en"].startswith("This seller is no longer listed")
    assert post(base + "/api/ask/done", {"key": "not-a-key", "outcome": "taken"})[1]["ok"] is False
    assert post(base + "/api/ask/done", {"key": "not-a-key", "outcome": "stolen"})[0] == 400
    assert post(base + "/api/stall", {})[0] == 400


@pytest.mark.parametrize("sentence, item", [
    ("I am selling sour soup, 120 rupees a kilo", "soursop"), ("I am selling star fruit 60 rupees a kg", "starfruit"),
    ("I am selling Indian plum, 40 rupees a kilo", "ber"), ("I am selling wood apple each 30 rupees", "woodapple"),
    ("I am selling ice apple, 100 rupees a dozen", "iceapple"), ("ನಾನು ಲಕ್ಷ್ಮಣ ಫಲ ಮಾರುತ್ತಿದ್ದೇನೆ, ಕೆಜಿಗೆ 120 ರೂಪಾಯಿ", "soursop"),
    ("நான் நுங்கு விற்கிறேன், டஜன் 100 ரூபாய்", "iceapple"), ("हम बेर बेच रहे हैं, 40 रुपये किलो", "ber"),
    ("நான் முள் சீத்தாப்பழம் விற்கிறேன், கிலோ 150 ரூபாய்", "soursop"), ("ನಾನು ನೆಲ್ಲಿಕಾಯಿ ಮಾರುತ್ತಿದ್ದೇನೆ", "amla"),
    ("हम जामुन बेच रहे हैं, 80 रुपये किलो", "jamun"),
])
def test_the_fruit_of_the_villages_is_read_and_named_without_any_word_on_health(sentence, item):
    assert read_offer(sentence).items == (item,)
    for line in STRINGS.values():
        assert not any(word in line["en"].lower() for word in ("health", "cure", "immunity", "organic"))


def STRINGS_FILLED(key):
    return {lang: STRINGS[key][lang] for lang in ("kn", "hi", "ta", "te", "ml", "mr", "en")}


# ------------------------------------------------------------------ a voice keyboard's spellings
@pytest.mark.parametrize("sentence", [
    "I am selling tomato, 20 kilos, 30 rupees a kilo.",
    "I'm selling tomatoes, 20 kg, ₹30 a kilo.",
    "I am selling tomato, twenty kilos, thirty rupees a kilo",              # numbers written as words
    "I am selling tomato, 20 kilos, thirty rupees a kilo",
    "I am selling tomatoes — 20 kg at ₹30/kg.",
    "I am selling 20 kilos of tomatoes at 30 rupees a kilo.",
    "I am selling Tomato, 20 Kilos, 30 Rupees a Kilo.",
    "நான் தக்காளி விற்கிறேன், 20 கிலோ, கிலோ 30 ரூபாய்.",
    "நான் தக்காளி விற்கிறேன். 20 கிலோ இருக்கு. கிலோ 30 ரூபாய்.",
    "நான் தக்காளி விற்கிறேன், 20 கிலோ, கிலோவுக்கு 30 ரூபாய்",
    "நான் தக்காளி விற்கிறேன், 20 கிலோ, கிலோ ரூ. 30",
    "நான் தக்காளி விக்குறேன், 20 கிலோ, கிலோ 30 ரூபாய்",                       # the everyday verb
    "நான் தக்காளி விற்குறேன், 20 கிலோ, கிலோ 30 ரூபாய்",
    "நாங்கள் தக்காளி விக்கிறோம், 20 கிலோ, கிலோ 30 ரூபாய்",
    "நான் tomato விற்கிறேன், 20 kg, கிலோ 30 ரூபாய்",                          # Tamil with English words
])
def test_one_offer_is_read_the_same_however_a_voice_keyboard_writes_it(sentence):
    assert read_offer(sentence) == Offer(("tomato",), 30, "kg", 20, "kg")


@pytest.mark.parametrize("words, digits", [
    ("twenty kilos, thirty-five rupees a kilo", "20 kilos, 35 rupees a kilo"),
    ("one hundred and twenty rupees a kilo", "120 rupees a kilo"),
    ("hundred rupees a dozen", "100 rupees a dozen"),
    ("nine hundred and ninety nine", "999"),
    ("30 rupees for one", "30 rupees for one"),                                # "one" stays a word
    ("one kilo thirty rupees", "one kilo 30 rupees"),
    ("half a kilo for twenty rupees", "half a kilo for 20 rupees"),
    ("கிலோ முப்பது ரூபாய்", "கிலோ முப்பது ரூபாய்"),                               # only English words are read
])
def test_english_number_words_are_read_as_digits(words, digits):
    assert nearby._digits(words) == digits


@pytest.mark.parametrize("sentence, price, unit, stock", [
    ("I am selling tomato, thirty rupees a kilo", 30, "kg", None),
    ("I am selling banana, sixty rupees a dozen, ten dozen", 60, "dozen", 10),
    ("I am selling coconut, thirty rupees for one", 30, "each", None),
    ("I am selling tomato, five kilos, one hundred and twenty rupees a kilo", 120, "kg", 5),
    ("I am selling tomato, two kilos for fifty rupees", None, None, None),     # a price for several, in words too
    ("I am selling banana, three dozen for a hundred", None, None, None),
    ("I am selling tomato, half a kilo for twenty rupees", None, None, None),
])
def test_number_words_follow_the_same_rules_as_digits(sentence, price, unit, stock):
    offer = read_offer(sentence)
    assert (offer.price, offer.unit, offer.stock) == (price, unit, stock)


def test_tamil_number_words_are_not_guessed():
    """A price in Tamil words is not read yet: the listing goes without a price, and the say-back says so."""
    offer = read_offer("நான் தக்காளி விற்கிறேன், கிலோ முப்பது ரூபாய்")
    assert offer == Offer(("tomato",), None, None)
