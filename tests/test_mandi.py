"""Mandi price reports: the dated file of 4 December 2026, the live reader, and the answers built from them."""
import csv
import datetime as dt
import io
import json
import os
import re
import urllib.error

import pytest

from krishi_voice import catalogue as cat
from krishi_voice import mandi
from krishi_voice.dialogue import Dialogue, Sessions
from krishi_voice.mandi import MandiBook, Report, fetch_day, read_reports
from krishi_voice.prices import PriceBook
from krishi_voice.weather import IST, Forecasts

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(os.path.dirname(HERE), "data", "mandi")
FILE = os.path.join(FOLDER, "karnataka_2026-12-04.csv")
RECORDED = json.load(open(os.path.join(HERE, "recorded_data_gov_in_reply.json"), encoding="utf-8"))
DEC5 = dt.datetime(2026, 12, 5, 8, 0, tzinfo=IST)


def talk(mandi_book, now=DEC5, tmp=None):
    prices = PriceBook(str(tmp)) if tmp else PriceBook(os.path.join(FOLDER, "no_such_file.csv"))
    return Dialogue(Forecasts(fetch=lambda lat, lon: {}, clock=lambda: now), prices, clock=lambda: now,
                    mandi=mandi_book), Sessions().get(None)


def source_rows():
    with open(FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- the dated file
def test_the_file_of_4_december_is_read_whole():
    rows = source_rows()
    assert len(rows) == 293 and list(rows[0]) == mandi.FIELDS
    reports, skipped = read_reports(rows)
    assert len(reports) == 293 and skipped == {}
    assert {r.date for r in reports} == {"2026-12-04"}
    assert len({r.district for r in reports}) == 28          # Hassan, Tumakuru and Yadgir had no row that day
    assert {r.crop for r in reports} <= set(cat.CROPS)


def test_every_name_in_the_tables_points_at_something_the_app_knows():
    assert set(mandi.DISTRICTS.values()) == set(cat.DISTRICTS)
    assert set(mandi.COMMODITIES.values()) <= set(cat.CROPS)
    assert all(name == name.lower() for name in list(mandi.DISTRICTS) + list(mandi.COMMODITIES))


def test_a_row_of_the_file_comes_back_number_for_number():
    book = MandiBook(FOLDER)
    found = book.latest("kolar", "tomato", dt.date(2026, 12, 5))
    assert found["date"] == "2026-12-04" and found["live"] is False
    assert found["reports"] == [Report("2026-12-04", "kolar", "tomato", "Mulbagal APMC", "Tomato", "Tomato",
                                       "Local", 333, 1400, 800)]


def test_a_report_dated_after_today_is_not_used():
    book = MandiBook(FOLDER)
    assert book.latest("kolar", "tomato", dt.date(2026, 12, 3)) is None
    assert book.latest("kolar", "tomato", dt.date(2026, 12, 4))["date"] == "2026-12-04"


def test_a_district_with_no_row_gets_nothing():
    assert MandiBook(FOLDER).latest("tumakuru", "ragi", dt.date(2026, 12, 5)) is None


ROW = {"State": "Karnataka", "District": "Kolar", "Market": "Mulbagal APMC", "Commodity": "Tomato",
       "Variety": "Tomato", "Grade": "Local", "Arrival_Date": "04/12/2026", "Min_Price": 333, "Max_Price": 1400,
       "Modal_Price": 800}


@pytest.mark.parametrize("change, reason", [
    ({"State": "Kerala"}, "another state"),
    ({"District": "Kolhar"}, "district name not in the table"),
    ({"Commodity": "Rice"}, "commodity the app has no crop for"),
    ({"Commodity": "Tomato (Hybrid)"}, "commodity the app has no crop for"),
    ({"Arrival_Date": "2026-12-04"}, "date, market or price could not be read"),
    ({"Arrival_Date": "31/02/2026"}, "date, market or price could not be read"),
    ({"Modal_Price": "NR"}, "date, market or price could not be read"),
    ({"Market": " "}, "date, market or price could not be read"),
    ({"Modal_Price": 1500}, "prices not in order (lowest, usual, highest)"),
    ({"Min_Price": 0}, "prices not in order (lowest, usual, highest)"),
    ({"Min_Price": -5}, "prices not in order (lowest, usual, highest)"),
])
def test_a_row_that_cannot_be_trusted_is_skipped_not_repaired(change, reason):
    reports, skipped = read_reports([dict(ROW, **change)])
    assert reports == [] and skipped == {reason: 1}


def test_the_same_row_twice_counts_once():
    reports, skipped = read_reports([ROW, dict(ROW)])
    assert len(reports) == 1 and skipped == {"the same row twice": 1}


# ---------------------------------------------------------------- the live reader
class FakeReply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_the_live_reader_asks_for_one_state_and_one_day_and_reads_every_page():
    asked = []

    def opener(request, timeout):
        asked.append((request.full_url, timeout))
        page = dict(RECORDED, total=12, records=RECORDED["records"] if len(asked) == 1 else RECORDED["records"][:2])
        return FakeReply(json.dumps(page).encode("utf-8"))

    records = fetch_day("MY-KEY", dt.date(2026, 12, 4), opener=opener)
    assert len(records) == 12 and len(asked) == 2
    first = asked[0][0]
    assert first.startswith(mandi.API_URL + "?") and asked[0][1] == mandi.TIMEOUT
    for part in ("api-key=MY-KEY", "format=json", "filters%5BState%5D=Karnataka",
                 "filters%5BArrival_Date%5D=04%2F12%2F2026", "offset=0"):
        assert part in first
    assert "offset=10" in asked[1][0]
    reports, skipped = read_reports(records)
    assert len(reports) == 10 and skipped == {"the same row twice": 2}


def test_an_error_from_the_live_service_never_carries_the_key():
    def refused(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, None)

    with pytest.raises(OSError) as caught:
        fetch_day("MY-SECRET-KEY", dt.date(2026, 12, 4), opener=refused)
    assert "MY-SECRET-KEY" not in str(caught.value) and "403" in str(caught.value)


def test_a_reply_with_no_table_is_an_error_not_an_empty_day():
    with pytest.raises(ValueError):
        fetch_day("K", dt.date(2026, 12, 4),
                  opener=lambda request, timeout: FakeReply(b'{"status": "error", "message": "Key not authorised"}'))


def test_with_a_key_the_newest_day_wins_and_days_are_kept():
    calls = []

    def fetch(key, day):
        calls.append(day.isoformat())
        return [dict(ROW, Arrival_Date="05/12/2026", Modal_Price=900)] if day == dt.date(2026, 12, 5) else []

    book = MandiBook(FOLDER, key="K", fetch=fetch)
    found = book.latest("kolar", "tomato", dt.date(2026, 12, 5))
    assert found["live"] is True and found["date"] == "2026-12-05" and found["reports"][0].modal == 900
    book.latest("kolar", "tomato", dt.date(2026, 12, 5))
    assert calls == ["2026-12-05"]                           # the second question did not ask the service again


THIRTY_DAYS = ["%s" % (dt.date(2026, 12, 6) - dt.timedelta(days=back)).isoformat() for back in range(30)]


def test_with_a_key_the_dated_file_is_never_used_and_thirty_days_are_asked_for():
    calls = []
    book = MandiBook(FOLDER, key="K", fetch=lambda key, day: calls.append(day.isoformat()) or [])
    assert book.latest("kolar", "tomato", dt.date(2026, 12, 6)) is None     # the file has Kolar tomato: not used
    assert calls[0] == "2026-12-06" and sorted(calls, reverse=True) == THIRTY_DAYS
    assert not book.live_down


def test_with_a_key_a_crop_reported_weeks_ago_is_still_found_and_newer_days_are_asked_first():
    calls = []

    def fetch(key, day):
        calls.append(day)
        if day == dt.date(2026, 11, 24):
            return [dict(ROW, District="Bangalore", Market="Binny Mill (F&V), Bangalore", Commodity="Water Melon",
                         Variety="Water Melon", Grade="FAQ", Arrival_Date="24/11/2026", Min_Price=1200,
                         Max_Price=1800, Modal_Price=1500)]
        return []

    found = MandiBook(FOLDER, key="K", fetch=fetch).latest("bengaluru", "watermelon", dt.date(2026, 12, 6))
    assert found["live"] is True and found["date"] == "2026-11-24" and found["reports"][0].modal == 1500
    assert max(calls) == dt.date(2026, 12, 6) and min(calls) >= dt.date(2026, 11, 24) - dt.timedelta(days=5)
    assert len(calls) < 30                                  # it stopped once the day with the report was read


def test_when_the_live_service_is_down_nothing_comes_from_the_file_and_it_is_asked_once(monkeypatch):
    calls = []

    def down(key, day):
        calls.append(day)
        raise OSError("data.gov.in could not be reached: test")

    clock = [1000.0]
    monkeypatch.setattr(mandi.time, "monotonic", lambda: clock[0])
    book = MandiBook(FOLDER, key="K", fetch=down)
    assert book.latest("kolar", "tomato", dt.date(2026, 12, 5)) is None
    assert book.live_down and "could not be reached" in book.last_error
    assert len(calls) == 1                                   # today failed: the 29 older days were not asked for
    book.latest("kolar", "tomato", dt.date(2026, 12, 5))
    assert len(calls) == 1                                   # within a minute it is not asked again
    clock[0] += mandi.RETRY_SECONDS + 1
    book.latest("kolar", "tomato", dt.date(2026, 12, 5))
    assert len(calls) == 2                                   # after a minute it is


def test_a_day_that_fails_is_left_out_and_the_others_still_answer():
    def fetch(key, day):
        if day == dt.date(2026, 12, 3):
            raise OSError("data.gov.in answered with status 502")
        return [dict(ROW, Arrival_Date="02/12/2026")] if day == dt.date(2026, 12, 2) else []

    book = MandiBook(FOLDER, key="K", fetch=fetch)
    found = book.latest("kolar", "tomato", dt.date(2026, 12, 6))
    assert found["date"] == "2026-12-02" and not book.live_down


def test_kalburgi_as_the_service_spells_it_is_kalaburagi():
    reports, skipped = read_reports([dict(ROW, District="Kalburgi")])
    assert reports[0].district == "kalaburagi" and not skipped


def test_no_folder_and_no_key_means_no_rows(tmp_path):
    book = MandiBook(str(tmp_path / "none"))
    assert not book.has_rows() and book.latest("kolar", "tomato", dt.date(2026, 12, 5)) is None


# ---------------------------------------------------------------- the answers
def test_a_typed_price_question_gets_the_report_and_its_date():
    d, s = talk(MandiBook(FOLDER))
    out = d.turn(s, "utterance", text="What is the price of tomato in Kolar?", source="typed")
    assert out["state"] == "ANSWER"
    said = out["card"]["answer"]["en"]
    assert said == ("tomato at Mulbagal APMC in Kolar district on 4 December 2026: the usual price was 800 rupees "
                    "a quintal. Lowest 333, highest 1400. This is yesterday's price.")
    assert "AGMARKNET through data.gov.in" in out["card"]["source"]["en"]
    assert out["card"]["rows"] == [{"market": "Mulbagal APMC", "commodity": "Tomato", "variety": "Tomato",
                                    "grade": "Local", "low": "333", "high": "1400", "modal": "800"}]
    assert out["explain"]["source"]["kind"] == "report"
    for lang in ("kn", "hi", "ta"):
        assert all(n in out["card"]["answer"][lang] for n in ("800", "333", "1400", "Mulbagal APMC"))


def test_a_spoken_price_question_is_said_back_before_any_number_is_given():
    d, s = talk(MandiBook(FOLDER))
    out = d.turn(s, "utterance", text="ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು", confidence=0.9)
    assert out["state"] == "CONFIRM" and "800" not in out["say"]["kn"] and not out["card"]
    out = d.turn(s, "button", choice="yes")
    assert out["state"] == "ANSWER" and "800" in out["card"]["answer"]["kn"]


@pytest.mark.parametrize("day, words", [
    (4, None), (5, "This is yesterday's price."),
    (13, "This price was reported 9 days ago."),
])
def test_the_answer_says_how_old_the_price_is(day, words):
    d, s = talk(MandiBook(FOLDER), now=dt.datetime(2026, 12, day, 9, 0, tzinfo=IST))
    said = d.turn(s, "utterance", text="tomato price in Kolar", source="typed")["card"]["answer"]["en"]
    assert ("yesterday's price" in said or "days ago" in said) == bool(words)
    if words:
        assert said.endswith(words)


def test_no_report_anywhere_means_no_price_and_the_helpline():
    d, s = talk(MandiBook(FOLDER))
    out = d.turn(s, "utterance", text="sugarcane price in Tumakuru", source="typed")
    assert out["explain"]["source"]["kind"] == "none" and "rows" not in out["card"]
    said = out["card"]["answer"]["en"]
    assert said.startswith("There is no sugarcane price report for Tumakuru district yet. For today's rate, please "
                           "ask at your APMC market or call the farmer helpline")
    assert cat.HELPLINE_NUMBER in said


def test_no_report_for_the_district_gives_the_nearest_district_that_has_one_and_says_whose_it_is():
    d, s = talk(MandiBook(FOLDER))
    out = d.turn(s, "utterance", text="ragi price in Tumakuru", source="typed")
    said = out["card"]["answer"]["en"]
    assert said.startswith("There is no ragi price for Tumakuru district yet, so here is the nearest one. It comes "
                           "from Chitradurga district, about 125 km away.")
    assert "in Chitradurga district on 4 December 2026" in said and out["explain"]["source"]["kind"] == "report"
    assert out["memory"]["district"] == "tumakuru"           # the farmer's own district is still the one kept
    assert out["card"]["rows"] and "AGMARKNET" in out["card"]["source"]["en"]
    assert any("nearest district that has one is Chitradurga" in step for step in out["explain"]["steps"])


def test_one_form_of_a_crop_is_named_as_the_source_names_it():
    d, s = talk(MandiBook(FOLDER))
    said = d.turn(s, "utterance", text="chilli price in Bengaluru", source="typed")["card"]["answer"]["en"]
    assert said.startswith("chilli (Dry Chillies) at Bengaluru APMC") and "32500" in said
    d, s = talk(MandiBook(FOLDER))
    said = d.turn(s, "utterance", text="chilli price in Kolar", source="typed")["card"]["answer"]["en"]
    assert said.startswith("chilli (Green Chilli) at Bangarpet APMC") and "2500" in said


def test_two_products_under_one_crop_get_a_line_each():
    d, s = talk(MandiBook(FOLDER))
    said = d.turn(s, "utterance", text="ginger price in Mysuru", source="typed")["card"]["answer"]["en"]
    assert "ginger (Ginger(Green)) at Periyapatna APMC" in said and "1600" in said
    assert "ginger (Ginger(Dry))" in said and "19000" in said and "24500" in said


def test_the_owners_file_still_answers_when_the_reports_have_nothing(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text("market,crop,date,price_rs_per_quintal\nTumakuru,ragi,2026-12-05,3100\n", encoding="utf-8")
    d, s = talk(MandiBook(FOLDER), tmp=path)
    out = d.turn(s, "utterance", text="ragi price in Tumakuru", source="typed")
    assert "3100" in out["card"]["answer"]["en"] and out["explain"]["source"]["kind"] == "file"


def test_every_number_spoken_is_a_number_of_a_report():
    """For every district and crop in the file: the answer holds no number that is not in its reports."""
    book = MandiBook(FOLDER)
    d, _ = talk(book)
    checked = 0
    for (district, crop), days in sorted(book.by.items()):
        s = Sessions().get(None)
        s.district, s.crop = district, crop
        out = d.turn(s, "utterance", text="%s price in %s" % (cat.CROPS[crop]["en"], cat.DISTRICTS[district]["en"]),
                     source="typed")
        reports = days["2026-12-04"]
        allowed = {"4", "2026", str(len(reports))}
        for r in reports:
            allowed |= {str(int(n)) for n in (r.low, r.high, r.modal)}
            allowed |= set(re.findall(r"\d+", r.market + " " + r.commodity))
        by_commodity = {}
        for r in reports:
            by_commodity[r.commodity] = by_commodity.get(r.commodity, 0) + 1
        allowed |= {str(n) for n in by_commodity.values()}
        spoken = set(re.findall(r"\d+", out["card"]["answer"]["en"]))
        assert out["state"] == "ANSWER" and spoken and spoken <= allowed, (district, crop, spoken - allowed)
        assert len(out["card"]["rows"]) == len(reports)
        checked += 1
    assert checked == 212



# ------------------------------------------------------------------ where prices come from, for the owner
def test_with_no_key_the_check_says_prices_come_from_the_dated_file():
    seen = MandiBook(FOLDER).check(dt.date(2026, 12, 9))
    assert seen["key_set"] is False and seen["live"] == [] and seen["error"] == ""
    assert seen["newest_on_file"] == "2026-12-04"
    assert seen["says"] == ("No data.gov.in key is set on this server. Prices come from the dated file of "
                            "4 December 2026.")


def test_with_a_key_the_check_lists_thirty_days_and_names_the_newest_with_reports():
    asked = []

    def fetch(key, day):
        asked.append(day.isoformat())
        return RECORDED["records"] if day == dt.date(2026, 12, 8) else []

    book = MandiBook(FOLDER, key="SECRET-KEY-123", fetch=fetch)
    seen = book.check(dt.date(2026, 12, 9))
    days = [(dt.date(2026, 12, 9) - dt.timedelta(days=back)).isoformat() for back in range(30)]
    assert asked[0] == "2026-12-09" and sorted(asked, reverse=True) == days and seen["days_asked"] == 30
    assert [d["date"] for d in seen["live"]] == days and seen["live"][0]["reports"] == 0
    assert seen["live"][1]["reports"] > 0 and seen["live"][1]["district_and_crop_pairs"] > 0
    assert seen["key_set"] is True and seen["error"] == ""
    assert seen["says"] == ("Live prices are on. The newest day with reports the app can read is 8 December 2026. "
                            "Answers come only from data.gov.in, for today and the 29 days before it.")
    book.check(dt.date(2026, 12, 9))
    assert len(asked) == 30                                 # the kept copies are used: the service is not asked again
    assert "SECRET-KEY-123" not in json.dumps(seen)


def test_the_check_says_why_when_the_live_service_cannot_be_read_and_never_shows_the_key():
    def down(key, day):
        raise OSError("data.gov.in answered with status 403")

    seen = MandiBook(FOLDER, key="SECRET-KEY-123", fetch=down).check(dt.date(2026, 12, 9))
    assert seen["live"] == [] and seen["error"] == "data.gov.in answered with status 403"
    assert seen["says"] == ("A key is set, but the live service could not be read (data.gov.in answered with "
                            "status 403). No price is given until it answers; it is asked again after a minute.")
    assert "SECRET-KEY-123" not in json.dumps(seen)


def test_the_check_says_so_when_the_service_answers_with_nothing_the_app_can_read():
    seen = MandiBook(FOLDER, key="K", fetch=lambda key, day: []).check(dt.date(2026, 12, 9))
    assert len(seen["live"]) == 30 and all(d["reports"] == 0 for d in seen["live"])
    assert seen["says"] == ("A key is set and the live service answered, but it gave no report the app can read for "
                            "the last 30 days. No price is given.")



# ------------------------------------------------------------------ with a key: data.gov.in's live service only
def melon(day, district="Bangalore", market="Binny Mill (F&V), Bangalore", modal=1500):
    return dict(ROW, District=district, Market=market, Commodity="Water Melon", Variety="Water Melon", Grade="FAQ",
                Arrival_Date=day.strftime("%d/%m/%Y"), Min_Price=modal - 300, Max_Price=modal + 300,
                Modal_Price=modal)


DEC10 = dt.datetime(2026, 12, 10, 17, 0, tzinfo=IST)
NOV28 = dt.date(2026, 11, 28)


def test_with_a_key_a_watermelon_price_from_twelve_days_ago_is_given_with_its_age():
    book = MandiBook(FOLDER, key="K", fetch=lambda key, day: [melon(day)] if day == NOV28 else [])
    d, s = talk(book, now=DEC10)
    out = d.turn(s, "utterance", text="What is the price of watermelon in Bangalore?", source="typed")
    assert out["card"]["answer"]["en"] == (
        "watermelon at Binny Mill (F&V), Bangalore in Bengaluru Urban district on 28 November 2026: the usual price "
        "was 1500 rupees a quintal. Lowest 1200, highest 1800. This price was reported 12 days ago.")
    assert out["explain"]["source"]["kind"] == "live" and "data.gov.in" in out["card"]["source"]["en"]
    assert out["card"]["answer"]["kn"].endswith("ಈ ಬೆಲೆ 12 ದಿನಗಳ ಹಿಂದೆ ವರದಿಯಾಗಿದೆ.")


def test_with_a_key_the_nearest_district_on_data_gov_in_is_given_and_named():
    book = MandiBook(FOLDER, key="K", fetch=lambda key, day: [melon(day)] if day == NOV28 else [])
    d, s = talk(book, now=DEC10)
    out = d.turn(s, "utterance", text="watermelon price in Kolar", source="typed")
    said = out["card"]["answer"]["en"]
    assert said.startswith("data.gov.in has no watermelon price for Kolar district in the last 30 days, so here is "
                           "the nearest one. It comes from Bengaluru Urban district, about ")
    assert "1500 rupees" in said and said.endswith("This price was reported 12 days ago.")
    assert out["explain"]["source"]["kind"] == "live" and out["memory"]["district"] == "kolar"


def test_with_a_key_no_report_in_thirty_days_says_so_politely_and_gives_no_price():
    d, s = talk(MandiBook(FOLDER, key="K", fetch=lambda key, day: []))
    out = d.turn(s, "utterance", text="tomato price in Kolar", source="typed")     # the dated file has it: not used
    said = out["card"]["answer"]["en"]
    assert said == ("data.gov.in has no tomato price for Kolar district, or any other Karnataka district, in the last "
                    "30 days. For today's rate, please ask at your APMC market or call the farmer helpline on "
                    "1800-180-1551. They will be glad to help.")
    assert "rows" not in out["card"] and "rupees" not in said and out["explain"]["source"]["kind"] == "none"
    assert out["helpline"] == cat.HELPLINE_NUMBER
    for lang in ("kn", "hi", "ta"):
        assert "data.gov.in" in out["card"]["answer"][lang] and "30" in out["card"]["answer"][lang]


def test_with_a_key_when_data_gov_in_is_down_the_app_says_so_and_takes_nothing_from_the_file():
    def down(key, day):
        raise OSError("data.gov.in could not be reached: test")

    d, s = talk(MandiBook(FOLDER, key="K", fetch=down))
    out = d.turn(s, "utterance", text="tomato price in Kolar", source="typed")
    said = out["card"]["answer"]["en"]
    assert said == ("data.gov.in is not answering just now. Please ask again in a few minutes, or call the farmer "
                    "helpline on 1800-180-1551. They will be glad to help.")
    assert "rows" not in out["card"] and out["explain"]["source"]["kind"] == "none"
    assert any("could not be read" in step for step in out["explain"]["steps"])
    for lang in ("kn", "hi", "ta"):
        assert "data.gov.in" in out["card"]["answer"][lang] and cat.HELPLINE_NUMBER in out["card"]["answer"][lang]


def test_with_a_key_the_owners_price_file_is_not_used_either(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text("market,crop,date,price_rs_per_quintal\nTumakuru,ragi,2026-12-05,3100\n", encoding="utf-8")
    d, s = talk(MandiBook(FOLDER, key="K", fetch=lambda key, day: []), tmp=path)
    out = d.turn(s, "utterance", text="ragi price in Tumakuru", source="typed")
    assert "3100" not in out["card"]["answer"]["en"] and out["explain"]["source"]["kind"] == "none"


def test_the_check_lists_district_spellings_the_table_does_not_know():
    rows = [dict(ROW, District="Gadag"), dict(ROW, District="Kolhar")]
    seen = MandiBook(FOLDER, key="K", fetch=lambda key, day: rows).check(dt.date(2026, 12, 9))
    assert seen["district_spellings_not_in_the_table"] == ["Kolhar"]


def ragi(day, district, market, modal):
    return dict(ROW, District=district, Market=market, Commodity="Ragi (Finger Millet)", Variety="Local",
                Grade="FAQ", Arrival_Date=day.strftime("%d/%m/%Y"), Min_Price=modal - 200, Max_Price=modal + 200,
                Modal_Price=modal)


def test_with_a_key_a_neighbours_report_from_this_week_comes_before_an_old_one_of_ones_own():
    yesterday, old = dt.date(2026, 12, 9), dt.date(2026, 11, 20)

    def fetch(key, day):
        if day == yesterday:
            return [ragi(day, "Chikkaballapur", "Chickkaballapura APMC", 3300)]
        return [ragi(day, "Kolar", "Kolar APMC", 2900)] if day == old else []

    d, s = talk(MandiBook(FOLDER, key="K", fetch=fetch), now=DEC10)
    said = d.turn(s, "utterance", text="ragi price in Kolar", source="typed")["card"]["answer"]["en"]
    assert said.startswith("data.gov.in has no ragi price for Kolar district in the last 7 days, so here is the "
                           "nearest one. It comes from Chikkaballapura district, about ")
    assert "3300" in said and "2900" not in said and said.endswith("This is yesterday's price.")


def test_with_a_key_an_old_report_of_ones_own_is_used_when_no_district_has_one_this_week():
    old = dt.date(2026, 11, 20)
    fetch = lambda key, day: [ragi(day, "Kolar", "Kolar APMC", 2900)] if day == old else []
    d, s = talk(MandiBook(FOLDER, key="K", fetch=fetch), now=DEC10)
    out = d.turn(s, "utterance", text="ragi price in Kolar", source="typed")
    said = out["card"]["answer"]["en"]
    assert said.startswith("ragi at Kolar APMC in Kolar district on 20 November 2026") and "2900" in said
    assert said.endswith("This price was reported 20 days ago.")
    assert any("older reports are looked for" in step for step in out["explain"]["steps"])
