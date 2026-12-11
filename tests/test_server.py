"""The web server, on a free local port, with the test forecast in place of the network."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from krishi_voice.server import App, make_server
from krishi_voice.strings import UI


@pytest.fixture
def base(dialogue):
    server = make_server("127.0.0.1", 0, App(dialogue))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % server.server_address[1]
    server.shutdown()
    server.server_close()


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, r.headers.get("Content-Type"), r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type"), e.read().decode("utf-8")


def post(url, body, raw=None):
    data = raw if raw is not None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def test_the_main_screen_and_its_files_load_with_no_keys(base):
    status, kind, page = get(base + "/")
    assert status == 200 and kind.startswith("text/html") and 'id="mic"' in page
    assert get(base + "/static/app.js")[0] == 200 and get(base + "/static/style.css")[0] == 200
    assert json.loads(get(base + "/api/health")[2])["ok"] is True
    prices = json.loads(get(base + "/api/prices")[2])        # where prices come from: no key in the tests
    assert prices["key_set"] is False and prices["live"] == [] and prices["says"]
    ui = json.loads(get(base + "/api/ui")[2])
    assert ui["ui"]["mic_idle"] == {"en": "Press and speak", "kn": "ಒತ್ತಿ ಮಾತನಾಡಿ", "hi": "दबाकर बोलिए",
                                    "ta": "அழுத்திப் பேசுங்கள்", "te": UI["mic_idle"]["te"],
                                    "ml": UI["mic_idle"]["ml"], "mr": "दाबा आणि बोला"} and len(ui["services"]) == 6
    assert ui["ui"]["title"]["en"] == "Krishi Voice"
    assert [(lang["code"], lang["speech"]) for lang in ui["languages"]] == [("kn", "kn-IN"), ("hi", "hi-IN"),
                                                                           ("ta", "ta-IN"), ("te", "te-IN"),
                                                                           ("ml", "ml-IN"), ("mr", "mr-IN"), ("en", "en-IN")]
    assert ui["default_language"] == "kn"
    assert len(ui["try"]) == 13 and set(ui["try"][0]) == {"id", "en", "kn", "hi", "ta", "te", "ml", "mr", "shows"}
    assert ui["five"][0] == {"id": "rain", "en": "Will it rain in Tumakuru this week?",
                             "kn": "ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?", "hi": "क्या इस हफ़्ते तुमकुरु में बारिश होगी?",
                             "ta": "இந்த வாரம் தும்கூரில் மழை பெய்யுமா?", "te": "ఈ వారం తుమకూరులో వర్షం పడుతుందా?",
                             "ml": "ഈ ആഴ്ച തുമകൂരുവിൽ മഴ പെയ്യുമോ?", "mr": "या आठवड्यात तुमकूरमध्ये पाऊस पडेल का?",
                             "service": "Weather and rain",
                             "district": "Tumakuru", "crop": None}


def test_the_other_pages_and_the_icon_load(base):
    status, kind, page = get(base + "/check")
    assert status == 200 and kind.startswith("text/html") and 'id="check-list"' in page
    assert get(base + "/static/check.js")[0] == 200
    assert get(base + "/static/icon.svg")[1] == "image/svg+xml" and get(base + "/favicon.ico")[0] == 200
    status, _, page = get(base + "/?judge=1")
    assert status == 200 and 'id="judge"' in page


def test_reading_one_sentence_touches_no_conversation(base):
    for sentence in ("ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?", "आज कोलार में टमाटर का भाव क्या है?",
                     "இன்று கோலாரில் தக்காளி விலை என்ன?"):
        status, read = post(base + "/api/read", {"text": sentence})
        assert status == 200 and read["service"] == "Mandi price" and read["tie"] is False, sentence
        assert (read["reading"]["district"], read["reading"]["crop"]) == ("Kolar", "tomato"), sentence
    assert "session_id" not in read
    _, tie = post(base + "/api/read", {"text": "my crop is damaged"})
    assert tie["service"] is None and tie["tie"] is True
    _, nothing = post(base + "/api/read", {})
    assert nothing["service"] is None and nothing["reading"]["services"] == []
    status, _, page = get(base + "/log?session=whatever")
    assert status == 200 and "No turns yet." in page                           # /api/read left no trace


def test_the_judge_mode_switches_travel_over_http(base):
    _, reply = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "text": "rain in Hassan",
                                         "confidence": 0.95, "simulated": True, "forecast_down": True})
    assert reply["explain"]["input"] == "mic (simulated)" and reply["state"] == "CONFIRM"
    assert "rain forecast for Hassan district" in reply["say"]["en"]                  # said back before the answer
    _, reply = post(base + "/api/turn", {"kind": "button", "choice": "yes", "session_id": reply["session_id"],
                                         "forecast_down": True})
    assert reply["card"]["answer"]["en"].startswith("The weather forecast is not available just now.")
    _, plain = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": "rain in Hassan",
                                         "simulated": "yes", "forecast_down": 1})     # only a true switch counts
    assert plain["explain"]["input"] == "typed" and plain["card"]["answer"]["en"].startswith("Hassan, next 7 days")


def test_a_conversation_over_http_keeps_its_session(base):
    _, first = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": "rain in Tumakuru"})
    assert first["card"]["answer"]["en"].startswith("Tumakuru, next 7 days")
    _, second = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": "and tomorrow?",
                                          "session_id": first["session_id"]})
    assert second["session_id"] == first["session_id"]
    assert second["card"]["answer"]["en"].startswith("Tumakuru, tomorrow")


def test_the_log_page_lists_the_turns_and_escapes_what_was_heard(base):
    _, reply = post(base + "/api/turn", {"kind": "utterance", "source": "typed",
                                         "text": "<script>alert(1)</script> rain in Kolar"})
    status, _, page = get(base + "/log?session=" + reply["session_id"])
    assert status == 200 and "weather for kolar" in page
    assert "<script>alert(1)</script>" not in page and "&lt;script&gt;" in page


def test_the_log_shows_one_conversation_unless_the_owner_asks_for_all(dialogue):
    def page_for(app, query=""):
        server = make_server("127.0.0.1", 0, app)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            root = "http://127.0.0.1:%d" % server.server_address[1]
            _, one = post(root + "/api/turn", {"kind": "utterance", "source": "typed", "text": "rain in Kolar"})
            _, two = post(root + "/api/turn", {"kind": "utterance", "source": "typed", "text": "rain in Hassan"})
            return one, two, get(root + "/log" + query.replace("ONE", one["session_id"]))[2]
        finally:
            server.shutdown()
            server.server_close()

    _, _, page = page_for(App(dialogue))                                       # the default: no one's turns
    assert "weather for" not in page and "No conversation chosen." in page
    _, _, page = page_for(App(dialogue), "?session=ONE")                       # one conversation, by its id
    assert "weather for kolar" in page and "weather for hassan" not in page
    assert "<li>Weather and rain fits with a score of 2. No other service matched.</li>" in page
    _, _, page = page_for(App(dialogue, log_page="all"))                       # the owner's own machine
    assert "weather for kolar" in page and "weather for hassan" in page


def test_bad_requests_are_refused(base):
    assert post(base + "/api/turn", {"kind": "dance"})[0] == 400
    assert post(base + "/api/turn", None, raw=b"not json")[0] == 400
    assert post(base + "/api/turn", None, raw=b"[1, 2]")[0] == 400
    assert post(base + "/api/turn", None, raw=b'{"kind":"utterance","text":"' + b"x" * 9000 + b'"}')[0] == 413
    assert post(base + "/api/read", None, raw=b"[1]")[0] == 400 and post(base + "/api/nothing", {})[0] == 404
    assert get(base + "/nothing")[0] == 404
    assert get(base + "/static/../app.py")[0] == 404
    assert get(base + "/static/%2e%2e/krishi_voice/server.py")[0] == 404


def test_a_conversation_in_hindi_and_in_tamil_over_http(base):
    _, hindi = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "confidence": 0.9,
                                         "text": "क्या इस हफ़्ते तुमकुरु में बारिश होगी?"})
    assert hindi["state"] == "CONFIRM" and hindi["say"]["hi"].startswith("मैंने यह समझा: आपको तुमकुरु ज़िले के")
    _, hindi = post(base + "/api/turn", {"kind": "utterance", "source": "mic", "confidence": 0.9, "text": "हाँ",
                                         "session_id": hindi["session_id"]})
    assert hindi["card"]["answer"]["hi"].startswith("तुमकुरु: अगले 7 दिनों में से 3 दिन बारिश का पूर्वानुमान है")
    _, tamil = post(base + "/api/turn", {"kind": "utterance", "source": "typed", "text": "நாளை?",
                                         "session_id": hindi["session_id"]})
    assert tamil["card"]["answer"]["ta"].startswith("தும்கூர், நாளை, 28 நவம்பர் 2026")       # one memory, any language
