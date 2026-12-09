"""The backend-analysis page: what the server reports about one conversation, and who may see which."""
import json
import threading

import pytest

from krishi_voice.flow import Ears
from krishi_voice.mandi import MandiBook
from krishi_voice.server import App, make_server

from test_mandi import FOLDER, talk
from test_server import get


def conversation(app):
    """A spoken price question through Flow, a yes, a price no district reported, and a topic no service covers."""
    said_back = app.turn({"kind": "utterance", "source": "mic", "text": "ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು",
                          "heard_by": "flow_api"})
    sid = said_back["session_id"]
    app.turn({"kind": "button", "choice": "yes", "session_id": sid})
    app.turn({"kind": "utterance", "source": "typed", "text": "sugarcane price in Tumakuru", "session_id": sid})
    app.turn({"kind": "utterance", "source": "mic", "text": "Which fertilizer should I use for ragi?",
              "heard_by": "dictation", "session_id": sid})
    return sid


@pytest.fixture
def app():
    return App(talk(MandiBook(FOLDER))[0], ears=Ears(None))


def test_with_no_conversation_named_nothing_is_shown(app):
    conversation(app)
    seen = app.analysis(None)
    assert seen["scope"] == "none" and seen["session"] is None and seen["turns"] == []
    assert app.analysis("no-such-id")["turns"] == []


def test_each_turn_is_reported_as_the_server_handled_it(app):
    sid = conversation(app)
    seen = app.analysis(sid)
    assert seen["scope"] == "one" and seen["session"] == sid
    first, second, third, fourth = seen["turns"]
    assert [t["n"] for t in seen["turns"]] == [1, 2, 3, 4]

    assert first["came"] == "flow_api" and first["arrived"] == "ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು"
    assert first["read"] == {"service": "Mandi price", "district": "Kolar", "crop": "tomato", "yes_no": None,
                             "flags": []}
    assert first["rule"] == "clear" and first["state"] == "CONFIRM" and first["source_kind"] == ""
    assert first["said"].startswith("I understood this:") and first["waiting_for"].startswith("a yes or a no")
    assert first["ranking"][0] == {"name": "Mandi price", "total": 2, "words": ["ಬೆಲೆ"]}

    assert second["came"] == "button" and second["state"] == "ANSWER" and second["source_kind"] == "report"
    assert second["source_name"].startswith("AGMARKNET through data.gov.in")
    assert second["rows"] == [{"market": "Mulbagal APMC", "commodity": "Tomato", "variety": "Tomato",
                               "grade": "Local", "low": "333", "high": "1400", "modal": "800"}]
    assert "800 rupees" in second["said"] and any("Report used" in step for step in second["steps"])

    assert third["came"] == "typed" and third["source_kind"] == "none" and third["rows"] == []
    assert fourth["came"] == "dictation" and fourth["rule"] == "not_covered" and fourth["read"]["crop"] == "ragi"


def test_the_opening_of_the_page_is_listed_as_turn_one_but_not_counted(app):
    sid = app.turn({"kind": "start"})["session_id"]
    assert app.analysis(sid)["summary"]["turns"] == 0
    app.turn({"kind": "utterance", "source": "typed", "text": "tomato price in Kolar", "session_id": sid})
    seen = app.analysis(sid)
    assert [(t["n"], t["came"]) for t in seen["turns"]] == [(1, "start"), (2, "typed")]
    assert seen["summary"]["turns"] == 1 and seen["summary"]["answered"] == 1
    assert seen["turns"][1]["record"][0]["turn"] == 2          # the record names the server's own turn numbers


def test_the_numbers_at_the_top_are_counted_from_the_turns(app):
    summary = app.analysis(conversation(app))["summary"]
    assert summary["turns"] == 4 and summary["said_back"] == 1 and summary["asked"] == 0
    assert summary["answered"] == 1 and summary["answered_by_kind"]["report"] == 1
    assert summary["refused"] == 2 and summary["not_understood"] == 0
    assert summary["came"] == {"flow_api": 1, "dictation": 1, "browser": 0, "stand_in": 0, "typed": 1, "button": 1,
                               "silence": 0}
    assert (summary["said_back"] + summary["asked"] + summary["answered"] + summary["refused"]
            + summary["not_understood"]) == summary["turns"]


def test_a_turn_with_nothing_heard_is_not_counted_as_a_refusal(app):
    sid = conversation(app)
    app.turn({"kind": "silence", "session_id": sid})
    seen = app.analysis(sid)
    assert seen["turns"][-1]["kind"] == "not_understood" and seen["summary"]["not_understood"] == 1
    assert [t["kind"] for t in seen["turns"][:4]] == ["said_back", "answered", "refused", "refused"]


def test_what_is_switched_on_is_reported_without_any_key():
    dialogue = talk(MandiBook(FOLDER, key="PRICE-SECRET", fetch=lambda key, day: []))[0]
    app = App(dialogue, ears=Ears("FLOW-SECRET"))
    seen = app.analysis(conversation(app))
    setup = seen["setup"]
    assert setup["flow_api_key"] is True and setup["data_gov_in_key"] is True and setup["language_model"] == "none"
    assert setup["mandi_newest"] == "2026-12-04" and setup["mandi_pairs"] == 212
    assert (setup["services"], setup["districts"], setup["crops"]) == (6, 31, 55)
    assert "SECRET" not in json.dumps(seen)


def test_the_owner_can_let_a_second_screen_follow_the_newest_conversation():
    app = App(talk(MandiBook(FOLDER))[0], log_page="all", ears=Ears(None))
    assert app.analysis(None)["scope"] == "newest" and app.analysis(None)["session"] is None
    conversation(app)
    newest = conversation(app)
    seen = app.analysis(None)
    assert seen["session"] == newest and seen["follow_newest"] is True and len(seen["turns"]) == 4


def test_the_page_and_its_data_are_served(app):
    sid = conversation(app)
    server = make_server("127.0.0.1", 0, app)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_address[1]
    try:
        status, _, page = get(base + "/analysis")
        assert status == 200 and "What the backend did" in page and "/static/analysis.js" in page
        assert "ಟೊಮೆಟೊ" not in page                         # the page itself holds no conversation: it asks for it
        status, kind, body = get(base + "/api/analysis?session=" + sid)
        assert status == 200 and "json" in kind and len(json.loads(body)["turns"]) == 4
        assert json.loads(get(base + "/api/analysis")[2])["turns"] == []
    finally:
        server.shutdown()
        server.server_close()
