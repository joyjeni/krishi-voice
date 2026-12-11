"""Wispr Flow: what the app sends to Flow's Voice Interface API, what it does with the reply, and the kit files.

No test here reaches Flow. A stand-in takes Flow's place and checks each request against the published
request schema (https://api-docs.wisprflow.ai/request_schema). A live call needs the owner's key.
"""
import base64
import io
import json
import os
import struct
import threading
import urllib.error

import pytest

from krishi_voice import catalogue as cat
from krishi_voice import flow
from krishi_voice.flow import Ears, FlowError, build_request, check_wav, dictionary_context, languages_for
from krishi_voice.languages import CODES
from krishi_voice.router import understand
from krishi_voice.videos import asks_for_videos, find_crops
from krishi_voice.server import App, make_server

from test_server import get, post

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def wav(seconds=1.0, rate=16000, channels=1, bits=16):
    frames = int(seconds * rate)
    data = b"\x00\x01" * frames * channels
    return (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVE" + b"fmt "
            + struct.pack("<IHHIIHH", 16, 1, channels, rate, rate * channels * bits // 8, channels * bits // 8, bits)
            + b"data" + struct.pack("<I", len(data)) + data)


class FakeFlow:
    """Stands in for Flow. Keeps each request, checks it against the schema, answers in the documented shape."""

    def __init__(self, text="ಕೋಲಾರ ಜಿಲ್ಲೆ", fail=None, language=None):
        self.text, self.fail, self.requests = text, fail, []
        self.language = language            # the language Flow says it heard; left out, the first one offered

    def __call__(self, request, timeout):
        body = json.loads(request.data.decode("utf-8"))
        self.requests.append({"url": request.full_url, "headers": dict(request.header_items()), "body": body,
                              "timeout": timeout})
        assert set(body) == {"audio", "language", "context"}
        assert isinstance(body["language"], list) and 1 <= len(body["language"]) <= 4
        assert all(code in CODES for code in body["language"]) and len(set(body["language"])) == len(body["language"])
        check_wav(base64.b64decode(body["audio"], validate=True))
        context = body["context"]
        assert set(context) <= {"app", "dictionary_context", "conversation", "content_text"}
        assert context["app"]["type"] in ("email", "ai", "other") and isinstance(context["app"]["name"], str)
        assert all(isinstance(w, str) and w for w in context["dictionary_context"])
        if "conversation" in context:
            assert isinstance(context["conversation"]["id"], str) and context["conversation"]["id"]
            assert all(m["role"] in ("user", "human", "assistant") and isinstance(m["content"], str)
                       for m in context["conversation"]["messages"])
        if self.fail:
            raise self.fail
        reply = io.BytesIO(json.dumps({"id": "550e8400-e29b-41d4-a716-446655440000", "text": self.text,
                                       "detected_language": self.language or body["language"][0], "total_time": 432,
                                       "generated_tokens": 9}).encode("utf-8"))
        reply.__enter__ = lambda *a: reply
        reply.__exit__ = lambda *a: False
        return reply


# ---------------------------------------------------------------- the names handed to Flow
def test_after_asking_for_the_district_flow_gets_district_names_not_crops():
    words = dictionary_context("kn", "district")
    assert all(d["kn"] in words for d in cat.DISTRICTS.values())
    assert not any(c["kn"] in words for c in cat.CROPS.values()) and "ಜಿಲ್ಲೆ" in words


def test_after_asking_for_the_crop_flow_gets_all_55_crops():
    assert dictionary_context("kn", "crop") == [c["kn"] for c in cat.CROPS.values()]


@pytest.mark.parametrize("waiting_for", ["understood", "service_yes_no"])
def test_after_asking_to_confirm_flow_gets_the_yes_and_no_words_first(waiting_for):
    words = dictionary_context("kn", waiting_for)
    assert words[:3] == ["ಹೌದು", "ಹೌ", "ಹೌದ್ರಿ"] and "ಇಲ್ಲ" in words and "ತಪ್ಪು" in words and "yes" not in words


@pytest.mark.parametrize("lang", CODES)
def test_for_a_new_question_flow_gets_services_districts_and_crops_in_the_page_language(lang):
    words = dictionary_context(lang)
    assert len(words) == len(set(w.lower() for w in words)) <= flow.MAX_DICTIONARY
    assert all(cat.DISTRICTS[d][lang] in words for d in cat.DISTRICTS)
    assert all(cat.CROPS[c][lang] in words for c in cat.COMMON_CROPS)
    assert cat.SERVICES["pmkisan"]["name"][lang] in words
    if lang != "en":
        assert all(flow._in_script(w, lang) for w in words)


# ---------------------------------------------------------------- the sound
def test_a_16_khz_one_channel_wav_is_accepted_and_measured():
    assert check_wav(wav(2.5)) == 2.5


@pytest.mark.parametrize("sound, why", [
    (b"not a wav file at all, only words that are long enough", "not a WAV"),
    (wav(1.0, rate=44100), "16 kHz"), (wav(1.0, channels=2), "one channel"), (wav(0.05), "shorter"),
    (wav(flow.MAX_SECONDS + 1), "longer"),
])
def test_any_other_sound_is_refused_before_it_is_sent(sound, why):
    with pytest.raises(ValueError) as caught:
        check_wav(sound)
    assert why in str(caught.value)


# ---------------------------------------------------------------- the request and the reply
def test_the_request_names_one_language_the_app_and_the_question_just_asked():
    body = build_request(wav(), "kn", "district", asked="ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿದ್ದೀರಿ?", conversation_id="abc")
    assert body["language"] == ["kn"] and body["context"]["app"] == {"name": "Krishi Voice", "type": "ai"}
    assert body["context"]["conversation"] == {"id": "abc", "participants": [], "messages": [
        {"role": "assistant", "content": "ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿದ್ದೀರಿ?"}]}
    assert body["context"]["content_text"] == "ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿದ್ದೀರಿ?"
    assert "conversation" not in build_request(wav(), "kn")["context"]


def test_flow_is_offered_the_pages_language_then_hindi_and_english_never_kannada_with_tamil():
    assert languages_for("kn") == ["kn", "hi", "en"]
    assert languages_for("ta") == ["ta", "hi", "en"]
    assert languages_for("hi") == ["hi", "en"]
    assert languages_for("en") == ["en", "hi"]
    for code in CODES:
        assert not {"kn", "ta"} <= set(languages_for(code))
    with pytest.raises(ValueError):
        languages_for("bn")


def test_flow_may_be_told_several_languages_with_the_pages_own_first():
    body = build_request(wav(), "ta", languages=["ta", "en", "kn", "hi"])
    assert body["language"] == ["ta", "en", "kn", "hi"]
    assert "கோலார்" in body["context"]["dictionary_context"]          # the names stay in the page's language
    for wrong in (["kn", "ta"], ["ta", "xx"]):
        with pytest.raises(ValueError):
            build_request(wav(), "ta", languages=wrong)


def test_the_key_goes_in_the_authorization_header_and_nowhere_else():
    fake = FakeFlow()
    heard = Ears("FLOW-KEY", opener=fake).hear(wav(1.5), "kn", "district", asked="ಯಾವ ಜಿಲ್ಲೆ?")
    sent = fake.requests[0]
    assert sent["url"] == flow.API_URL and sent["headers"]["Authorization"] == "Bearer FLOW-KEY"
    assert "FLOW-KEY" not in json.dumps(sent["body"]) and sent["timeout"] == flow.TIMEOUT
    assert heard == {"text": "ಕೋಲಾರ ಜಿಲ್ಲೆ", "language": "kn", "ms": 432, "seconds": 1.5, "dictionary": 33}


@pytest.mark.parametrize("failure, reason", [
    (urllib.error.HTTPError("u", 401, "Unauthorized", {}, None), "key_refused"),
    (urllib.error.HTTPError("u", 500, "Server error", {}, None), "flow_down"),
    (urllib.error.URLError("no route"), "flow_down"), (TimeoutError("slow"), "flow_down"),
])
def test_when_flow_cannot_be_used_the_reason_is_plain_and_holds_no_key(failure, reason):
    with pytest.raises(FlowError) as caught:
        Ears("SECRET-KEY", opener=FakeFlow(fail=failure)).hear(wav(), "kn")
    assert caught.value.reason == reason and "SECRET-KEY" not in str(caught.value)


def test_without_a_key_nothing_is_sent():
    fake = FakeFlow()
    ears = Ears(None, opener=fake)
    assert not ears.on
    with pytest.raises(FlowError) as caught:
        ears.hear(wav(), "kn")
    assert caught.value.reason == "off" and fake.requests == []


def test_the_owners_key_is_not_used_more_than_a_set_number_of_times_a_minute():
    fake, now = FakeFlow(), [0.0]
    ears = Ears("K", opener=fake, clock=lambda: now[0])
    for _ in range(flow.CALLS_PER_MINUTE):
        ears.hear(wav(), "kn")
    with pytest.raises(FlowError) as caught:
        ears.hear(wav(), "kn")
    assert caught.value.reason == "busy" and len(fake.requests) == flow.CALLS_PER_MINUTE
    now[0] = 61.0
    assert ears.hear(wav(), "kn")["text"]


# ---------------------------------------------------------------- the server
@pytest.fixture
def served(dialogue):
    fake = FakeFlow()
    server = make_server("127.0.0.1", 0, App(dialogue, ears=Ears("K", opener=fake)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % server.server_address[1], fake
    server.shutdown()
    server.server_close()


def sound(seconds=1.0):
    return base64.b64encode(wav(seconds)).decode("ascii")


def test_the_page_is_told_whether_flow_is_listening(served, dialogue):
    assert json.loads(get(served[0] + "/api/ui")[2])["flow"] == {"ears": True}
    assert App(dialogue, ears=Ears(None)).ui()["flow"] == {"ears": False}
    assert App(dialogue, ears=Ears(None)).listen({"audio": sound(), "lang": "kn"}) == {"ok": False, "reason": "off"}


def test_the_page_is_wispr_flow_only_unless_the_browser_is_asked_for(dialogue, monkeypatch):
    # The demo page offers Wispr Flow alone: by default the phone page, where Flow's keyboard types into the box
    # and there is no microphone button; KRISHI_MIC=flow brings back the round Wispr Flow button. The browser's
    # own speech recognition is used only with KRISHI_MIC=both (or App(mic="both")).
    monkeypatch.delenv("KRISHI_MIC", raising=False)
    assert App(dialogue, ears=Ears(None)).ui()["mic"] == "keyboard"
    assert App(dialogue, ears=Ears(None), mic="both").ui()["mic"] == "both"
    assert App(dialogue, ears=Ears(None), mic="flow").ui()["mic"] == "flow"
    monkeypatch.setenv("KRISHI_MIC", "both")
    assert App(dialogue, ears=Ears(None)).ui()["mic"] == "both"
    monkeypatch.setenv("KRISHI_MIC", "browser")
    assert App(dialogue, ears=Ears(None)).ui()["mic"] == "both"
    monkeypatch.setenv("KRISHI_MIC", "flow")
    assert App(dialogue, ears=Ears(None)).ui()["mic"] == "flow"
    monkeypatch.setenv("KRISHI_MIC", "anything else")
    assert App(dialogue, ears=Ears(None)).ui()["mic"] == "keyboard"
    assert App(dialogue, ears=Ears(None), mic="flow").analysis(None)["setup"]["voice_input"] == "flow"


def test_wispr_flows_own_logo_is_shown_only_once_its_file_is_added(dialogue, tmp_path, monkeypatch):
    from krishi_voice import server
    monkeypatch.setattr(server, "STATIC", str(tmp_path))
    assert App(dialogue, ears=Ears(None)).ui()["flow_logo"] is None       # the app does not draw Wispr's logo
    (tmp_path / "wispr-flow-logo.png").write_bytes(b"\x89PNG")
    assert App(dialogue, ears=Ears(None)).ui()["flow_logo"] == "/static/wispr-flow-logo.png"
    (tmp_path / "wispr-flow-logo.svg").write_text("<svg/>")
    assert App(dialogue, ears=Ears(None)).ui()["flow_logo"] == "/static/wispr-flow-logo.svg"


def test_the_page_offers_the_big_wispr_flow_button_and_a_small_browser_mic_and_no_promo_link():
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html"),
                encoding="utf-8").read()
    assert 'id="browser-mic"' in page and 'class="wave-icon"' in page and 'id="compare"' in page
    assert "promo_code" not in page and "get-flow" not in page


def test_a_reply_to_which_district_is_heard_with_the_district_names(served):
    base, fake = served
    status, asked = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "text": "ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ",
                                             "confidence": 0.9, "heard_by": "flow_api"})
    assert status == 200 and asked["state"] == "ASK"
    assert asked["explain"]["heard_by"].startswith("Wispr Flow (Voice Interface API)")
    status, heard = post(base + "/api/listen", {"audio": sound(1.2), "lang": "kn", "session_id": asked["session_id"],
                                               "asked": asked["message"]["kn"]})
    assert status == 200 and heard["ok"] and heard["text"] == "ಕೋಲಾರ ಜಿಲ್ಲೆ" and heard["waiting_for"] == "district"
    context = fake.requests[0]["body"]["context"]
    assert "ಕೋಲಾರ" in context["dictionary_context"] and "ಟೊಮೆಟೊ" not in context["dictionary_context"]
    assert context["conversation"]["messages"][0]["content"] == asked["message"]["kn"]
    status, said_back = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "text": heard["text"],
                                                 "session_id": asked["session_id"], "heard_by": "flow_api"})
    assert said_back["state"] == "CONFIRM" and "ಕೋಲಾರ" in said_back["say"]["kn"]   # said back, not answered


def test_the_server_offers_flow_the_careful_set_unless_told_to_hold_to_one(served, monkeypatch):
    base, fake = served
    post(base + "/api/listen", {"audio": sound(), "lang": "kn"})
    assert fake.requests[-1]["body"]["language"] == ["kn", "hi", "en"]
    post(base + "/api/listen", {"audio": sound(), "lang": "ta"})
    assert fake.requests[-1]["body"]["language"] == ["ta", "hi", "en"]
    monkeypatch.setenv("WISPR_FLOW_ONE_LANGUAGE", "1")
    post(base + "/api/listen", {"audio": sound(), "lang": "kn"})
    assert fake.requests[-1]["body"]["language"] == ["kn"]


def test_sound_that_is_not_base64_or_not_a_language_is_refused(served):
    base, fake = served
    assert post(base + "/api/listen", {"audio": "***", "lang": "kn"})[0] == 400
    assert post(base + "/api/listen", {"audio": sound(), "lang": "xx"})[0] == 400
    assert post(base + "/api/listen", {"audio": base64.b64encode(wav(1, rate=8000)).decode(), "lang": "kn"})[0] == 400
    assert post(base + "/api/listen", None, raw=b"x" * (1400 * 1024 + 1))[0] == 413
    assert fake.requests == []


def test_words_from_a_voice_keyboard_are_said_back_and_typed_words_are_not(served):
    base, _ = served
    question = "Will it rain in Kolar this week?"
    _, dictated = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "text": question,
                                           "heard_by": "dictation"})
    assert dictated["state"] == "CONFIRM" and dictated["explain"]["heard_by"].startswith("a voice keyboard")
    _, typed = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": question})
    assert typed["state"] == "ANSWER" and "heard_by" not in typed["explain"]


# ---------------------------------------------------------------- the kit for the Wispr Flow app
@pytest.mark.parametrize("lang", CODES)
def test_the_dictionary_files_match_the_apps_word_lists_and_flows_import_layout(lang):
    with open(os.path.join(ROOT, "flow", "dictionary_%s.csv" % lang), encoding="utf-8") as f:
        text = f.read()
    assert text == flow.dictionary_file(lang)                # run  python -m krishi_voice.flow  after a change
    lines = text.splitlines()
    assert 60 < len(lines) <= 1000 and all(0 < len(line) <= 60 for line in lines)
    assert all(cat.DISTRICTS[d][lang] in lines for d in cat.DISTRICTS)


@pytest.mark.parametrize("lang", CODES)
def test_every_snippet_expands_to_a_sentence_the_app_reads_as_meant(lang):
    with open(os.path.join(ROOT, "flow", "snippets_kolar_%s.json" % lang), encoding="utf-8") as f:
        items = json.load(f)
    assert items == flow.snippets(lang, "kolar") and len(items) == 2 + 2 * len(cat.COMMON_CROPS)
    assert all(set(i) == {"name", "text"} and len(i["name"]) <= 60 and len(i["text"]) <= 4000 for i in items)
    assert len({i["name"].lower() for i in items}) == len(items)
    n = len(cat.COMMON_CROPS)
    place, rain, prices, watch = items[0], items[1], items[2:2 + n], items[2 + n:]
    for item, crop in zip(watch, cat.COMMON_CROPS):       # "tomato video": the full ask for that crop's videos
        assert asks_for_videos(item["text"]) and crop in find_crops(item["text"]), item
    assert understand(place["text"]).district == "kolar" and not understand(place["text"]).ranked()
    reading = understand(rain["text"])
    assert reading.ranked()[0][0] == "weather" and reading.district == "kolar"
    for item, crop in zip(prices, cat.COMMON_CROPS):
        reading = understand(item["text"])
        assert (reading.ranked()[0][0], reading.district, reading.crop) == ("price", "kolar", crop), item


@pytest.mark.parametrize("lang", CODES)
def test_while_videos_show_flow_is_handed_the_video_commands_first(lang):
    words = flow.dictionary_context(lang, "videos")
    assert words[0] == flow.VIDEO_WORD[lang] and "stop" in words and "next video" in words
    assert all(w in words for ws in flow.VIDEO_COMMANDS[lang].values() for w in ws)
    assert cat.CROPS["tomato"][lang] in words and len(words) <= flow.MAX_DICTIONARY
    assert flow.VIDEO_WORD[lang] in flow.dictionary_context(lang)             # a new question: the word for video
    assert flow.VIDEO_WORD[lang] in flow.dictionary_file(lang).splitlines()


def test_every_language_has_every_video_command():
    kinds = {"play", "stop", "next", "voice_on", "voice_off"}
    assert set(flow.VIDEO_COMMANDS) == set(CODES)
    assert all(set(t) == kinds and all(t.values()) for t in flow.VIDEO_COMMANDS.values())
    page = open(os.path.join(ROOT, "static", "app.js"), encoding="utf-8").read()
    assert "function videoCommand(" in page and 'showing: videoButtons().length ? "videos" : ""' in page


def test_with_a_flow_key_the_big_wispr_flow_button_is_on_unless_krishi_mic_says_otherwise(dialogue, monkeypatch):
    monkeypatch.delenv("KRISHI_MIC", raising=False)
    assert App(dialogue, ears=Ears("test-key")).ui()["mic"] == "flow"
    assert App(dialogue, ears=Ears(None)).ui()["mic"] == "keyboard"
    monkeypatch.setenv("KRISHI_MIC", "keyboard")
    assert App(dialogue, ears=Ears("test-key")).ui()["mic"] == "keyboard"
    assert App(dialogue, ears=Ears(None)).ui()["video_commands"] == flow.VIDEO_COMMANDS


def test_with_videos_on_the_screen_flow_listens_for_the_video_commands(served):
    base, fake = served
    status, heard = post(base + "/api/listen", {"audio": sound(), "lang": "ta", "showing": "videos"})
    assert status == 200 and heard["waiting_for"] == "videos"
    words = fake.requests[-1]["body"]["context"]["dictionary_context"]
    assert words[0] == "வீடியோ" and "நிறுத்து" in words and "அடுத்த வீடியோ" in words
