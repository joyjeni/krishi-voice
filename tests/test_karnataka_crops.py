"""Every food crop grown in Karnataka, by name (the owner's ask, 12 Dec 2026).

Each crop is looked for three ways: its English name, its English plural ("lemons"), and its Kannada name. Then a
farmer asks in Kannada to see videos of it, and the app must search YouTube for that crop and no other.

The list follows the crops of Karnataka's agriculture and horticulture departments: cereals and millets, pulses,
oilseeds, sugarcane, vegetables, fruits, spices and plantation crops. Medicinal plants of India are checked at the
end. The Kannada names are the ones in plants.py and catalogue.py; they have not been checked by a Kannada speaker.
"""
import pytest

from conftest import NOW
from krishi_voice.dialogue import Dialogue, Sessions
from krishi_voice.plants import PLANTS, find_plants
from krishi_voice.prices import PriceBook
from krishi_voice.weather import Forecasts

KARNATAKA_FOOD = {
    "cereals and millets": ["paddy", "ragi", "jowar", "maize", "wheat", "bajra", "foxtailmillet", "littlemillet",
                            "kodomillet", "prosomillet", "barnyardmillet"],
    "pulses": ["tur", "bengalgram", "greengram", "blackgram", "horsegram", "cowpea", "avare", "lentil", "peas",
               "rajma", "soybean", "mothbean"],
    "oilseeds": ["groundnut", "sunflower", "sesame", "safflower", "mustard", "linseed", "niger"],
    "sugar": ["sugarcane"],
    "vegetables": ["tomato", "onion", "potato", "brinjal", "chilli", "okra", "beans", "cabbage", "cauliflower",
                   "carrot", "beetroot", "radish", "cucumber", "bittergourd", "bottlegourd", "ridgegourd",
                   "snakegourd", "spongegourd", "pumpkin", "ashgourd", "ivygourd", "chowchow", "drumstick",
                   "capsicum", "clusterbean", "knolkhol", "sweetpotato", "tapioca", "colocasia", "yam", "garlic",
                   "coriander", "methi", "dill", "amaranth", "spinach", "curryleaf", "mint", "mushroom", "gherkin"],
    "fruits": ["mango", "banana", "grapes", "pomegranate", "papaya", "sapota", "guava", "jackfruit", "pineapple",
               "watermelon", "muskmelon", "lemon", "orange", "sweetlime", "custardapple", "fig", "jamun", "amla",
               "ber", "tamarind", "dragonfruit", "avocado", "strawberry", "passionfruit", "rambutan", "mangosteen",
               "kokum", "karonda"],
    "plantation and spices": ["coconut", "cashew", "arecanut", "coffee", "tea", "pepper", "cardamom", "ginger",
                              "turmeric", "cinnamon", "clove", "nutmeg", "vanilla", "cocoa", "betelleaf"],
}
CROPS = [key for group in KARNATAKA_FOOD.values() for key in group]

MEDICINAL = ["tulsi", "butterflypea", "ashwagandha", "aloevera", "neem", "brahmi", "giloy", "shatavari", "stevia",
             "lemongrass", "vetiver", "sarpagandha", "safedmusli", "isabgol", "senna", "kalmegh", "longpepper",
             "mulethi", "bael", "arjuna", "ajwain", "kalonji", "coleus", "citronella", "noni", "henna", "gotukola",
             "adulsa", "punarnava", "sandalwood", "periwinkle", "hibiscus"]


class AnyYouTube:
    """YouTube's answers, made up: two good videos for any search."""

    def __init__(self):
        self.calls = []

    def __call__(self, path, params):
        self.calls.append((path, dict(params)))
        if path == "search":
            return {"items": [{"id": {"videoId": vid}} for vid in ("Farmer00001", "Farmer00002")]}
        if path == "videos":
            return {"items": [{"id": vid, "snippet": {"title": "farming " + vid, "channelTitle": "Raitha",
                                                      "description": "", "tags": [], "liveBroadcastContent": "none"},
                               "statistics": {"viewCount": "9000", "likeCount": "400", "commentCount": "30"},
                               "status": {"embeddable": True}} for vid in ("Farmer00001", "Farmer00002")]}
        if path == "commentThreads":
            return {"items": [{"snippet": {"topLevelComment": {"snippet": {"textDisplay": "ಉಪಯುಕ್ತ"}}}}]}
        raise AssertionError(path)


def plural(name):
    return name if name.endswith("s") else name[:-1] + "ies" if name.endswith("y") else \
        name + "es" if name.endswith(("o", "sh", "ch")) else name + "s"


def test_the_list_has_no_crop_twice_and_every_crop_is_known():
    assert len(CROPS) == len(set(CROPS)) and len(CROPS) >= 110 and not set(CROPS) & set(MEDICINAL)
    assert [key for key in CROPS + MEDICINAL if key not in PLANTS] == []


@pytest.mark.parametrize("key", CROPS + MEDICINAL)
def test_each_crop_is_found_by_its_english_name_its_plural_and_its_kannada_name(key):
    plant = PLANTS[key]
    assert key in find_plants(plant["en"]), plant["en"]
    if " " not in plant["en"] and len(plant["en"]) >= 4:
        said = plural(plant["en"])
        assert key in find_plants("how to grow " + said), said
    assert key in find_plants(plant["kn"]), plant["kn"]


def test_lemons_and_butterfly_pea_are_understood():
    assert find_plants("how to grow lemons") == ["lemon"]
    assert find_plants("butterfly pea cultivation") == ["butterflypea"]
    assert find_plants("ಶಂಖಪುಷ್ಪ ಬೆಳೆ") == ["butterflypea"]
    assert find_plants("how many tiles for the shed") == []          # "til" (sesame) has no plural form


@pytest.fixture(scope="module")
def farm(tmp_path_factory):
    path = tmp_path_factory.mktemp("prices") / "prices.csv"
    path.write_text("", encoding="utf-8")
    from conftest import FakeWeather
    from krishi_voice.youtube import Finder
    clock = lambda: NOW
    get = AnyYouTube()
    return Dialogue(Forecasts(fetch=FakeWeather(), clock=clock), PriceBook(str(path)), clock=clock,
                    finder=Finder("test-key", get=get, clock=lambda: 1_800_000_000)), get


@pytest.mark.parametrize("key", CROPS + MEDICINAL)
def test_a_kannada_request_for_videos_of_each_crop_searches_for_that_crop(farm, key):
    d, get = farm
    plant = PLANTS[key]
    r = d.turn(Sessions().get(None), "utterance", plant["kn"] + " ವಿಡಿಯೋ ತೋರಿಸಿ", confidence=0.9, source="typed")
    assert r["explain"]["route"]["rule"] == "videos", (key, r["say"]["en"], r["explain"]["steps"])
    assert r.get("videos") and r["videos"][0]["crops"] == [plant["en"]], (key, r["videos"][0].get("crops"))
    search = [params for path, params in get.calls if path == "search"][-1]
    assert search["q"].startswith(plant["kn"]), (key, search["q"])
