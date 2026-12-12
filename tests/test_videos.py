"""Farm videos on YouTube and Instagram, hand-picked by the owner, found by voice (krishi_voice/videos.py), and more
found on YouTube (krishi_voice/youtube.py).

The links below are made-up ids in YouTube's and Instagram's link layouts, used only to test the matching. No real
post is named here, except in the tests of the shipped file."""
import json
import os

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
        dict(CHECK, link="https://www.youtube.com/watch?v=x", crops=["tomato"]),     # too short to be a video id
        dict(CHECK, link="https://www.instagram.com/reel/NoTopic01/"),
        dict(CHECK, link="https://www.instagram.com/reel/Good00001/", crops=["tomato", "dragonfruit"]),
        dict(CHECK, link="https://www.instagram.com/reel/Good00001/", crops=["tomato"]),
    ]}
    shelf = Shelf.from_data(bad)
    assert [v.link for v in shelf.videos] == ["https://www.instagram.com/reel/Good00001/"]
    assert shelf.videos[0].crops == ["tomato"]
    said = " | ".join(shelf.skipped)
    for words in ("mostly negative", '"official" or "farmer"', "read its comments first", "not a link to a YouTube video",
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
    assert r["say"]["en"] == "Here are farm videos about tomato. Tap one to play it."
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
    assert r["say"]["ta"] == "தக்காளி பற்றிய விவசாய வீடியோக்கள் இதோ. பார்க்க ஒன்றைத் தொடுங்கள்."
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
    assert links(r) == ["https://www.youtube.com/watch?v=tkjXX1pNIQA"]
    assert "ತಮಿಳು" in r["say"]["kn"] and "ಕೆಂಪು ಬಾಳೆ" in r["say"]["kn"]
    v = r["videos"][0]
    assert v["spoken"] == "ta" and v["kind"] == "youtube" and v["youtube_id"] == "tkjXX1pNIQA"
    assert sorted(v["voiceover"]) == ["en", "hi", "kn", "ml", "mr", "te"]
    # The lines in each language are at the same times, so the voice is with the video whichever is chosen.
    times = {lang: [l["at"] for l in lines] for lang, lines in v["voiceover"].items()}
    assert times["en"] == times["kn"] == times["hi"] == times["mr"]


def test_a_marathi_question_gets_the_red_banana_video_with_a_marathi_summary(weather, price_file, session):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "videos.json")
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 videos=Shelf.from_file(path))
    r = d.turn(session, "utterance", "लाल केळीची लागवड कशी करायची?", confidence=0.9, source="mic")
    assert links(r) == ["https://www.youtube.com/watch?v=tkjXX1pNIQA"]
    assert "तमिळ" in r["say"]["mr"] and "लाल केळी" in r["say"]["mr"]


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


def test_youtube_links_are_taken_written_one_way():
    from krishi_voice.videos import youtube_id
    for link in ("https://www.youtube.com/watch?v=AbCdEfGh_1-", "https://youtu.be/AbCdEfGh_1-?si=x",
                 "https://m.youtube.com/watch?feature=share&v=AbCdEfGh_1-", "https://www.youtube.com/shorts/AbCdEfGh_1-"):
        assert clean_link(link) == "https://www.youtube.com/watch?v=AbCdEfGh_1-", link
    for bad in ("https://www.youtube.com/watch?v=short", "https://youtube.com.evil.example/watch?v=AbCdEfGh_1-",
                "https://www.youtube.com/@channel", "https://evil.example/?u=https://youtu.be/AbCdEfGh_1-"):
        assert clean_link(bad) is None, bad
    assert youtube_id("https://www.instagram.com/p/AbCde/") is None
    shelf = Shelf.from_data({"videos": [dict(CHECK, link="https://youtu.be/AbCdEfGh_1-", crops=["tomato"])]})
    view = shelf.videos[0].view()
    assert view["kind"] == "youtube" and view["youtube_id"] == "AbCdEfGh_1-"
    assert Shelf.from_data(SHELF).videos[0].view()["kind"] == "instagram"


class FakeYouTube:
    """The YouTube Data API's answers, made up: three videos found, one judged on each of the owner's rules."""

    def __init__(self, fail=False):
        self.calls = []
        self.fail = fail

    def __call__(self, path, params):
        self.calls.append((path, dict(params)))
        if self.fail:
            raise OSError("no network")
        if path == "search":
            return {"items": [{"id": {"videoId": vid}} for vid in
                              ("GoodVideo01", "AiVideo0001", "Negative001", "FewViews001", "GoodVideo02")]}
        if path == "videos":
            def video(vid, title, views=5000, likes=200, tags=()):
                return {"id": vid, "snippet": {"title": title, "channelTitle": "Raitha " + vid, "description": "",
                                               "tags": list(tags), "liveBroadcastContent": "none"},
                        "statistics": {"viewCount": str(views), "likeCount": str(likes), "commentCount": "30"},
                        "status": {"embeddable": True}}
            return {"items": [video("GoodVideo01", "ಟೊಮೆಟೊ ಕೃಷಿ"), video("AiVideo0001", "Tomato farming", tags=["AI generated"]),
                              video("Negative001", "ಟೊಮೆಟೊ ಲಾಭ"), video("FewViews001", "ಟೊಮೆಟೊ", views=300),
                              video("GoodVideo02", "ಟೊಮೆಟೊ ಬೆಳೆ")]}
        if path == "commentThreads":
            texts = (["ಸುಳ್ಳು ಮಾಹಿತಿ", "wrong info", "fake", "ಚೆನ್ನಾಗಿದೆ"] if params["videoId"] == "Negative001"
                     else ["ತುಂಬಾ ಉಪಯುಕ್ತ", "super", "wrong spacing I think", "ಧನ್ಯವಾದ"])
            return {"items": [{"snippet": {"topLevelComment": {"snippet": {"textDisplay": t}}}} for t in texts]}
        raise AssertionError(path)


def test_youtube_is_searched_in_the_farmers_language_and_the_owners_rules_are_applied():
    from krishi_voice.youtube import Finder
    get = FakeYouTube()
    finder = Finder("test-key", get=get, clock=lambda: 1_800_000_000)
    found = finder.find("tomato", "kn")
    assert [v.link for v in found] == ["https://www.youtube.com/watch?v=GoodVideo01",
                                       "https://www.youtube.com/watch?v=GoodVideo02"]
    search = get.calls[0][1]
    assert search["q"] == "ಟೊಮೆಟೊ ಕೃಷಿ" and search["relevanceLanguage"] == "kn" and search["videoEmbeddable"] == "true"
    assert found[0].source == "found" and found[0].view()["kind"] == "youtube"
    calls = len(get.calls)
    assert [v.link for v in finder.find("tomato", "kn", skip=["https://www.youtube.com/watch?v=GoodVideo01"])] == \
        ["https://www.youtube.com/watch?v=GoodVideo02"]
    assert len(get.calls) == calls                    # kept, not searched again
    assert Finder("", get=get).find("tomato", "kn") == []
    broken = Finder("test-key", get=FakeYouTube(fail=True))
    assert broken.find("tomato", "kn") == [] and "no network" in broken.last_error


def test_videos_found_on_youtube_fill_up_the_owners_list(weather, price_file, session):
    from krishi_voice.youtube import Finder
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 videos=Shelf.from_data(SHELF), finder=Finder("test-key", get=FakeYouTube()))
    r = d.turn(session, "utterance", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ", confidence=0.9, source="typed")
    assert links(r) == ["https://www.instagram.com/reel/TestTomato1/", "https://www.instagram.com/reel/TestTomato2/",
                        "https://www.youtube.com/watch?v=GoodVideo01"]
    assert r["videos"][2]["source"] == "found"
    # No video of the owner's for cotton: a question on growing it now shows YouTube's.
    r = d.turn(session, "utterance", "How do I grow cotton?", confidence=0.9, source="typed")
    assert r["explain"]["route"]["rule"] == "videos" and len(r["videos"]) == 2


def test_a_how_to_grow_question_with_no_video_still_gets_an_answer(weather, price_file, session):
    # The YouTube key is refused, as on the live site on 11 Dec: the farmer still hears the helpline answer,
    # not "no videos". A request that only asks for videos says there are none, with the helpline.
    from krishi_voice.youtube import Finder
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 videos=Shelf.from_data(SHELF), finder=Finder("bad-key", get=FakeYouTube(fail=True)))
    r = d.turn(session, "utterance", "how to cultivate watermelon", confidence=0.9, source="mic")
    assert "videos" not in r and r["explain"]["route"]["rule"] == "no_source"
    assert "1800-180-1551" in r["say"]["en"] and r["helpline"]
    r = d.turn(session, "utterance", "watermelon video", confidence=0.9, source="mic")
    assert r["explain"]["route"]["rule"] == "videos" and "watermelon" in r["say"]["en"] and r["helpline"]


# ---- a price asked with the videos is answered first, from data.gov.in; the weather is kept for after a video
@pytest.fixture
def priced(weather, price_file, session, shelf):
    price_file.write_text("market,crop,date,price_rs_per_quintal\nkolar,tomato,2026-11-27,1850\n", encoding="utf-8")
    clock = lambda: NOW
    return Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock, videos=shelf)


@pytest.mark.parametrize("text", [
    "show me tomato videos and the price in Kolar",
    "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ, ಕೋಲಾರದಲ್ಲಿ ಬೆಲೆ ಎಷ್ಟು?",
    "टमाटर का वीडियो दिखाओ और कोलार में भाव क्या है",
    "टोमॅटोचा व्हिडिओ दाखवा आणि कोलारमध्ये भाव काय आहे",
])
def test_a_price_asked_with_the_videos_is_answered_first_and_no_video_is_shown(priced, session, text):
    """The owner's choice (11 Dec): what data.gov.in can answer is answered first; YouTube only when it can't."""
    r = priced.turn(session, "utterance", text, source="typed")
    assert r["state"] == "ANSWER" and "1850" in r["card"]["answer"]["en"].replace(",", "")
    assert "videos" not in r and "after_video" not in r and session.after_video is None
    assert any("answered first" in step for step in r["explain"]["steps"])


def test_a_price_asked_with_the_videos_but_with_no_report_shows_the_videos_instead(priced, session):
    r = priced.turn(session, "utterance", "show me tomato videos and the price in Mandya", source="typed")
    assert r["helpline"] and "1850" not in r["say"]["en"]
    assert links(r) == ["https://www.instagram.com/reel/TestTomato1/", "https://www.instagram.com/reel/TestTomato2/"]


def test_when_data_gov_in_cannot_be_reached_the_crops_videos_are_shown(session, shelf):
    from krishi_voice.mandi import MandiBook

    def down(key, day):
        raise OSError("data.gov.in could not be reached: test")

    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=lambda lat, lon: {}, clock=clock), PriceBook("/no/such/file.csv"), clock=clock,
                 videos=shelf, mandi=MandiBook(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "mandi"),
                                               key="K", fetch=down))
    r = d.turn(session, "utterance", "tomato price in Kolar", source="typed")
    assert r["card"]["answer"]["en"].startswith("data.gov.in is not answering just now.")
    assert "These farm videos about tomato may help." in r["say"]["en"]
    assert links(r) == ["https://www.instagram.com/reel/TestTomato1/", "https://www.instagram.com/reel/TestTomato2/"]


def test_with_no_district_the_app_asks_for_it_before_any_video(priced, session):
    r = priced.turn(session, "utterance", "tomato videos and the price please", source="typed")
    assert r["state"] == "ASK" and "videos" not in r
    answer = priced.turn(session, "utterance", "Kolar district", source="typed")
    assert answer["state"] == "ANSWER" and "1850" in answer["card"]["answer"]["en"].replace(",", "")


def test_the_weather_asked_with_the_videos_is_still_answered_after_the_video(priced, session):
    r = priced.turn(session, "utterance", "show me tomato videos and will it rain in Kolar", confidence=0.9,
                    source="mic")
    assert r["state"] == "LISTEN" and r["videos"] and r["after_video"] == "weather"
    after = priced.turn(session, "after_video")
    assert after["explain"]["route"]["rule"] == "after_video"
    assert session.after_video is None
    # Played again, a video starts no second answer.
    assert priced.turn(session, "after_video")["say"]["en"] == ""


def test_videos_alone_leave_nothing_to_answer_after_them(priced, session):
    r = priced.turn(session, "utterance", "show me tomato videos", confidence=0.9, source="mic")
    assert "after_video" not in r and session.crop == "tomato"
    assert priced.turn(session, "after_video")["state"] == "LISTEN"
    # The crop of the videos is remembered: a price asked next needs only the district.
    asked = priced.turn(session, "utterance", "what is the price in Kolar", source="typed")
    assert asked["state"] == "ANSWER" and "1850" in asked["card"]["answer"]["en"].replace(",", "")


def test_a_new_question_before_the_video_ends_takes_the_place_of_the_kept_one(priced, session):
    priced.turn(session, "utterance", "show me tomato videos and will it rain in Kolar", confidence=0.9, source="mic")
    priced.turn(session, "utterance", "what is the tomato price in Kolar", source="typed")
    assert session.after_video is None
    assert priced.turn(session, "after_video")["say"]["en"] == ""


def test_the_route_after_a_video_is_named():
    assert "after_video" in ROUTES


def _kcc(expect):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kannada_kcc_questions.json")
    with open(path, encoding="utf-8") as f:
        return [q for q in json.load(f)["questions"] if q["expect"] == expect]


@pytest.mark.parametrize("q", _kcc("weather"), ids=lambda q: q["id"])
def test_kisan_call_centre_weather_questions_said_with_a_video_request_are_kept_for_after_the_video(priced, session, q):
    """Each weather question of the Kannada set, written from a real Kisan Call Centre call, said straight after a
    request for tomato videos: the videos come first and the question is kept for after them."""
    r = priced.turn(session, "utterance", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ. " + q["kn"], confidence=0.9, source="mic")
    assert r["videos"] and r["after_video"] == "weather"
    assert priced.turn(session, "after_video")["explain"]["route"]["rule"] == "after_video"


@pytest.mark.parametrize("q", _kcc("price"), ids=lambda q: q["id"])
def test_kisan_call_centre_price_questions_said_with_a_video_request_go_to_the_price_first(priced, session, q):
    """Each price question of the Kannada set, said straight after a request for tomato videos: the price is
    answered (or asked about) first, and no video is shown before it."""
    r = priced.turn(session, "utterance", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ. " + q["kn"], source="typed")
    assert "after_video" not in r and r["explain"]["route"]["rule"] != "videos"


# ---- no checked answer for a crop question: the crop's videos are shown in its place
@pytest.mark.parametrize("text", [
    "Which fertiliser should I give my tomato?",              # a topic no service covers
    "ಟೊಮೆಟೊಗೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು?",
    "What is the tomato price in Kolar today?",              # no price report for tomato anywhere
])
def test_a_crop_question_with_no_checked_answer_shows_the_crops_videos(ask, text):
    r = ask(text, typed=True)
    assert r["helpline"]
    assert links(r) == ["https://www.instagram.com/reel/TestTomato1/", "https://www.instagram.com/reel/TestTomato2/"]
    assert r["say"]["en"].count("These farm videos about tomato may help.") == 1
    assert "shown instead" in r["explain"]["outcome"]


def test_no_checked_answer_and_no_video_for_the_crop_leaves_the_helpline_alone(ask):
    r = ask("Which fertiliser should I give my cotton?", typed=True)
    assert r["helpline"] and "videos" not in r
    assert "may help" not in r["say"]["en"]


def test_an_answered_price_shows_no_videos(priced, session):
    r = priced.turn(session, "utterance", "What is the tomato price in Kolar today?", source="typed")
    assert r["state"] == "ANSWER" and "1850" in r["say"]["en"] and "videos" not in r


def test_a_topic_question_uses_the_crop_the_conversation_remembers(ask):
    ask("show me tomato videos")
    r = ask("Which fertiliser should I use?", typed=True)
    assert links(r)[:1] == ["https://www.instagram.com/reel/TestTomato1/"]


def test_the_video_stays_muted_while_the_translated_voice_is_on():
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert "setVolume" not in page                        # no "whisper": the video's own sound is off, not low
    assert "player.mute()" in page and "player.unMute()" in page


def test_the_video_loads_before_the_voice_starts_and_the_voice_waits_while_it_loads():
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert "getVideoLoadedFraction" in page and 't("videos_getting_ready")' in page   # held at the start until loaded
    assert "YTS.BUFFERING" in page and "synth.pause()" in page and "synth.resume()" in page
    assert "function measured(" in page                   # the phone's real reading speed sets each line's pace


def test_the_getting_ready_note_is_in_every_language():
    from krishi_voice.strings import UI
    from krishi_voice.languages import CODES
    assert all(UI["videos_getting_ready"].get(code) for code in CODES)


def test_youtube_says_why_it_refused_without_the_key(monkeypatch):
    import io
    import urllib.error
    from krishi_voice import youtube
    body = b'{"error": {"code": 400, "message": "API key not valid. Please pass a valid API key.", ' \
           b'"errors": [{"reason": "badRequest"}], "details": [{"reason": "API_KEY_INVALID"}]}}'

    def refuse(url, timeout=None):
        raise urllib.error.HTTPError(url, 400, "Bad Request", {}, io.BytesIO(body))
    monkeypatch.setattr(youtube.urllib.request, "urlopen", refuse)
    finder = youtube.Finder("SECRET-test-key")
    assert finder.find("tomato", "en") == []
    assert "API key not valid" in finder.last_error and "400" in finder.last_error
    assert "SECRET-test-key" not in finder.last_error


def test_the_video_starts_when_youtube_will_load_no_more_while_held():
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert "BUFFER_LEAST" in page and "still >= 1500" in page


def test_a_video_reply_goes_straight_to_the_answer_with_nothing_read_first():
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert "toTheVideo(reply)" in page and "startAnswer();" in page and "function playAnswer(" in page
    assert "onReady:" in page                             # the video starts as soon as its player is there


def _shipped(weather, price_file):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "videos.json")
    clock = lambda: NOW
    return Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                    videos=Shelf.from_file(path))


def test_parts_are_read_in_time_order_and_wrong_ones_are_named():
    from krishi_voice.videos import clock, video_parts
    shelf = Shelf.from_data({"videos": [dict(CHECK, link="https://www.youtube.com/watch?v=AbCdEfGhIj1",
                                             crops=["tomato"], parts=[
        {"from": "2:00", "to": "2:30", "about": ["spacing"]},
        {"from": "0:10", "to": 40, "about": ["water", "  "]},
        {"from": "2:20", "to": "2:50"},                       # overlaps the one before
        {"from": "3:00", "to": "2:59"},                       # ends before it starts
        {"to": "4:00"}])]})
    v = shelf.videos[0]
    assert v.parts == [{"from": 10, "to": 40, "about": ["water"]}, {"from": 120, "to": 150, "about": ["spacing"]}]
    assert sum("so it is left out" in line and "part" in line for line in shelf.skipped) == 3
    assert clock("1:05") == 65 and clock(7) == 7 and clock("1:5") is None and clock(True) is None
    assert video_parts(None) == ([], [])


def test_only_the_parts_that_answer_the_question_are_played():
    shelf = Shelf.from_data({"videos": [dict(CHECK, link="https://www.youtube.com/watch?v=AbCdEfGhIj1",
                                             crops=["tomato"], parts=[
        {"from": "0:05", "to": "0:50", "about": ["water", "ನೀರು"]},
        {"from": "1:30", "to": "3:00", "about": ["fertiliser", "ಗೊಬ್ಬರ"]}]),
        dict(CHECK, link="https://www.youtube.com/watch?v=AbCdEfGhIj2", crops=["tomato"])]})
    parts, whole = shelf.videos
    assert parts.answer("tomato fertiliser") == [{"from": 90, "to": 180}]
    assert parts.answer("ಟೊಮೆಟೊ ಗೊಬ್ಬರ ಯಾವುದು") == [{"from": 90, "to": 180}]
    # Names none of the parts: all of them, so the greeting and the requests between them are still left out.
    assert parts.answer("how do I grow tomato") == [{"from": 5, "to": 50}, {"from": 90, "to": 180}]
    assert parts.view("tomato water")["play"] == [{"from": 5, "to": 50}]
    assert whole.answer("tomato water") is None and whole.view("tomato water")["play"] is None


def test_the_red_banana_video_skips_its_greeting_and_subscribe_request(weather, price_file, session):
    d = _shipped(weather, price_file)
    r = d.turn(session, "utterance", "How do I grow red banana?", confidence=0.9, source="mic")
    play = r["videos"][0]["play"]
    assert play[0]["from"] > 0                            # not the "hello viewers" at 0:00
    assert not any(p["from"] <= 90 < p["to"] for p in play)   # the request to subscribe, at 1:10 to 1:55
    assert play[-1]["to"] < 540                           # not the thanks at the end


@pytest.mark.parametrize("text, minute", [("red banana fertiliser", 3), ("செவ்வாழை உரம் வீடியோ", 3),
                                          ("red banana video for spacing", 1), ("ಕೆಂಪು ಬಾಳೆ ಖರ್ಚು ಎಷ್ಟು ವಿಡಿಯೋ", 6)])
def test_a_red_banana_question_plays_just_its_answer(weather, price_file, session, text, minute):
    d = _shipped(weather, price_file)
    r = d.turn(session, "utterance", text, confidence=0.9, source="mic")
    play = r["videos"][0]["play"]
    assert 1 <= len(play) <= 2 and any(p["from"] // 60 == minute for p in play)


def test_the_page_plays_only_the_parts_and_stops_after_the_last():
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert "play.parts = v.play" in page and "function keepToParts(" in page and "function partsDone(" in page
    assert "button.parts[0].from" in page and "function newAnswer(" in page   # starts at the answer, also for a new question


def test_a_question_that_names_a_topic_searches_youtube_for_that_topic():
    from krishi_voice.router import find_topic
    from krishi_voice.youtube import Finder
    assert find_topic("நெல் வயலுக்கு உரமிடுவது எப்படி?") == "fertilizer"
    get = FakeYouTube()
    finder = Finder("test-key", get=get, clock=lambda: 1_800_000_000)
    finder.find("tomato", "kn", topic="fertilizer")
    assert get.calls[0][1]["q"] == "ಟೊಮೆಟೊ ಗೊಬ್ಬರ ನಿರ್ವಹಣೆ"
    calls = len(get.calls)
    finder.find("tomato", "kn")                       # a plain question is a different search, kept apart
    assert len(get.calls) > calls and get.calls[calls][1]["q"] == "ಟೊಮೆಟೊ ಕೃಷಿ"
    assert finder.query("paddy", "ta", "fertilizer") == "நெல் உர மேலாண்மை"
    assert finder.query("paddy", "ta", "schemes") == "நெல் சாகுபடி"   # no search words for it: the plain search


def test_short_clips_found_on_youtube_are_left_out():
    from krishi_voice.youtube import Finder, _seconds
    assert _seconds("PT9M31S") == 571 and _seconds("PT45S") == 45 and _seconds("") is None
    get = FakeYouTube()

    def with_lengths(path, params):
        out = get(path, params)
        if path == "videos":
            for item in out["items"]:
                item["contentDetails"] = {"duration": "PT50S" if item["id"] == "GoodVideo01" else "PT8M"}
        return out
    found = Finder("test-key", get=with_lengths, clock=lambda: 1_800_000_000).find("tomato", "kn")
    assert [v.link for v in found] == ["https://www.youtube.com/watch?v=GoodVideo02"]


class PaddyYouTube(FakeYouTube):
    """Three paddy videos in the order YouTube gave them for the Tamil fertilizer question on 11 December: a rice
    variety first, the fertilizer video second, direct sowing third."""

    def __call__(self, path, params):
        self.calls.append((path, dict(params)))
        if path == "search":
            return {"items": [{"id": {"videoId": vid}} for vid in ("Kavuni00001", "Uram0000001", "Vithaippu01")]}
        if path == "videos":
            def video(vid, title, description=""):
                return {"id": vid, "snippet": {"title": title, "channelTitle": "Uzhavan " + vid,
                                               "description": description, "tags": [], "liveBroadcastContent": "none"},
                        "statistics": {"viewCount": "9000", "likeCount": "400", "commentCount": "30"},
                        "status": {"embeddable": True}, "contentDetails": {"duration": "PT8M"}}
            return {"items": [video("Kavuni00001", "கருப்பு கவுனி அரிசி சாகுபடி", "நெல் ரகம்"),
                              video("Uram0000001", "நெல் நடவு முதல் அறுவடை வரை உரம் மேலாண்மை ADT-37"),
                              video("Vithaippu01", "மானாவாரி நேரடி நெல் விதைப்பு")]}
        if path == "commentThreads":
            return {"items": [{"snippet": {"topLevelComment": {"snippet": {"textDisplay": t}}}}
                              for t in ("நன்றி", "பயனுள்ள தகவல்")]}
        raise AssertionError(path)


def test_found_videos_are_reranked_so_the_one_that_answers_the_question_comes_first():
    from krishi_voice.rerank import rerank
    from krishi_voice.youtube import Finder
    question = "நெல் வயலுக்கு உரமிடுவது எப்படி?"
    found = Finder("test-key", get=PaddyYouTube(), clock=lambda: 1_800_000_000).find("paddy", "ta", topic="fertilizer")
    assert [v.link[-11:] for v in found] == ["Kavuni00001", "Uram0000001", "Vithaippu01"]   # YouTube's order
    ranked = rerank(found, question, topic="fertilizer", crop="paddy")
    assert ranked[0][0].link.endswith("Uram0000001")
    assert ranked[0][1]["topic"] == 1 and ranked[1][1]["topic"] == 0
    # The session term: after a question about sowing, a sowing video gains on an unrelated one.
    plain = rerank(found, "நெல் சாகுபடி", crop="paddy")
    after = rerank(found, "நெல் சாகுபடி", crop="paddy", earlier=["மானாவாரி நேரடி விதைப்பு எப்படி?"])
    gain = {v.link[-11:]: s["total"] for v, s in after}
    before = {v.link[-11:]: s["total"] for v, s in plain}
    assert gain["Vithaippu01"] - before["Vithaippu01"] > gain["Kavuni00001"] - before["Kavuni00001"]


def test_the_paddy_fertilizer_question_shows_the_fertilizer_video_first(weather, price_file, session):
    from krishi_voice.youtube import Finder
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 finder=Finder("test-key", get=PaddyYouTube(), clock=lambda: 1_800_000_000))
    r = d.turn(session, "utterance", "நெல் வயலுக்கு உரமிடுவது எப்படி?", confidence=0.9, source="typed")
    assert r.get("videos"), r["explain"]["steps"]
    assert r["videos"][0]["link"].endswith("Uram0000001")
    assert any("reranked" in step for step in r["explain"]["steps"])


def test_every_plant_has_a_name_in_each_language_and_names_do_not_clash():
    from krishi_voice import catalogue as cat
    from krishi_voice.plants import MORE, PLANTS, find_plants
    assert len(PLANTS) >= 150 and set(cat.CROPS) <= set(PLANTS)
    for key, plant in PLANTS.items():
        for lang in ("en", "kn", "hi", "ta", "te", "ml", "mr"):
            assert plant.get(lang), (key, lang)
    for key, plant in MORE.items():                 # each new plant is found by its own names, as the only plant
        for said in [plant["en"], plant["kn"], plant["hi"], plant["ta"], plant["te"], plant["ml"]]:
            assert find_plants(said) == [key], (key, said, find_plants(said))
    assert find_plants("ಕಳೆದ ವರ್ಷ ಕಿವಿ ನೋವು ಇತ್ತು") == []     # "kiwi" in Kannada is said with ಹಣ್ಣು (fruit)
    assert find_plants("what is the date today") == []


def test_a_farmers_doubt_picks_the_youtube_search_topic():
    from krishi_voice.router import find_video_topic
    from krishi_voice.youtube import Finder, TOPIC_SEARCH
    cases = {"how to increase onion yield": "yield", "मक्का की उपज कैसे बढ़ाएं": "yield",
             "ಟೊಮೆಟೊ ಬೆಳೆಗೆ ಕೀಟ ಬಂದಿದೆ": "pests", "how to control weeds in groundnut": "weeds",
             "நெல் வயலுக்கு உரமிடுவது எப்படி?": "fertilizer", "வாழை அறுவடை எப்போது": "harvest",
             "how much profit in tomato farming": "cost", "paddy crop loan": "money",
             "ಕಳೆದ ವರ್ಷ ರಾಗಿ ಬೆಳೆದೆ": None, "How do I grow cotton?": None}
    for said, topic in cases.items():
        assert find_video_topic(said) == topic, said
    for topic, forms in TOPIC_SEARCH.items():
        assert set(forms) == {"en", "kn", "hi", "ta", "te", "ml", "mr"}, topic
    assert Finder("k").query("onion", "hi", "yield") == "प्याज़ उत्पादन कैसे बढ़ाएं"


def test_a_crop_outside_the_55_gets_youtube_videos(weather, price_file, session):
    from krishi_voice.youtube import Finder
    clock = lambda: NOW
    get = PaddyYouTube()
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 finder=Finder("test-key", get=get, clock=lambda: 1_800_000_000))
    r = d.turn(session, "utterance", "gerbera cultivation", confidence=0.9, source="typed")
    assert r["explain"]["route"]["rule"] == "videos" and len(r["videos"]) == 3
    assert get.calls[0][1]["q"] == "gerbera farming" and "gerbera" in r["say"]["en"]
    assert r["videos"][0]["crops"] == ["gerbera"]


# ---- the app is for India: scheme, loan, insurance, cost and price videos from other countries are left out
class WorldYouTube(FakeYouTube):
    """Two tomato videos found: one from Kenya, one from Karnataka."""

    def __call__(self, path, params):
        self.calls.append((path, dict(params)))
        if path == "search":
            return {"items": [{"id": {"videoId": vid}} for vid in ("Kenya000001", "Kolar000001")]}
        if path == "videos":
            def video(vid, title, description):
                return {"id": vid, "snippet": {"title": title, "channelTitle": "Farm " + vid,
                                               "description": description, "tags": [], "liveBroadcastContent": "none"},
                        "statistics": {"viewCount": "9000", "likeCount": "400", "commentCount": "30"},
                        "status": {"embeddable": True}, "contentDetails": {"duration": "PT8M"}}
            return {"items": [video("Kenya000001", "Tomato farming in Kenya", "Cost and profit per acre in shillings"),
                              video("Kolar000001", "Tomato farming in Kolar", "Cost and profit per acre in rupees")]}
        if path == "commentThreads":
            return {"items": [{"snippet": {"topLevelComment": {"snippet": {"textDisplay": "useful, thanks"}}}}]}
        raise AssertionError(path)


@pytest.mark.parametrize("topic", ["cost", "money", "relief"])
def test_videos_on_costs_schemes_and_insurance_from_other_countries_are_left_out(topic):
    from krishi_voice.youtube import Finder
    finder = Finder("test-key", get=WorldYouTube(), clock=lambda: 1_800_000_000)
    assert [v.link[-11:] for v in finder.find("tomato", "en", want=6, topic=topic)] == ["Kolar000001"]


@pytest.mark.parametrize("topic", ["pests", "weeds", "yield", "fertilizer", None])
def test_videos_on_growing_and_protecting_a_crop_may_come_from_any_country(topic):
    from krishi_voice.youtube import Finder
    finder = Finder("test-key", get=WorldYouTube(), clock=lambda: 1_800_000_000)
    assert [v.link[-11:] for v in finder.find("tomato", "en", want=6, topic=topic)] == ["Kenya000001", "Kolar000001"]


def test_a_price_question_with_no_report_shows_no_video_from_another_country(weather, price_file, session):
    from krishi_voice.youtube import Finder
    clock = lambda: NOW
    d = Dialogue(Forecasts(fetch=weather, clock=clock), PriceBook(str(price_file)), clock=clock,
                 finder=Finder("test-key", get=WorldYouTube(), clock=lambda: 1_800_000_000))
    r = d.turn(session, "utterance", "What is the tomato price in Kolar today?", source="typed")
    assert [v["link"][-11:] for v in r["videos"]] == ["Kolar000001"]


@pytest.mark.parametrize("text, foreign", [
    ("Crop insurance in the USA explained", True), ("USDA farm loan", True), ("Profit $2000 per acre", True),
    ("पाकिस्तान में गेहूं की खेती", True), ("PM Fasal Bima Yojana claim", False), ("ಬೆಳೆ ವಿಮೆ ಕರ್ನಾಟಕ", False),
    ("Tomato in Kolar, rupees per acre", False),
])
def test_another_country_is_told_from_india(text, foreign):
    from krishi_voice.youtube import abroad
    assert abroad(text) is foreign


def test_the_voice_reads_at_normal_speed_in_a_womans_voice():
    """The owner's choice (11 Dec): a woman's voice, always at 1x, also when a translated line is long."""
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert "Math.min(1.6" not in page and page.count("var rate = 1;") == 2
    for name in ("Soumya", "Vani", "Lekha", "Veena", "Geeta", "Shruti", "Sobhini", "Aarohi"):
        assert name in page
    assert "best(indian.filter(isWoman)) || best(fits.filter(isWoman))" in page
    assert "langOf(v) === lang + \"-in\"" in page


def test_marathi_is_read_by_a_hindi_womans_voice_where_the_device_has_no_marathi_voice():
    """Apple devices have no Marathi voice. Marathi is written in Devanagari like Hindi, so a Hindi voice reads the
    Marathi words, in place of the English answer (the owner's ask, 11 Dec)."""
    page = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "app.js"),
                encoding="utf-8").read()
    assert 'var SAME_SCRIPT = { mr: "hi" };' in page
    assert "var voice = readerFor(lang, voices);" in page and "speech = voice.lang;" in page
