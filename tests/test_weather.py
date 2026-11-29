"""The forecast summary is plain arithmetic on what the service returns. Nothing is filled in."""
import datetime as dt

import pytest

from krishi_voice import weather
from krishi_voice.weather import Forecasts, WeatherUnavailable, build_url, millimetres, summarise

from conftest import NOW, TEST_FORECAST


def test_summary_matches_the_hand_computed_values():
    s = summarise(TEST_FORECAST)
    assert s["days"] == 7
    assert s["rain_days"] == 3                      # 4.2, 12.5 and 1.0 mm; 0.3 mm is below 1 mm
    assert s["total_mm"] == pytest.approx(18.0)
    assert (s["wettest_date"], s["wettest_mm"]) == ("2026-11-29", 12.5)
    assert s["tomorrow"] == {"date": "2026-11-28", "mm": 4.2, "chance": 60}


def test_a_day_with_no_value_is_left_out_not_counted_as_dry():
    daily = {"time": ["2026-11-27", "2026-11-28", "2026-11-29"], "precipitation_sum": [2.0, None, 3.0]}
    s = summarise(daily)
    assert s["days"] == 2 and s["rain_days"] == 2 and s["total_mm"] == pytest.approx(5.0)
    assert s["tomorrow"] is None                    # tomorrow has no value, so nothing is said about it


@pytest.mark.parametrize("daily", [{}, {"time": [], "precipitation_sum": []},
                                   {"time": ["2026-11-27"], "precipitation_sum": [None]},
                                   {"time": ["2026-11-27", "2026-11-28"], "precipitation_sum": [1.0]}])
def test_an_unusable_reply_gives_no_forecast(daily):
    with pytest.raises(WeatherUnavailable):
        summarise(daily)


def test_millimetres_are_written_plainly():
    assert [millimetres(v) for v in (0.0, 0.34, 3.26, 9.96, 12.44, 18.0)] == ["0", "0.3", "3.3", "10", "12", "18"]


def test_the_request_asks_for_the_documented_fields():
    url = build_url(13.34, 77.10)
    assert url.startswith("https://api.open-meteo.com/v1/forecast?")
    for part in ("latitude=13.34", "longitude=77.1", "precipitation_sum", "timezone=Asia%2FKolkata",
                 "forecast_days=7"):
        assert part in url
    assert "key" not in url.lower()                 # no key is sent


def test_the_forecast_is_kept_for_half_an_hour_then_fetched_again(weather):
    clock = {"now": NOW}
    f = Forecasts(fetch=weather, clock=lambda: clock["now"])
    _, first = f.for_district("tumakuru")
    clock["now"] = NOW + dt.timedelta(minutes=29)
    _, again = f.for_district("tumakuru")
    assert len(weather.calls) == 1 and again == first       # the fetch time shown stays the real one
    clock["now"] = NOW + dt.timedelta(minutes=31)
    _, later = f.for_district("tumakuru")
    assert len(weather.calls) == 2 and later == NOW + dt.timedelta(minutes=31)


def test_no_network_raises_instead_of_guessing(monkeypatch):
    def refuse(*args, **kwargs):
        raise OSError("test: no network")
    monkeypatch.setattr(weather.urllib.request, "urlopen", refuse)
    with pytest.raises(WeatherUnavailable):
        weather.fetch_daily(13.34, 77.10)


def test_a_real_reply_recorded_on_27_november_2026_is_read_correctly():
    """recorded_open_meteo_reply.json is the reply api.open-meteo.com gave for Tumakuru (13.34, 77.10) on
    27 November 2026, fetched in a browser with the address build_url() produces and saved unchanged.
    It checks that the code reads the real service, not only the made-up test forecast."""
    import json
    import os
    with open(os.path.join(os.path.dirname(__file__), "recorded_open_meteo_reply.json"), encoding="utf-8") as f:
        reply = json.load(f)
    s = summarise(reply["daily"])
    assert s["days"] == 7 and s["rain_days"] == 1               # only 27 Nov reaches 1 mm (1.3 mm)
    assert s["total_mm"] == pytest.approx(1.6)                  # 1.3 + 0.3
    assert s["wettest_date"] == "2026-11-27"
    assert s["tomorrow"] == {"date": "2026-11-28", "mm": 0.0, "chance": 31}


# --------------------------------------------------------------------------- when the fetch fails
class _Reply:
    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.mark.parametrize("error,reason", [
    (weather.urllib.error.URLError(OSError("[Errno -2] Name or service not known")),
     "no connection to the forecast service"),
    (weather.urllib.error.HTTPError("https://example.invalid", 429, "Too Many Requests", None, None),
     "the forecast service answered with HTTP 429"),
    (weather.urllib.error.URLError(TimeoutError("timed out")), "the forecast service did not answer within 6 seconds"),
    (TimeoutError("The read operation timed out"), "the forecast service did not answer within 6 seconds"),
    (weather.urllib.error.URLError(weather.ssl.SSLCertVerificationError(1, "certificate verify failed")),
     "this machine could not check the forecast service's certificate"),
])
def test_a_failed_fetch_gives_a_plain_reason_and_keeps_the_full_error_for_the_terminal(monkeypatch, capsys, error, reason):
    def refuse(*args, **kwargs):
        raise error
    monkeypatch.setattr(weather.urllib.request, "urlopen", refuse)
    monkeypatch.setattr(weather, "SYSTEM_CA_FILES", ())             # no second try on this machine
    with pytest.raises(WeatherUnavailable) as raised:
        weather.fetch_daily(13.34, 77.10)
    assert str(raised.value) == reason
    assert "Forecast not fetched:" in capsys.readouterr().err       # the full error is printed, never shown


def test_a_reply_that_is_not_a_forecast_gives_no_forecast(monkeypatch):
    monkeypatch.setattr(weather.urllib.request, "urlopen", lambda *a, **k: _Reply(b"<html>busy</html>"))
    with pytest.raises(WeatherUnavailable) as raised:
        weather.fetch_daily(13.34, 77.10)
    assert str(raised.value) == "the reply from the forecast service could not be read"
    monkeypatch.setattr(weather.urllib.request, "urlopen", lambda *a, **k: _Reply(b'{"error": true}'))
    with pytest.raises(WeatherUnavailable) as raised:
        weather.fetch_daily(13.34, 77.10)
    assert str(raised.value) == "the reply has no daily forecast"


def test_a_python_with_no_certificate_list_of_its_own_tries_the_system_one_and_still_checks(monkeypatch):
    calls = []

    def urlopen(request, timeout=None, context=None):
        calls.append(context)
        if context is None:                                         # the first try: this Python has no list
            raise weather.urllib.error.URLError(weather.ssl.SSLCertVerificationError(1, "certificate verify failed"))
        return _Reply(b'{"daily": {"time": ["2026-11-27"], "precipitation_sum": [1.5]}}')

    monkeypatch.setattr(weather.urllib.request, "urlopen", urlopen)
    context = weather.ssl.create_default_context()                  # stands in for the system's list
    monkeypatch.setattr(weather, "_system_context", lambda: context)
    assert weather.fetch_daily(13.34, 77.10) == {"time": ["2026-11-27"], "precipitation_sum": [1.5]}
    assert calls == [None, context]
    assert context.verify_mode == weather.ssl.CERT_REQUIRED and context.check_hostname      # never switched off


def test_the_system_certificate_list_is_only_used_where_it_exists_and_with_checking_on(monkeypatch, tmp_path):
    monkeypatch.setattr(weather, "SYSTEM_CA_FILES", (str(tmp_path / "no-such-file.pem"),))
    assert weather._system_context() is None                        # no such file: there is no second try
    monkeypatch.undo()
    context = weather._system_context()
    if context is not None:                                         # this machine keeps such a file
        assert context.verify_mode == weather.ssl.CERT_REQUIRED and context.check_hostname
