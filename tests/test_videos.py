"""Farm videos on Instagram, hand-picked by the owner, found by voice (krishi_voice/videos.py).

The links below are made-up shortcodes in Instagram's link layout, used only to test the matching. No real post is
named here."""
import json

import pytest

from conftest import NOW
from krishi_voice.dialogue import ROUTES, Dialogue
from krishi_voice.prices import PriceBook
from krishi_voice.server import App
from krishi_voice.videos import Shelf, asks_for_videos, asks_how_to_grow, clean_link
from krishi_voice.weather import Forecasts

CHECK = {"source": "official", "comments": "mostly positive", "checked": "2026-12-11"}
SHELF = {"videos": [
    dict(CHECK, link="https://www.instagram.com/reel/TestTomato1/", crops=["tomato"], by="@test_kvk",
         title={"en": "Staking tomato", "kn": "ಟೊಮೆಟೊಗೆ ಕೋಲು"}),
    dict(CHECK, link="https://instagram.com/p/TestRagi01/?igsh=abc", crops=["ragi"], source="farmer", comments="mixed"),
    dict(CHECK, link="https://www.instagram.com/reel/TestDrip01/", words=["drip", "ಹನಿ ನೀರಾವರಿ", "टपक सिंचाई"]),
    dict(CHECK, link="https://www.instagram.com/reel/TestTomato2/", crops=["tomato"], words=["drip"]),
]}


@pytest.fixture
def shelf():
    return Shelf.from_data(SHELF)


@pytest.fixture
def ask(weather, price_file, session, shelf):
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock, videos=shelf)

    def _ask(text, typed=False):
        return d.turn(session, "utterance", text, confidence=0.9, source="typed" if typed else "mic")
    return _ask


def links(reply):
    return [v["link"] for v in reply.get("videos", [])]


def test_only_instagram_posts_and_reels_are_taken_written_one_way():
    assert clean_link("https://instagram.com/reels/AbC_d-12/?igsh=x") == "https://www.instagram.com/reel/AbC_d-12/"
    assert clean_link("https://www.instagram.com/p/AbCde/") == "https://www.instagram.com/p/AbCde/"
    for bad in ("https://www.instagram.com/someone/", "https://evil.example/reel/AbCde/", "javascript:alert(1)",
                "https://www.instagram.com.evil.example/p/AbCde/", None, 7):
        assert clean_link(bad) is None, bad


def test_the_owners_rules_decide_what_is_shown():
    bad = {"videos": [
        dict(CHECK, link="https://www.instagram.com/reel/Negative1/", crops=["tomato"], comments="mostly negative"),
        dict(CHECK, link="https://www.instagram.com/reel/NoSource1/", crops=["tomato"], source="influencer"),
        dict(CHECK, link="https://www.instagram.com/reel/NotRead01/", crops=["tomato"], checked=""),
        dict(CHECK, link="https://www.youtube.com/watch?v=x", crops=["tomato"]),
        dict(CHECK, link="https://www.instagram.com/reel/NoTopic01/"),
        dict(CHECK, link="https://www.instagram.com/reel/Good00001/", crops=["tomato", "dragonfruit"]),
        dict(CHECK, link="https://www.instagram.com/reel/Good00001/", crops=["tomato"]),
    ]}
    shelf = Shelf.from_data(bad)
    assert [v.link for v in shelf.videos] == ["https://www.instagram.com/reel/Good00001/"]
    assert shelf.videos[0].crops == ["tomato"]
    said = " | ".join(shelf.skipped)
    for words in ("mostly negative", '"official" or "farmer"', "read its comments first", "not a link to a public",
                  "no crop and no words", "dragonfruit", "listed twice"):
        assert words in said, words


def test_a_request_for_videos_is_heard_in_four_languages():
    for text in ("Show me tomato videos", "tamatar ka video dikhao", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ", "ಟೊಮೆಟೊ ವೀಡಿಯೊಗಳು",
                 "टमाटर का वीडियो दिखाइए", "தக்காளி வீடியோ காட்டுங்கள்", "any reels on ragi?"):
        assert asks_for_videos(text), text
    for text in ("What is the tomato price in Kolar today?", "ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ", "freely available seeds"):
        assert not asks_for_videos(text), text


def test_the_crop_named_picks_the_videos(ask):
    r = ask("ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ")
    assert r["state"] == "LISTEN" and r["card"] is None
    assert links(r) == ["https://www.instagram.com/reel/TestTomato1/", "https://www.instagram.com/reel/TestTomato2/"]
    assert r["say"]["en"] == "Here are farm videos about tomato, from Instagram. Tap one to play it."
    assert r["say"]["kn"].startswith("ಟೊಮೆಟೊ ಬಗ್ಗೆ")
    first = r["videos"][0]
    assert first["source"] == "official" and first["by"] == "@test_kvk" and first["title"]["ta"] == "Staking tomato"
    x = r["explain"]
    assert x["route"]["rule"] == "videos" and x["route"]["label"] == ROUTES["videos"]
    assert any("the crop named: tomato" in step for step in x["steps"])


def test_words_listed_with_a_video_find_it_in_any_language(ask):
    assert links(ask("ಹನಿ ನೀರಾವರಿ ವಿಡಿಯೋ")) == ["https://www.instagram.com/reel/TestDrip01/"]
    assert links(ask("drip irrigation videos")) == ["https://www.instagram.com/reel/TestDrip01/",
                                                    "https://www.instagram.com/reel/TestTomato2/"]
    assert links(ask("टपक सिंचाई का वीडियो")) == ["https://www.instagram.com/reel/TestDrip01/"]


def test_a_crop_with_no_video_gets_no_unrelated_video(ask):
    r = ask("cotton videos please")
    assert "videos" not in r
    assert r["say"]["en"].startswith("I have no videos about cotton yet.")


def test_no_crop_named_uses_the_conversation_then_the_list(ask):
    assert len(links(ask("show me farm videos"))) == 3
    ask("ಕೋಲಾರದಲ್ಲಿ ರಾಗಿ ಬೆಲೆ ಎಷ್ಟು?", typed=True)
    assert links(ask("any video?")) == ["https://www.instagram.com/p/TestRagi01/"]


def test_a_request_for_videos_drops_a_waiting_question_and_nothing_else_changes(ask):
    r = ask("Will it rain in Tumakuru this week?")
    assert r["state"] == "CONFIRM"
    r = ask("tomato video")
    assert links(r) and r["explain"]["waiting_for"] is None
    r = ask("Will it rain in Tumakuru this week?")
    assert r["state"] == "CONFIRM" and "videos" not in r


def test_with_no_videos_listed_the_app_answers_as_before(weather, price_file, session):
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock, videos=Shelf())
    r = d.turn(session, "utterance", "Show me tomato videos", source="typed")
    assert "videos" not in r and r["explain"]["route"]["rule"] == "no_source"


def test_the_server_reads_the_owners_file(tmp_path, weather, price_file):
    path = tmp_path / "videos.json"
    path.write_text(json.dumps(SHELF), encoding="utf-8")
    clock = lambda: NOW
    app = App(Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                       videos=Shelf.from_file(str(path))), log_page="own", mic="keyboard", customers={})
    r = app.turn({"kind": "utterance", "text": "ragi video", "source": "mic", "heard_by": "dictation"})
    assert links(r) == ["https://www.instagram.com/p/TestRagi01/"]
    assert r["explain"]["heard_by"].startswith("a voice keyboard")
    assert "videos_title" in app.ui()["ui"]
    assert Shelf.from_file(str(tmp_path / "missing.json")).videos == []


def test_the_shipped_file_can_be_read():
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "videos.json")
    shelf = Shelf.from_file(path)
    assert shelf.skipped == []


GROWN = {"videos": [
    dict(CHECK, link="https://www.instagram.com/reel/TestTamil01/", crops=["tomato"], source="farmer",
         language="ta", summary={"kn": "ಟೊಮೆಟೊ ಸಸಿ ನಾಟಿ ಮಾಡುವ ಬಗೆ.", "en": "How to plant tomato seedlings."}),
    dict(CHECK, link="https://www.instagram.com/reel/TestKanna1/", crops=["tomato"], language="kn"),
    dict(CHECK, link="https://www.instagram.com/reel/TestBadLan/", crops=["ragi"], language="fr",
         summary={"xx": "nothing", "en": " "}),
]}


@pytest.fixture
def grown(weather, price_file, session):
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 videos=Shelf.from_data(GROWN))

    def _ask(text):
        return d.turn(session, "utterance", text, confidence=0.9, source="typed")
    return _ask


def test_a_question_on_how_to_grow_is_heard_in_four_languages():
    for text in ("How do I grow tomato?", "how to cultivate ragi", "ಟೊಮೆಟೊ ಹೇಗೆ ಬೆಳೆಯುವುದು?",
                 "ರಾಗಿ ಬೆಳೆಯಲು ಹೇಗೆ?", "टमाटर की खेती कैसे करें?", "தக்காளி எப்படி சாகுபடி செய்வது?"):
        assert asks_how_to_grow(text), text
    for text in ("How is the tomato price in Kolar?", "ಟೊಮೆಟೊ ಬೆಳೆ ಹೇಗಿದೆ?", "टमाटर में खाद कैसे डालें?",
                 "grow tomato"):
        assert not asks_how_to_grow(text), text


def test_how_to_grow_a_crop_with_a_video_shows_it_with_the_summary_read_out(grown):
    r = grown("ಟೊಮೆಟೊ ಹೇಗೆ ಬೆಳೆಯುವುದು?")
    assert r["explain"]["route"]["rule"] == "videos"
    # Asked in Kannada: the Kannada video first, so nothing needs to be summed up in Kannada.
    assert links(r) == ["https://www.instagram.com/reel/TestKanna1/", "https://www.instagram.com/reel/TestTamil01/"]
    assert r["videos"][1]["spoken"] == "ta" and r["videos"][1]["summary"]["kn"].startswith("ಟೊಮೆಟೊ ಸಸಿ")


def test_a_tamil_video_for_a_kannada_question_is_summed_up_in_kannada(weather, price_file, session):
    clock = lambda: NOW
    only_tamil = {"videos": GROWN["videos"][:1]}
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 videos=Shelf.from_data(only_tamil))
    r = d.turn(session, "utterance", "ಟೊಮೆಟೊ ಹೇಗೆ ಬೆಳೆಯುವುದು?", confidence=0.9, source="typed")
    assert links(r) == ["https://www.instagram.com/reel/TestTamil01/"]
    assert r["say"]["kn"].endswith("ಮೊದಲ ವಿಡಿಯೋದ ಭಾಷೆ ತಮಿಳು. ಅದರಲ್ಲಿ ಹೇಳಿರುವುದು: ಟೊಮೆಟೊ ಸಸಿ ನಾಟಿ ಮಾಡುವ ಬಗೆ.")
    assert r["say"]["en"].endswith("The first video is in Tamil. It says: How to plant tomato seedlings.")
    assert r["say"]["ta"] == "தக்காளி பற்றிய இன்ஸ்டாகிராம் விவசாய வீடியோக்கள் இதோ. பார்க்க ஒன்றைத் தொடுங்கள்."
    assert "summary" not in r["say"]["hi"] and "तमिल" not in r["say"]["hi"]


def test_how_to_grow_a_crop_with_no_video_is_answered_as_before(grown):
    r = grown("How do I grow cotton?")
    assert "videos" not in r and r["explain"]["route"]["rule"] != "videos"


def test_a_wrong_language_or_summary_is_left_out_and_named():
    shelf = Shelf.from_data(GROWN)
    ragi = [v for v in shelf.videos if "ragi" in v.crops][0]
    assert ragi.language == "" and ragi.summary == {}
    assert any("language 'fr'" in line for line in shelf.skipped)
    tamil = shelf.videos[0]
    assert tamil.summary == {"kn": "ಟೊಮೆಟೊ ಸಸಿ ನಾಟಿ ಮಾಡುವ ಬಗೆ.", "en": "How to plant tomato seedlings."}


def test_the_shipped_red_banana_video_answers_a_kannada_question_with_a_kannada_summary(weather, price_file, session):
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "videos.json")
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 videos=Shelf.from_file(path))
    r = d.turn(session, "utterance", "ಬಾಳೆ ಹೇಗೆ ಬೆಳೆಯುವುದು?", confidence=0.9, source="mic")
    assert links(r) == ["https://www.instagram.com/p/DasoTzdhuGl/"]
    assert "ತಮಿಳು" in r["say"]["kn"] and "ಕೆಂಪು ಬಾಳೆಗೊನೆ" in r["say"]["kn"]
    assert r["videos"][0]["spoken"] == "ta"


def test_a_voiceover_is_read_line_by_line_at_its_times():
    from krishi_voice.videos import voiceover_lines
    shelf = Shelf.from_data({"videos": [dict(CHECK, link="https://www.instagram.com/reel/TestVoice1/", crops=["banana"],
                                             language="ta",
                                             voiceover={"kn": ["0:07 ಎರಡನೆಯ ಸಾಲು", "0:00 ಮೊದಲ ಸಾಲು"],
                                                        "en": ["no time here"], "ta": ["0:00 own language"]})]})
    v = shelf.videos[0]
    assert v.voiceover == {"kn": [{"at": 0, "text": "ಮೊದಲ ಸಾಲು"}, {"at": 7, "text": "ಎರಡನೆಯ ಸಾಲು"}]}
    assert v.view()["voiceover"]["kn"][1] == {"at": 7, "text": "ಎರಡನೆಯ ಸಾಲು"}
    assert sum("voiceover is left out" in line for line in shelf.skipped) == 2
    assert voiceover_lines(["1:05 later"]) == [{"at": 65, "text": "later"}]
    assert voiceover_lines([]) is None
