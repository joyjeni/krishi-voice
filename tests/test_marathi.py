"""Marathi: told apart from Hindi, which shares its script, and read with the endings it writes onto a word."""
import json
import re
import os

import pytest

from krishi_voice import languages
from krishi_voice.farm import language_of
from krishi_voice.router import find_crop, find_districts, understand
from krishi_voice.videos import asked_in

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.mark.parametrize("text,lang", [
    ("कोलारमध्ये टोमॅटोचा भाव काय आहे?", "mr"),
    ("उद्या पाऊस पडेल का?", "mr"),
    ("माझ्या पिकावर कीड आली आहे", "mr"),
    ("पीएम किसान हप्ता कधी येईल?", "mr"),
    ("लाल केळी लागवड व्हिडिओ दाखवा", "mr"),
    ("कोलार में टमाटर का भाव क्या है?", "hi"),
    ("कल बारिश होगी क्या?", "hi"),
    ("मेरी फसल में कीड़ा लगा है", "hi"),
    ("पीएम किसान की किस्त कब आएगी?", "hi"),
    ("टमाटर", "hi"),                                      # nothing to tell them apart: Hindi
])
def test_marathi_and_hindi_are_told_apart_by_their_small_words(text, lang):
    assert languages.devanagari_language(text) == lang
    assert asked_in(text) == lang and language_of(text) == lang


def test_the_page_keeps_the_same_word_lists_as_the_server():
    with open(os.path.join(ROOT, "static", "app.js"), encoding="utf-8") as f:
        js = f.read()
    for name, value in (("MARATHI_WORDS", list(languages.MARATHI_WORDS)), ("HINDI_WORDS", list(languages.HINDI_WORDS)),
                        ("MARATHI_ENDINGS", list(languages.MARATHI_ENDINGS)),
                        ("NOT_MARATHI_ENDING", sorted(languages._NOT_MARATHI_ENDING))):
        found = re.search(r"var %s = (\[.*?\]);" % name, js)
        assert found and json.loads(found.group(1)) == value, name


@pytest.mark.parametrize("text,crop,district", [
    ("कोलारमध्ये टोमॅटोचा भाव", "tomato", "kolar"),
    ("धारवाड जिल्ह्यात कापसाचा भाव", "cotton", "dharwad"),
    ("बेळगावमध्ये उसाला भाव काय?", "sugarcane", "belagavi"),
    ("विजापूरमध्ये कांद्याचा भाव", "onion", "vijayapura"),
    ("गुलबर्गा मध्ये तुरीचा भाव", "tur", "kalaburagi"),
    ("माझ्या मक्यावर अळी आली आहे", "maize", None),
    ("नाचणीची पाने पिवळी पडत आहेत", "ragi", None),
])
def test_names_are_found_with_marathi_endings_on_them(text, crop, district):
    assert find_crop(text) == crop
    assert find_districts(text)[0] == district


@pytest.mark.parametrize("text,service", [
    ("या आठवड्यात तुमकूरमध्ये पाऊस पडेल का?", "weather"),
    ("आज कोलारमध्ये टोमॅटोचा भाव काय आहे?", "price"),
    ("पीक विम्याचा दावा कधी करता येईल?", "insurance"),
    ("पीएम किसान हप्ता कधी येईल?", "pmkisan"),
    ("माझ्या मक्यावर लष्करी अळी आली आहे", "pest"),
])
def test_a_marathi_question_finds_its_service(text, service):
    assert understand(text).ranked()[0][0] == service


def test_a_hindi_word_does_not_turn_into_a_marathi_form_it_is_not():
    # भाव + ना would be Marathi-looking, but भावना is Hindi for "feeling": not a price question.
    assert "price" not in understand("मेरी भावना").scores
