"""The Karnataka-wide set of spoken questions (tests/karnataka_set.py): every question, and the totals.

The forecast and the prices used here are test data. What is tested is what the app understands and
what it does when it does not understand, not the numbers in an answer.
"""
import collections

import pytest

from conftest import NOW, FakeWeather
from karnataka_set import CASES, price_rows, run_case
from krishi_voice import catalogue as cat
from krishi_voice.dialogue import Dialogue
from krishi_voice.prices import PriceBook
from krishi_voice.weather import Forecasts


@pytest.fixture(scope="module")
def spoken(tmp_path_factory):
    path = tmp_path_factory.mktemp("prices") / "prices.csv"
    path.write_text(price_rows(), encoding="utf-8")
    clock = lambda: NOW
    return Dialogue(Forecasts(fetch=FakeWeather(), clock=clock), PriceBook(str(path)), clock=clock)


@pytest.fixture(scope="module")
def results(spoken):
    return [run_case(spoken, case) for case in CASES]


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_each_spoken_question(spoken, case):
    out = run_case(spoken, case)
    assert out["passed"], (case["say"], case["want"], out["result"], out["said"])


def test_no_spoken_question_is_answered_before_the_app_has_said_it_back(results):
    assert [r["id"] for r in results if r["result"] == "unchecked"] == []


def test_the_app_never_says_back_a_different_question_from_the_one_asked(results):
    assert [r["id"] for r in results if r["result"] == "wrong"] == []


def test_the_set_covers_every_district_every_crop_and_every_service():
    districts = collections.Counter(c["want"].get("district") for c in CASES if c["want"].get("district"))
    crops = collections.Counter(c["want"].get("crop") for c in CASES if c["want"].get("crop"))
    services = {c["want"].get("service") for c in CASES} - {None}
    assert set(districts) == set(cat.DISTRICTS) and min(districts.values()) >= 20
    assert set(crops) == set(cat.CROPS) and min(crops.values()) >= 6
    assert services == set(cat.SERVICES)
    assert len({c["id"] for c in CASES}) == len(CASES)


def test_the_totals_the_readme_quotes(results):
    by_group = collections.defaultdict(collections.Counter)
    for r in results:
        by_group[r["group"]][r["result"]] += 1
    totals = collections.Counter(r["result"] for r in results)
    assert len(results) == 1423 and all(r["passed"] for r in results)
    assert dict(totals) == {"right": 1071, "asked": 26, "asked for the district": 30, "refused": 296}
    # the two groups where a sentence may fairly be lost: how many the app still understood
    assert dict(by_group["everyday and regional speech"]) == {"right": 48, "asked": 1, "refused": 1,
                                                              "asked for the district": 2}
    assert dict(by_group["heard by Chrome"]) == {"right": 43, "refused": 21, "asked": 3,
                                                 "asked for the district": 5}
    # a district said in reply, as Chrome heard it: alone (one of the 31 was not heard at all), and with ಜಿಲ್ಲೆ
    assert dict(by_group["heard by Chrome: a district said alone"]) == {"right": 20, "asked for the district": 10}
    assert dict(by_group["heard by Chrome: a district said with the word district"]) == {
        "right": 30, "asked for the district": 1}
    assert dict(by_group["heard by Chrome: sentences of this set"]) == {"right": 26, "asked": 4, "refused": 9}
    # everything else is exact: understood where there is a service, not answered where there is none
    strict = {g: dict(c) for g, c in by_group.items()
              if g != "everyday and regional speech" and not g.startswith("heard by Chrome")}
    assert strict == {
        "weather": {"right": 155}, "weather with a reason": {"right": 31}, "weather, other names": {"right": 50},
        "weather, English spellings": {"right": 80}, "weather, district in a second turn": {"right": 62},
        "weather, a town that is not a district": {"asked for the district": 12},
        "price": {"right": 220}, "price, district in a second turn": {"right": 55},
        "price, crop in a second turn": {"right": 55}, "pest": {"right": 159}, "PM-KISAN": {"right": 16},
        "crop insurance": {"right": 15, "asked": 2}, "helpline": {"right": 6},
        "two services in one sentence": {"asked": 6},
        "not covered: fertilizer": {"refused": 55}, "not covered: seed and sowing": {"refused": 55},
        "not covered: growing a crop": {"refused": 55}, "not covered: other topics": {"refused": 46},
        "not about farming": {"refused": 12}, "one word": {"asked": 10, "refused": 42},
    }
