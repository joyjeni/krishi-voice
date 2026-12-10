"""The farmer-facing pages ask browsers not to machine-translate them.

Chrome offers, or with "Always translate" applies, its own translation to a page in a language the reader
does not use. On these pages that would turn the Kannada, Hindi and Tamil the farmer reads and hears into
English, and rewrite the language buttons, so each page says translate="no" and carries Google's
notranslate tag. The page changes language itself, with its own buttons and from the words spoken.
"""
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parent.parent / "static"


@pytest.mark.parametrize("page", ["index.html", "near.html", "setup.html"])
def test_page_asks_browsers_not_to_translate(page):
    html = (STATIC / page).read_text(encoding="utf-8")
    head = html.split("</head>")[0]
    assert 'translate="no"' in head.split("<head>")[0]          # on the <html> element
    assert '<meta name="google" content="notranslate">' in head
