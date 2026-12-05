"""Shared test pieces. The forecast below is made-up test data, used only to check the arithmetic."""
import datetime as dt
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from krishi_voice.dialogue import Dialogue, Sessions          # noqa: E402
from krishi_voice.prices import PriceBook                     # noqa: E402
from krishi_voice.weather import IST, Forecasts               # noqa: E402

NOW = dt.datetime(2026, 11, 27, 14, 5, tzinfo=IST)

# Hand-checked: rain days (1 mm or more) = 28 Nov, 29 Nov, 2 Dec = 3; total = 18.0 mm; wettest = 29 Nov.
TEST_FORECAST = {
    "time": ["2026-11-27", "2026-11-28", "2026-11-29", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"],
    "precipitation_sum": [0.0, 4.2, 12.5, 0.3, 0.0, 1.0, 0.0],
    "precipitation_probability_max": [5, 60, 85, 20, 5, 40, 10],
}


class FakeWeather:
    """Stands in for the network. Counts calls; can be switched to fail."""

    def __init__(self):
        self.calls, self.down, self.daily = [], False, TEST_FORECAST

    def __call__(self, lat, lon):
        from krishi_voice.weather import WeatherUnavailable
        self.calls.append((lat, lon))
        if self.down:
            raise WeatherUnavailable("test: network is down")
        return self.daily


@pytest.fixture
def weather():
    return FakeWeather()


@pytest.fixture
def price_file(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text("market,crop,date,price_rs_per_quintal\n", encoding="utf-8")
    return path


@pytest.fixture
def dialogue(weather, price_file):
    clock = lambda: NOW
    return Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock)


@pytest.fixture
def session():
    return Sessions().get(None)


@pytest.fixture
def ask(dialogue, session):
    """ask("sentence") sends a typed sentence; ask("sentence", 0.6) sends it as heard by the microphone."""
    def _ask(text, confidence=None, typed=None):
        typed = confidence is None if typed is None else typed
        return dialogue.turn(session, "utterance", text, confidence=confidence, source="typed" if typed else "mic")
    return _ask


@pytest.fixture
def hear(ask):
    """hear("sentence") is a farmer speaking. The sentence arrives by microphone, the app says back what it
    understood, the farmer says yes, and the answer comes. Returns the answer. hear.check is what the app
    said back."""
    def _hear(text, confidence=0.9, yes="ಹೌದು"):
        _hear.check = ask(text, confidence)
        assert _hear.check["state"] == "CONFIRM" and _hear.check["card"] is None, _hear.check["say"]["en"]
        assert _hear.check["explain"]["waiting_for"] == "a yes or a no (did the app understand the question)"
        return ask(yes, 0.9)
    return _hear
