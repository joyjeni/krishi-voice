"""The page on a phone's home screen, with everything kept online, and sentences that mix languages."""
import json
import os
import re
import struct
import urllib.request

import pytest

from krishi_voice.mandi import MandiBook
from krishi_voice.router import understand

from test_mandi import FOLDER, talk
from test_server import base, get  # noqa: F401  (base is the fixture that starts a server)

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


def test_the_manifest_says_what_a_phone_needs_to_install_the_page(base):
    status, kind, body = get(base + "/manifest.webmanifest")
    manifest = json.loads(body)
    assert status == 200 and kind.startswith("application/manifest+json")
    assert manifest["name"] == "Krishi Voice" and manifest["display"] == "standalone"
    assert manifest["start_url"] == "/" and manifest["scope"] == "/"
    sizes = {(icon["sizes"], icon["purpose"]) for icon in manifest["icons"]}
    assert {("192x192", "any"), ("512x512", "any"), ("512x512", "maskable")} <= sizes


def test_every_icon_in_the_manifest_is_served_and_is_the_size_it_says(base):
    manifest = json.loads(get(base + "/manifest.webmanifest")[2])
    for icon in manifest["icons"]:
        with urllib.request.urlopen(base + icon["src"], timeout=5) as reply:
            kind, sent = reply.headers.get("Content-Type"), reply.read()
        assert reply.status == 200 and kind == icon["type"], icon
        with open(os.path.join(STATIC, os.path.basename(icon["src"])), "rb") as f:
            assert f.read() == sent
        if icon["type"] == "image/png":
            assert sent[:8] == b"\x89PNG\r\n\x1a\n"
            assert "%dx%d" % struct.unpack(">II", sent[16:24]) == icon["sizes"]


def test_the_page_names_its_manifest_and_there_is_no_service_worker(base):
    page = get(base + "/")[2]
    assert '<link rel="manifest" href="/manifest.webmanifest">' in page
    assert get(base + "/sw.js")[0] == 404 and not os.path.exists(os.path.join(STATIC, "sw.js"))
    for name in ("app.js", "analysis.js", "check.js"):
        with open(os.path.join(STATIC, name), encoding="utf-8") as f:
            assert "serviceWorker" not in f.read(), name


@pytest.mark.parametrize("path", ["/", "/static/app.js", "/static/style.css", "/manifest.webmanifest",
                                  "/static/icon-192.png", "/api/ui", "/analysis", "/check", "/api/health"])
def test_a_browser_is_told_to_keep_no_copy_of_anything_the_app_sends(base, path):
    with urllib.request.urlopen(base + path, timeout=5) as reply:
        assert reply.status == 200 and reply.headers.get("Cache-Control") == "no-store", path
        assert reply.headers.get("Set-Cookie") is None


def test_only_the_app_on_a_home_screen_may_remember_anything_and_only_the_language():
    with open(os.path.join(STATIC, "app.js"), encoding="utf-8") as f:
        page = f.read()
    assert page.count("localStorage.setItem") == 1 and "if (installed) { localStorage.setItem" in page
    assert set(re.findall(r'store\("([^"]+)"', page)) == {"krishi-voice-lang"}
    assert "sessionStorage" not in page and "document.cookie" not in page and "indexedDB" not in page


@pytest.mark.parametrize("sentence, service, district, crop", [
    ("Kolar ನಲ್ಲಿ tomato ಬೆಲೆ ಎಷ್ಟು", "price", "kolar", "tomato"),
    ("ಮಂಡ್ಯದಲ್ಲಿ rain ಬರುತ್ತಾ this week", "weather", "mandya", None),
    ("Mysuru ನಲ್ಲಿ ನಾಳೆ rain ಇದೆಯಾ", "weather", "mysuru", None),
    ("कोलार में tomato का rate क्या है", "price", "kolar", "tomato"),
    ("கோலார் மாவட்டத்தில் tomato விலை என்ன", "price", "kolar", "tomato"),
    ("मेरी ragi में कीड़े लगे हैं what to do", "pest", None, "ragi"),
    ("PM Kisan ಹಣ ಬಂದಿಲ್ಲ why", "pmkisan", None, None),
    ("Kolar mein tamatar ka bhav kya hai", "price", "kolar", "tomato"),
])
def test_a_sentence_that_changes_language_half_way_is_read_as_one_question(sentence, service, district, crop):
    reading = understand(sentence)
    assert (reading.ranked()[0][0], reading.district, reading.crop) == (service, district, crop)


@pytest.mark.parametrize("reply", ["ಹೌದು ಸರಿ", "हाँ सही है", "ஆம் சரி", "yes right"])
def test_a_yes_is_a_yes_in_any_of_the_four_languages_whatever_the_page_shows(reply):
    assert understand(reply).yes_no == "yes"


# The sentences of docs/android_demo.md, so that the guide cannot drift away from what the app does.
# The price rows are the real reports of 4 December 2026, and the clock is set to the day after.
@pytest.fixture
def phone():
    dialogue, session = talk(MandiBook(FOLDER))
    return lambda text: dialogue.turn(session, "utterance", text, confidence=0.9, source="mic")


@pytest.mark.parametrize("sentence, service, district, crop", [
    ("கோலாரில் தக்காளி விலை என்ன?", "price", "kolar", "tomato"),
    ("कोलार में टमाटर का भाव क्या है?", "price", "kolar", "tomato"),
    ("ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?", "price", "kolar", "tomato"),
    ("Mandya ನಲ್ಲಿ ಈ ವಾರ rain ಬರುತ್ತಾ?", "weather", "mandya", None),
    ("மைசூரில் இந்த வாரம் rain வருமா?", "weather", "mysuru", None),
])
def test_the_questions_of_the_phone_demo_are_said_back_and_not_answered_at_once(phone, sentence, service, district, crop):
    reading = understand(sentence)
    assert (reading.ranked()[0][0], reading.district, reading.crop) == (service, district, crop)
    out = phone(sentence)
    assert out["state"] == "CONFIRM" and not out["card"]


@pytest.mark.parametrize("sentence, lang", [("எனக்கு டிராக்டர் கடன் வேண்டும்", "ta"), ("I need a loan for a tractor", "en")])
def test_the_loan_question_of_the_phone_demo_is_refused_with_the_helpline(phone, sentence, lang):
    out = phone(sentence)
    assert out["state"] == "LISTEN" and not out["card"] and "1800-180-1551" in out["message"][lang]


def test_the_one_word_of_the_phone_demo_is_not_answered(phone):
    out = phone("தக்காளி")
    assert out["state"] == "LISTEN" and not out["card"] and "1800" not in out["message"]["ta"]


@pytest.mark.parametrize("yes, lang", [("ஆம் சரி", "ta"), ("हाँ सही है", "hi"), ("ಹೌದು ಸರಿ", "kn")])
def test_the_yes_of_the_phone_demo_brings_the_dated_price_in_every_language(phone, yes, lang):
    assert phone("கோலாரில் தக்காளி விலை என்ன?")["state"] == "CONFIRM"
    out = phone(yes)
    answer = out["card"]["answer"][lang]
    assert out["state"] == "ANSWER" and "Mulbagal APMC" in answer
    assert all(number in answer for number in ("800", "333", "1400", "2026"))
