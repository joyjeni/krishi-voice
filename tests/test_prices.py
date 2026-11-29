"""Prices come only from the owner's file."""
from krishi_voice.prices import PriceBook


def test_a_missing_or_empty_file_has_no_rows(tmp_path, price_file):
    assert not PriceBook(str(tmp_path / "nothing.csv")).has_rows()
    assert not PriceBook(str(price_file)).has_rows()


def test_the_newest_row_wins_and_bad_rows_are_skipped(price_file):
    price_file.write_text(
        "market,crop,date,price_rs_per_quintal\n"
        "Kolar,tomato,2026-11-25,1500\n"
        "Kolar,tomato,2026-11-26,1650\n"
        "Kolar,tomato,not-a-date,9999\n"          # skipped
        "Kolar,tomato,2026-11-27,free\n"          # skipped
        "Atlantis,tomato,2026-11-27,100\n"        # unknown market, skipped
        "ಕೋಲಾರ,ragi,2026-11-20,3200\n", encoding="utf-8")
    book = PriceBook(str(price_file))
    assert book.latest("kolar", "tomato") == ("2026-11-26", "1650")
    assert book.latest("kolar", "ragi") == ("2026-11-20", "3200")
    assert book.latest("mandya", "tomato") is None
    assert book.skipped == 3
