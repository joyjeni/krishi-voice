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


def test_with_a_key_and_nothing_newer_the_dated_file_is_used():
    calls = []
    book = MandiBook(FOLDER, key="K", fetch=lambda key, day: calls.append(day.isoformat()) or [])
    found = book.latest("kolar", "tomato", dt.date(2026, 12, 6))
    assert found["live"] is False and found["date"] == "2026-12-04"
    assert calls == ["2026-12-06", "2026-12-05", "2026-12-04"]   # it stops at the day the file already has


def test_when_the_live_service_is_down_the_dated_file_is_used_and_the_reason_kept():
    def down(key, day):
        raise OSError("data.gov.in could not be reached: test")

    book = MandiBook(FOLDER, key="K", fetch=down)
    found = book.latest("kolar", "tomato", dt.date(2026, 12, 5))
    assert found["live"] is False and found["date"] == "2026-12-04"
    assert "could not be reached" in book.last_error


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
                    "a quintal. Lowest 333, highest 1400. This is yesterday's price, not today's.")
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
    (4, None), (5, "This is yesterday's price, not today's."),
    (13, "This price is 9 days old. It is not today's price."),
])
def test_the_answer_says_how_old_the_price_is(day, words):
    d, s = talk(MandiBook(FOLDER), now=dt.datetime(2026, 12, day, 9, 0, tzinfo=IST))
    said = d.turn(s, "utterance", text="tomato price in Kolar", source="typed")["card"]["answer"]["en"]
    assert ("not today" in said) == bool(words)
    if words:
        assert said.endswith(words)


def test_no_report_anywhere_means_no_price_and_the_helpline():
    d, s = talk(MandiBook(FOLDER))
    out = d.turn(s, "utterance", text="sugarcane price in Tumakuru", source="typed")
    assert out["explain"]["source"]["kind"] == "none" and "rows" not in out["card"]
    said = out["card"]["answer"]["en"]
    assert said.startswith("I have no sugarcane price for Tumakuru district, so I will not guess.")
    assert cat.HELPLINE_NUMBER in said


def test_no_report_for_the_district_gives_the_nearest_district_that_has_one_and_says_whose_it_is():
    d, s = talk(MandiBook(FOLDER))
    out = d.turn(s, "utterance", text="ragi price in Tumakuru", source="typed")
    said = out["card"]["answer"]["en"]
    assert said.startswith("I have no ragi price for Tumakuru district. The nearest district that has one is "
                           "Chitradurga, about 125 km away.")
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


def test_with_a_key_the_check_lists_seven_days_and_names_the_newest_with_reports():
    asked = []

    def fetch(key, day):
        asked.append(day.isoformat())
        return RECORDED["records"] if day == dt.date(2026, 12, 8) else []

    book = MandiBook(FOLDER, key="SECRET-KEY-123", fetch=fetch)
    seen = book.check(dt.date(2026, 12, 9))
    assert asked == ["2026-12-0%d" % d for d in (9, 8, 7, 6, 5, 4, 3)]
    assert [d["date"] for d in seen["live"]] == asked and seen["live"][0]["reports"] == 0
    assert seen["live"][1]["reports"] > 0 and seen["live"][1]["district_and_crop_pairs"] > 0
    assert seen["key_set"] is True and seen["error"] == ""
    assert seen["says"].startswith("Live prices are on. The newest day with reports the app can read is "
                                   "8 December 2026.")
    book.check(dt.date(2026, 12, 9))
    assert len(asked) == 7                                  # the kept copies are used: the service is not asked again
    assert "SECRET-KEY-123" not in json.dumps(seen)


def test_the_check_says_why_when_the_live_service_cannot_be_read_and_never_shows_the_key():
    def down(key, day):
        raise OSError("data.gov.in answered with status 403")

    seen = MandiBook(FOLDER, key="SECRET-KEY-123", fetch=down).check(dt.date(2026, 12, 9))
    assert seen["live"] == [] and seen["error"] == "data.gov.in answered with status 403"
    assert seen["says"].startswith("A key is set, but the live service could not be read (data.gov.in answered "
                                   "with status 403). Prices come from the dated file of 4 December 2026.")
    assert "SECRET-KEY-123" not in json.dumps(seen)


def test_the_check_says_so_when_the_service_answers_with_nothing_the_app_can_read():
    seen = MandiBook(FOLDER, key="K", fetch=lambda key, day: []).check(dt.date(2026, 12, 9))
    assert len(seen["live"]) == 7 and all(d["reports"] == 0 for d in seen["live"])
    assert seen["says"].startswith("A key is set and the live service answered, but it gave no report")

