"""The farm model (krishi_voice/farm.py): off unless the owner sets it up; when on, it answers what no checked
source covers, marks the answer as AI, and never stands in for a price or a forecast. No network is used here:
the model's server is a stand-in."""
import io
import json
import urllib.error

import pytest

from krishi_voice import catalogue as cat
from krishi_voice.farm import Advisor, AdvisorError, clean, district_from, language_of
from krishi_voice.flow import Ears
from krishi_voice.mandi import MandiBook
from krishi_voice.server import App

from test_mandi import FOLDER, talk


class FakeModel:
    """Stands in for the owner's farm model. Records what it was asked; can be switched to fail."""

    label = "Dhenu2 (test)"

    def __init__(self, answer="Sow groundnut in June after the first good rain. Use 60 kg of seed per acre.",
                 place="bengaluru"):
        self.asked, self.places, self.down = [], [], False
        self.reply, self.place = answer, place

    def answer(self, question, lang="en", district=None, crop=None, previous=None, pest=False):
        if self.down:
            raise AdvisorError("the model service could not be reached: test")
        self.asked.append({"question": question, "lang": lang, "district": district, "crop": crop,
                           "previous": previous, "pest": pest})
        return self.reply

    def district(self, place):
        if self.down:
            raise AdvisorError("the model service could not be reached: test")
        self.places.append(place)
        return self.place


def farm_talk(model=None):
    d, s = talk(MandiBook(FOLDER))
    d.advisor = model or FakeModel()
    return d, s


# --------------------------------------------------------------------------- the pieces
@pytest.mark.parametrize("text, lang", [("ಕಡಲೆಕಾಯಿ ಬೆಳೆಯುವುದು ಹೇಗೆ", "kn"), ("நிலக்கடலை எப்படி வளர்ப்பது", "ta"),
                                        ("मूंगफली कैसे उगाएँ", "hi"), ("How to grow peanut", "en"), ("", "en")])
def test_the_language_of_a_sentence_is_told_from_its_letters(text, lang):
    assert language_of(text) == lang


def test_an_answer_is_made_plain_for_reading_aloud():
    raw = "<think>the farmer wants...</think>## Groundnut\n- Sow in **June**\n2. Use 60 kg seed per acre\n`done`"
    assert clean(raw) == "Groundnut. Sow in June. Use 60 kg seed per acre. done."
    assert len(clean("Word. " * 600)) <= 1200


@pytest.mark.parametrize("reply, key", [("Bengaluru Urban", "bengaluru"), ("Bengaluru North.", "bengaluru_north"),
                                        ("It is in Bengaluru South district", "bengaluru_south"),
                                        ("Kolar", "kolar"), ("NONE", None), ("I do not know", None), ("", None)])
def test_the_district_the_model_names_is_read_from_the_list_only(reply, key):
    assert district_from(reply) == key


class Server:
    """A stand-in for the model's HTTP server: answers by URL, keeps the requests."""

    def __init__(self, replies):
        self.replies, self.requests = replies, []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        reply = self.replies[len(self.requests) - 1]
        if isinstance(reply, Exception):
            raise reply
        return io.BytesIO(reply.encode("utf-8"))


def test_an_openai_style_server_is_asked_with_the_key_and_the_language():
    server = Server([json.dumps({"choices": [{"message": {"content": "Sow in June.\n- 60 kg per acre"}}]})])
    model = Advisor("https://api.example.com/v1/chat/completions", key="SECRET-KEY", model="gemini-flash-latest",
                    label="Gemini", opener=server)
    assert model.answer("ಕಡಲೆಕಾಯಿ ಬೆಳೆಯುವುದು ಹೇಗೆ", "kn", district="Kolar", crop="groundnut") == \
        "Sow in June. 60 kg per acre."
    request = server.requests[0]
    body = json.loads(request.data)
    assert request.get_header("Authorization") == "Bearer SECRET-KEY" and body["model"] == "gemini-flash-latest"
    assert "Reply in Kannada only" in body["messages"][0]["content"]
    assert "Never give a market price" in body["messages"][0]["content"]
    assert body["messages"][1]["content"].startswith("The farmer is in Kolar district. The crop talked about is "
                                                     "groundnut.")


def test_a_gradio_space_is_asked_through_its_answer_endpoint():
    stream = "event: generating\ndata: [\"Sow\"]\n\nevent: complete\ndata: [\"Sow in June.\"]\n\n"
    server = Server([json.dumps({"event_id": "abc"}), stream])
    model = Advisor("https://joyjeni-krishi-dhenu.hf.space", key="hf_TOKEN", label="Dhenu2", opener=server)
    assert model.answer("How to grow peanut") == "Sow in June."
    start, result = server.requests
    assert start.full_url == "https://joyjeni-krishi-dhenu.hf.space/gradio_api/call/answer"
    assert json.loads(start.data)["data"][0] == "How to grow peanut"
    assert result.full_url.endswith("/gradio_api/call/answer/abc") and result.get_method() == "GET"


def test_the_place_question_gets_a_district_or_none():
    server = Server([json.dumps({"choices": [{"message": {"content": "Bengaluru Urban"}}]})])
    model = Advisor("https://api.example.com/v1/chat/completions", opener=server)
    assert model.district("I live in Vidyaranyapura") == "bengaluru"
    body = json.loads(server.requests[0].data)
    assert body["temperature"] == 0.0 and "Bengaluru North was called Bengaluru Rural" in body["messages"][0]["content"]


@pytest.mark.parametrize("failure, words", [
    (urllib.error.HTTPError("https://x", 429, "Too Many", {}, None), "status 429"),
    (urllib.error.URLError("no route"), "could not be reached"),
    (TimeoutError(), "longer than"),
])
def test_a_failure_says_why_in_one_line_and_never_shows_the_key(failure, words):
    model = Advisor("https://api.example.com/v1/chat/completions", key="SECRET-KEY", opener=Server([failure]))
    with pytest.raises(AdvisorError) as caught:
        model.answer("How to grow peanut")
    assert words in str(caught.value) and "SECRET" not in str(caught.value)


def test_the_model_is_off_unless_the_owner_sets_it_up(monkeypatch):
    monkeypatch.delenv("FARM_MODEL_URL", raising=False)
    assert Advisor.from_env() is None
    monkeypatch.setenv("FARM_MODEL_URL", "https://api.example.com/v1/chat/completions")
    monkeypatch.setenv("FARM_MODEL", "gemini-flash-latest")
    model = Advisor.from_env()
    assert model.label == "gemini-flash-latest" and not model.gradio


# --------------------------------------------------------------------------- in the conversation
def test_a_farm_question_no_service_covers_is_answered_by_the_model_and_marked_as_ai():
    model = FakeModel()
    d, s = farm_talk(model)
    out = d.turn(s, "utterance", text="How to grow peanut", source="typed")
    card = out["card"]
    assert out["state"] == "ANSWER" and card["service"]["en"] == "Farm advice (AI)"
    assert card["answer"]["en"].startswith("Sow groundnut in June") and "This answer is from an AI" in card["answer"]["en"]
    assert card["answer"]["kn"].startswith("Sow groundnut in June")      # the model's words, whatever the page shows
    assert cat.HELPLINE_NUMBER in card["answer"]["en"] and out["helpline"] == cat.HELPLINE_NUMBER
    assert card["source"]["en"].startswith("Source: Dhenu2 (test), an AI model")
    assert out["explain"]["source"]["kind"] == "model" and out["explain"]["model"] == "Dhenu2 (test)"
    assert out["explain"]["route"]["rule"] == "farm"
    assert model.asked[0]["question"] == "How to grow peanut" and model.asked[0]["lang"] == "en"


def test_a_spoken_farm_question_is_said_back_before_the_model_is_asked():
    model = FakeModel()
    d, s = farm_talk(model)
    said = d.turn(s, "utterance", text="how to grow peanut", source="mic", confidence=0.9)
    assert said["state"] == "CONFIRM" and model.asked == []
    assert said["say"]["en"] == ("I understood this: you want farm advice on this: how to grow peanut. Is that right? "
                                 "Say yes or no.")
    out = d.turn(s, "utterance", text="yes", source="mic", confidence=0.9)
    assert out["state"] == "ANSWER" and out["explain"]["source"]["kind"] == "model" and len(model.asked) == 1


def test_a_question_with_no_service_word_goes_to_the_model_and_a_follow_up_carries_the_first_question():
    model = FakeModel()
    d, s = farm_talk(model)
    d.turn(s, "utterance", text="which schemes help small farmers buy a drip system", source="typed")
    assert model.asked[0]["previous"] is None
    out = d.turn(s, "utterance", text="and for ragi?", source="typed")
    assert out["explain"]["route"]["rule"] == "farm"
    assert model.asked[1]["previous"] == "which schemes help small farmers buy a drip system"
    assert model.asked[1]["crop"] == "ragi"


def test_a_pest_question_is_answered_by_the_model_with_chemicals_and_doses_allowed():
    model = FakeModel(answer="This looks like leaf miner. Spray neem oil, 5 ml per litre of water.")
    d, s = farm_talk(model)
    out = d.turn(s, "utterance", text="insects are eating my tomato leaves, which pesticide and how much",
                 source="typed")
    assert out["card"]["answer"]["en"].startswith("This looks like leaf miner") and model.asked[0]["pest"] is True
    assert out["explain"]["source"]["kind"] == "model"


def test_when_the_model_cannot_answer_the_app_says_so_and_a_pest_question_gets_the_fixed_line():
    model = FakeModel()
    model.down = True
    d, s = farm_talk(model)
    out = d.turn(s, "utterance", text="How to grow peanut", source="typed")
    assert out["card"] is None and out["say"]["en"].startswith("The farm model is not available just now.")
    assert out["helpline"] == cat.HELPLINE_NUMBER
    pest = d.turn(s, "utterance", text="insects are eating my tomato leaves", source="typed")
    assert pest["card"]["answer"]["en"].startswith("This is a pest or disease question. Please do not spray anything yet.")


def test_a_place_that_is_not_a_district_is_placed_by_the_model_and_the_price_is_for_that_district():
    model = FakeModel(place="bengaluru")
    d, s = farm_talk(model)
    asked = d.turn(s, "utterance", text="groundnut price", source="typed")
    assert asked["state"] == "ASK" and asked["say"]["en"].startswith("Which district are you in?")
    out = d.turn(s, "utterance", text="I live in Vidyaranyapura", source="typed")
    assert model.places == ["I live in Vidyaranyapura"]
    assert out["state"] == "ANSWER" and "Bengaluru Urban" in out["card"]["answer"]["en"]
    assert out["memory"]["district"] == "bengaluru"
    assert any("puts the place the farmer named in Bengaluru Urban" in step for step in out["explain"]["steps"])


def test_a_spoken_place_is_said_back_with_the_district_before_the_price_is_given():
    d, s = farm_talk(FakeModel(place="bengaluru"))
    d.turn(s, "utterance", text="groundnut price", source="mic", confidence=0.9)
    out = d.turn(s, "utterance", text="I live in Vidyaranyapura", source="mic", confidence=0.9)
    assert out["state"] == "CONFIRM" and "Bengaluru Urban" in out["say"]["en"]


def test_prices_and_forecasts_never_go_to_the_model():
    model = FakeModel()
    d, s = farm_talk(model)
    d.turn(s, "utterance", text="tomato price in Kolar", source="typed")
    d.turn(s, "utterance", text="sugarcane price in Tumakuru", source="typed")
    assert model.asked == []


def test_the_page_and_the_analysis_say_which_model_is_on():
    d, s = farm_talk()
    app = App(d, ears=Ears(None))
    assert app.ui()["farm"] == {"on": True, "model": "Dhenu2 (test)"}
    sid = app.turn({"kind": "utterance", "source": "typed", "text": "How to grow peanut"})["session_id"]
    seen = app.analysis(sid)
    assert seen["setup"]["language_model"] == "Dhenu2 (test)"
    assert seen["summary"]["answered_by_kind"]["model"] == 1 and seen["turns"][0]["kind"] == "answered"
    plain = App(talk(MandiBook(FOLDER))[0], ears=Ears(None))
    assert plain.ui()["farm"] == {"on": False, "model": None}
