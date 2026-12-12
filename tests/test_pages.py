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


def test_the_hackathon_page_has_a_language_drop_down_without_marathi_and_no_globe_button():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    pick = html.split('<select id="lang-pick"')[1].split("</select>")[0]
    assert [code for code in ("kn", "hi", "ta", "te", "ml", "en") if 'value="%s"' % code in pick] == \
        ["kn", "hi", "ta", "te", "ml", "en"]
    assert 'value="mr"' not in pick and 'id="lang-mr"' not in html
    assert 'id="globe"' not in html and 'id="flow-chip"' in html and "Wispr Flow" in html


def test_marathi_is_answered_in_hindi_and_the_other_customers_are_hidden_unless_asked():
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    assert 'var OFFERED = function (code) { return code === "mr" ? "hi" : code; };' in js
    assert "mr:" not in js.split("var SPEECH = ")[1].split(";")[0]
    assert 'app.customerId = customerAsked && app.tools ? customerAsked[1] : "krishi";' in js
    css = (STATIC / "style.css").read_text(encoding="utf-8")
    assert "body:not(.tools) .customers, body:not(.tools) .tester-links" in css


def test_found_youtube_videos_ask_the_player_for_subtitles_in_the_farmers_language():
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    assert "cc_lang_pref: app.lang" in js and 'player.setOption("captions", "track", track)' in js
    assert "track.translationLanguage = { languageCode: app.lang }" in js
    assert "timedtext" not in js                  # nothing is read from YouTube's subtitles, they are only shown


def test_after_another_question_the_page_listens_and_a_silence_reads_nothing():
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    assert 'reply.state === "ASK" || reply.waits' in js          # the answer's waits=True starts the listening
    assert 'if (body.kind === "silence" && app.last && app.last.more) { setMic("idle"); return; }' in js
    assert 'return awaiting(reply) && !!reply.more && (app.lastWho === "browser" || app.lastWho === "flow_api");' in js


def test_the_video_buffers_more_at_the_start_and_skips_the_silence_between_translated_lines():
    js = (STATIC / "app.js").read_text(encoding="utf-8")
    assert "var BUFFER_AHEAD = 25;" in js and "var BUFFER_WAIT_MS = 8000;" in js
    assert "if (button.said === at) { skipGap(button, next); }" in js
    assert "if (next.at - now > GAP_SKIP) { player.seekTo(next.at - GAP_LEAD, true); }" in js
