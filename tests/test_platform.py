"""The voice service router: one voice engine, many customers (krishi_voice/platform.py and customers/)."""
import copy
import datetime as dt
import json
import os
import string
import threading

import pytest

from krishi_voice.languages import CODES
from krishi_voice.platform import (CUSTOM, ConfigError, Router, check, customer_from_config, decide, load_customers,
                                   rank)
from krishi_voice.server import App, make_server
from krishi_voice.weather import IST
from test_server import get, post
from test_strings import SCRIPT, has

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOMERS = load_customers(os.path.join(ROOT, "customers"))
WHEN = dt.datetime(2026, 12, 13, 10, 30, tzinfo=IST)
GENDERED = ("ऊँगा", "ऊँगी", "ऊंगा", "ऊंगी", "ता हूँ", "ती हूँ", "ता हूं", "ती हूं", "रहा हूँ", "रही हूँ", "रहा हूं", "रही हूं")


FIRST_FOUR = {"kn", "hi", "ta", "en"}


def lines_of(raw):
    """Every line of a config written in the first four languages, with where it is. The demo customers were written
    before Telugu and Malayalam were added; a line without them falls back to English (platform._line)."""
    found = []

    def walk(value, where):
        if isinstance(value, dict):
            if set(value) >= FIRST_FOUR and set(value) <= set(CODES) and all(isinstance(v, str) for v in value.values()):
                found.append((where, value))
                return
            for key, item in value.items():
                walk(item, "%s.%s" % (where, key))
        elif isinstance(value, list):
            for i, item in enumerate(value):
                walk(item, "%s[%d]" % (where, i))
    walk(raw, raw.get("id", "config"))
    return found


def blanks(text):
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


class Caller:
    """One caller talking to one customer, with the conversation state going back and forth as JSON, the way the
    page carries it."""

    def __init__(self, customer, session="abc123def456"):
        self.customer, self.router, self.keep, self.n, self.session = customer, Router(lambda: WHEN), None, 0, session

    def __call__(self, kind="utterance", text="", source="mic", choice="", confidence=None, keep=None):
        self.n += 1
        state = json.loads(json.dumps(self.keep)) if keep is None else keep
        reply = self.router.turn(self.customer, state, kind, text=text, source=source, choice=choice,
                                 confidence=confidence, session_id=self.session, turn_no=self.n)
        self.keep = reply["keep"]
        json.dumps(reply, ensure_ascii=False)                # every reply goes to the page as JSON
        return reply

    def typed(self, text):
        return self(text=text, source="typed")


# ------------------------------------------------------------------------------------------ the demo customers
def test_the_demo_customers_load_in_the_order_of_the_plan():
    assert list(CUSTOMERS) == ["chiguru", "mungaru", "hanate", "tejas", "shefa"]
    for customer in CUSTOMERS.values():
        assert customer.made_up and customer.origin == "customers/%s.json" % customer.id
        assert customer.services and customer.articles and customer.flows and len(customer.tries) >= 5


@pytest.mark.parametrize("cid", sorted(CUSTOMERS))
def test_every_line_of_a_demo_customer_is_in_its_own_script_with_the_same_blanks(cid):
    raw = CUSTOMERS[cid].raw
    lines = lines_of(raw)
    assert len(lines) > 40
    for where, line in lines:
        for lang, block in SCRIPT.items():
            if lang not in line:
                continue
            assert has(line[lang], block), (where, lang)
            for other, other_block in SCRIPT.items():
                assert other_block == block or not has(line[lang], other_block), (where, lang, other)
        assert not any(has(line["en"], block) for block in SCRIPT.values()), where
        for lang in line:
            assert blanks(line[lang]) == blanks(line["en"]), (where, lang)
        assert not any(ending in line["hi"] for ending in GENDERED), where


@pytest.mark.parametrize("cid,n,lang", [(cid, n, lang) for cid in sorted(CUSTOMERS)
                                         for n in range(len(CUSTOMERS[cid].tries)) for lang in CODES])
def test_every_test_question_goes_where_it_should_in_every_language(cid, n, lang):
    customer = CUSTOMERS[cid]
    item = customer.tries[n]
    how, rows = decide(rank(customer, item[lang]))
    assert how == "clear" and rows[0].target.ref == item["goes_to"], (item[lang], how, [r.target.ref for r in rows])


def test_the_setup_page_check_passes_every_demo_customer_as_it_is():
    for customer in CUSTOMERS.values():
        out = check(copy.deepcopy(customer.raw))
        assert out["ok"] and all(t["ok"] for t in out["tries"]), out["warnings"]


# ------------------------------------------------------------------------------------------ one conversation
def test_a_spoken_question_is_said_back_and_answered_only_after_a_yes():
    call = Caller(CUSTOMERS["chiguru"])
    greet = call("start")
    assert greet["state"] == "GREET" and greet["say"]["en"].startswith("Namaskara. This is the Chiguru Crop Care")
    back = call(text="My cotton leaves are curling")
    assert back["state"] == "CONFIRM" and back["card"] is None
    assert back["say"]["en"] == "I understood this: the leaves of your cotton are curling. Is that right? Say yes or no."
    assert back["say"]["kn"].startswith("ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನಿಮ್ಮ ಹತ್ತಿಯ ಎಲೆಗಳು ಮುದುಡುತ್ತಿವೆ.")
    assert back["explain"]["waiting_for"] == "a yes or a no (did the app understand the question)"
    answer = call(text="ಹೌದು")
    card = answer["card"]
    assert answer["state"] == "ANSWER" and answer["waits"] and card["service"]["en"] == "Agronomist: pests and diseases"
    assert card["trace"]["found"][0]["name"]["en"] == "Leaf curl in cotton"
    assert card["trace"]["words"] == ["curling", "cotton", "leaves"]
    assert card["source"]["en"] == "Source: Chiguru Crop Care knowledge base: Leaf curl in cotton, 13 December 2026, 10:30 IST"
    assert answer["message"]["en"] == "Shall I book a field visit by our agronomist? Say yes or no."
    assert answer["heard"] == "My cotton leaves are curling"          # the card shows the question, not the yes
    assert answer["explain"]["route"]["rule"] == "yes" and answer["explain"]["source"]["kind"] == "kb"


def test_a_typed_question_is_answered_at_once():
    call = Caller(CUSTOMERS["mungaru"])
    call("start")
    reply = call.typed("What is today's ragi price?")
    assert reply["state"] == "ANSWER" and reply["card"]["service"]["en"] == "Today's buying price"
    assert reply["explain"]["route"]["rule"] == "clear" and not reply["waits"]
    assert reply["say"]["en"].endswith("Do you have another question?")


def test_a_request_is_taken_by_voice_said_back_and_numbered_only_after_a_yes():
    call = Caller(CUSTOMERS["chiguru"])
    call(text="My cotton leaves are curling")
    call(text="yes")
    assert call(text="yes please")["say"]["en"] == "Which village is the field in?"
    crop = call(text="Oorukere.")
    assert crop["say"]["en"] == "Which crop is it?"
    assert [x["en"] for x in crop["remembered"]] == ["Field visit request", "Village: Oorukere"]
    back = call(text="ಹತ್ತಿ")
    assert back["state"] == "CONFIRM"
    assert back["say"]["en"] == "I will book a field visit to Oorukere, for ಹತ್ತಿ. Shall I send it? Say yes or no."
    done = call(text="yes")
    card = done["card"]
    assert card["service"]["en"] == "Field visit request" and card["request"]["values"] == {"village": "Oorukere",
                                                                                           "crop": "ಹತ್ತಿ"}
    ref = card["request"]["ref"]
    assert ref.startswith("CCC-") and len(ref) == 8 and ref in card["answer"]["en"] and ref in card["answer"]["ta"]
    assert done["explain"]["source"]["kind"] == "request" and done["keep"]["pending"] is None
    assert done["keep"]["requests"] == 1 and "sent nowhere" in card["source"]["en"]
    assert [e["fact"] for e in done["explain"]["evidence"]] == ["Village", "Crop"]
    again = Caller(CUSTOMERS["chiguru"])
    for text in ("My cotton leaves are curling", "yes", "yes", "Oorukere", "ಹತ್ತಿ", "yes"):
        last = again(text=text)
    assert last["card"]["request"]["ref"] == ref                 # the same conversation and turn: the same number


def test_a_request_can_be_stopped_or_refused_and_nothing_is_sent():
    call = Caller(CUSTOMERS["hanate"])
    call.typed("I want a new loan")
    call(text="yes")
    stopped = call(text="cancel")
    assert stopped["say"]["en"].startswith("All right, nothing was sent.") and stopped["keep"]["pending"] is None
    call.typed("I want a new loan")
    call(text="haan")
    call(text="Hebbal")
    call(text="Monday")
    refused = call(text="no")
    assert refused["say"]["en"].startswith("All right, nothing was sent.") and refused["card"] is None
    call.typed("I want a new loan")
    assert call(text="no")["say"]["en"].startswith("All right.")    # the offer itself, refused


def test_a_no_to_what_was_said_back_drops_it_and_asks_again():
    call = Caller(CUSTOMERS["hanate"])
    call(text="When is my EMI due?")
    no = call(text="no, wrong")
    assert no["state"] == "LISTEN" and no["keep"]["pending"] is None
    assert no["say"]["en"] == "Thank you for telling me. Please say your question again, in other words."


def test_a_new_question_in_place_of_a_yes_is_read_as_a_new_question():
    call = Caller(CUSTOMERS["hanate"])
    call(text="When is my EMI due?")
    reply = call(text="I want a new loan")
    assert reply["state"] == "CONFIRM" and reply["say"]["en"].startswith("I understood this: you want a new loan.")


def test_two_articles_that_fit_equally_are_asked_about_and_the_reply_chooses():
    call = Caller(CUSTOMERS["chiguru"])
    tie = call.typed("The leaves are curling")
    assert tie["state"] == "ASK" and tie["say"]["en"] == "Is this about Leaf curl in cotton or Leaf curl in chilli?"
    assert [o["id"] for o in tie["options"]] == ["pick:article:cotton-leaf-curl", "pick:article:chilli-leaf-curl"]
    picked = call(text="chilli")
    assert picked["card"]["trace"]["found"][0]["name"]["en"] == "Leaf curl in chilli"
    assert picked["explain"]["route"]["rule"] == "picked"
    tapped = Caller(CUSTOMERS["chiguru"])
    tapped.typed("The leaves are curling")
    assert tapped("button", choice="pick:article:cotton-leaf-curl")["card"]["trace"]["found"][0]["name"]["en"] == \
        "Leaf curl in cotton"


def test_a_weak_hint_is_asked_about_and_nothing_at_all_is_not_guessed():
    call = Caller(CUSTOMERS["chiguru"])
    weak = call.typed("my plants look bad")
    assert weak["state"] == "CONFIRM" and weak["say"]["en"] == ("Is this about Agronomist: pests and diseases? "
                                                                "Say yes or no.")
    assert call(text="yes")["card"]["service"]["en"] == "Agronomist: pests and diseases"
    lost = Caller(CUSTOMERS["mungaru"])
    first = lost.typed("tell me a joke")
    assert first["state"] == "LISTEN" and first["say"]["en"].startswith("I can help you with: Payments to members")
    assert [o["id"] for o in first["options"]][:2] == ["service:payment", "service:price"]
    second = lost.typed("and another joke")
    assert second["state"] == "BUTTONS" and len(second["buttons"]) == 5
    tap = lost("button", choice="service:collection")
    assert tap["card"]["service"]["en"] == "Collection centres" and tap["explain"]["route"]["rule"] == "tap"


def test_silence_another_script_and_unclear_hearing():
    call = Caller(CUSTOMERS["hanate"])
    assert call("silence")["say"]["en"].startswith("Please say it once more,")
    assert call("silence")["state"] == "BUTTONS"
    other = call(text="আমার ঋণ দরকার")                                     # Bengali
    assert other["say"]["en"].startswith("I work in Kannada, Hindi, Tamil, Telugu, Malayalam, Marathi and English for now.")
    slow = call(text="When is my EMI due?", confidence=0.3)
    assert slow["say"]["en"] == "Please say it again, slowly."
    assert call(text="When is my EMI due?", confidence=0.3)["state"] == "CONFIRM"   # asked only once


def test_a_conversation_state_the_page_did_not_get_from_the_app_is_dropped():
    customer = CUSTOMERS["chiguru"]
    for keep in ({"customer": "hanate", "pending": {"type": "understood", "target": "service:emi"}},
                 {"customer": "chiguru", "pending": {"type": "understood", "target": "service:nothing"}},
                 {"customer": "chiguru", "pending": {"type": "slot", "flow": "field_visit", "at": 7, "values": {}}},
                 {"customer": "chiguru", "pending": {"type": "send", "flow": "field_visit", "values": {}}},
                 {"customer": "chiguru", "pending": {"type": "magic"}, "misses": "lots"},
                 "not even an object"):
        reply = Router(lambda: WHEN).turn(customer, keep, "utterance", text="yes", source="mic")
        assert reply["card"] is None and reply["keep"]["pending"] is None, keep


# ------------------------------------------------------------------------------------------ a config of one's own
SMALL = {"name": "Sahakari Dairy", "kind": "Dairy cooperative helpline", "language": "en",
         "services": [{"id": "pay", "name": "Milk payments", "words": "payment, money", "answer": "Every 10 days.",
                       "then": "vet"}],
         "knowledge": [{"title": "Where is the collection centre", "words": ["collection", "centre"],
                        "answer": "Next to the bus stand."}],
         "workflows": [{"id": "vet", "name": "Vet visit", "asks": ["Which village?", "Which animal?"]}],
         "try": ["My milk payment has not come", "Where is the collection centre?"]}


def test_a_small_config_in_one_language_works_with_the_same_rules():
    customer = customer_from_config(copy.deepcopy(SMALL), "the setup page", custom=True)
    assert customer.id == CUSTOM and list(customer.services) == ["pay", "general"]
    assert customer.services["general"].name["kn"] == "Sahakari Dairy ಸಹಾಯ ಕೇಂದ್ರ"
    call = Caller(customer)
    assert call("start")["say"]["en"] == "Namaskara. This is Sahakari Dairy. Tell me your problem. Say it, or type it in the box."
    kb = call.typed("where is the collection centre")
    assert kb["card"]["service"]["en"] == "Sahakari Dairy help desk" and kb["card"]["answer"]["en"] == "Next to the bus stand."
    pay = call.typed("my payment has not come")
    assert pay["message"]["en"] == "Shall I take a request for Vet visit? Say yes or no."
    assert call(text="yes")["say"]["en"] == "Which village?"
    call(text="Hosur")
    back = call(text="a cow")
    assert back["say"]["en"] == ("I will send this request: Vet visit: Which village: Hosur; Which animal: a cow. "
                                 "Shall I send it? Say yes or no.")
    assert call(text="yes")["card"]["answer"]["en"].startswith("Sent. Your request number is SD-")
    assert check(copy.deepcopy(SMALL))["ok"]


def test_a_customer_of_pasted_questions_alone_works_and_says_each_question_back_as_asked():
    raw = {"name": "Sahakari Dairy", "language": "en", "knowledge": [
        {"title": "When is the milk payment made?", "words": ["milk", "payment", "made"], "answer": "Every 10 days."},
        {"title": "Where is the collection centre?", "words": ["collection", "centre"], "answer": "By the bus stand."}]}
    customer = customer_from_config(raw, "the setup page", custom=True)
    assert list(customer.services) == ["general"] and customer.language == "en"
    call = Caller(customer)
    back = call(text="When is the milk payment made?")
    assert back["say"]["en"] == ("I understood this: you asked, when is the milk payment made. Is that right? "
                                 "Say yes or no.")
    answer = call(text="Yes.")
    assert answer["card"]["answer"]["en"] == "Every 10 days."
    assert answer["card"]["service"]["en"] == "Sahakari Dairy help desk"
    desk = call("button", choice="service:general")
    assert desk["card"]["answer"]["en"] == ("I can answer questions about: When is the milk payment made, Where is "
                                            "the collection centre.")


def test_a_config_that_cannot_be_used_says_what_is_wrong():
    def broken(**change):
        raw = copy.deepcopy(SMALL)
        raw.update(change)
        return raw
    for raw, words in ((broken(name=""), "name is missing"),
                       (broken(services=[], knowledge=[]), "at least one service"),
                       (broken(knowledge=[{"title": "T", "service": "nope", "answer": "A"}]), "not one of the services"),
                       (broken(workflows=[{"id": "vet", "name": "V", "asks": ["A?"], "done": "Done {when}"}]),
                        "{when} is not one of its questions"),
                       (broken(services=[{"name": "S", "answer": "A", "then": "nothing"}]), "not one of the workflows"),
                       (broken(services=[{"name": "S", "answer": "A", "words": ["x" * 50]}]), "longer than 40"),
                       (broken(services=[{"name": "S", "answer": "A" * 1600}]), "longer than 1500"),
                       (broken(knowledge=[{"title": "T" + str(i), "words": ["w"], "answer": "a" * 1400}
                                          for i in range(60)]), "KB"),
                       (broken(**{"try": [{"say": "hello", "goes_to": "service:nothing"}]}), "is not a service")):
        out = check(raw)
        assert not out["ok"] and words in out["error"], (out["error"], words)
        with pytest.raises(ConfigError):
            customer_from_config(raw, "the setup page", custom=True)


def test_the_check_names_what_to_look_at():
    raw = copy.deepcopy(SMALL)
    raw["services"].append({"name": "Feed prices", "words": "price, money", "answer": "1,250 rupees a bag."})
    raw["try"] = [{"say": "money", "goes_to": "service:pay"}]
    out = check(raw)
    assert out["ok"] and out["tries"][0]["how"] == "tie" and not out["tries"][0]["ok"]
    assert any('The word "money" points to "Milk payments" and "Feed prices"' in w for w in out["warnings"])


def test_a_word_is_matched_the_way_its_script_builds_words():
    raw = {"name": "T", "services": [
        {"id": "loan", "name": "Loans", "words": ["ಸಾಲ", "कर्ज़", "கடன", "can't pay"], "answer": "A"},
        {"id": "other", "name": "Other", "words": ["zzz"], "answer": "B"}]}
    customer = customer_from_config(raw, "a test", custom=True)
    for sentence in ("ನನಗೆ ಸಾಲದ ಬಗ್ಗೆ ಹೇಳಿ", "मुझे कर्ज चाहिए", "எனக்குக் கடனை எப்படி", "I can't pay this month"):
        how, rows = decide(rank(customer, sentence))
        assert how == "clear" and rows[0].target.id == "loan", sentence
    for sentence in ("ಮಸಾಲೆ ದೋಸೆ ಬೇಕು", "I can pay"):      # inside another word; "can pay" is not "can't pay"
        assert decide(rank(customer, sentence))[0] == "none", sentence


# ------------------------------------------------------------------------------------------ over HTTP
@pytest.fixture
def base(dialogue):
    server = make_server("127.0.0.1", 0, App(dialogue))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % server.server_address[1]
    server.shutdown()
    server.server_close()


def test_the_page_lists_the_customers_and_the_setup_page_loads(base):
    ui = json.loads(get(base + "/api/ui")[2])
    assert [c["id"] for c in ui["customers"]] == ["krishi", "chiguru", "mungaru", "hanate", "tejas", "shefa"]
    assert ui["customers"][0]["name"]["en"] == "Krishi Voice" and ui["customers"][1]["made_up"] is True
    assert ui["ui"]["pf_engine"]["en"] == "One voice engine, many customers"
    status, kind, page = get(base + "/setup")
    assert status == 200 and kind.startswith("text/html") and 'id="setup"' in page and "Talk to it by voice" in page
    assert get(base + "/static/setup.js")[0] == 200
    status, _, body = get(base + "/api/customer?id=chiguru")
    assert status == 200 and json.loads(body)["id"] == "chiguru"
    assert get(base + "/api/customer?id=../server")[0] == 404


def test_a_conversation_with_a_customer_over_http_keeps_its_session_log_and_analysis(base):
    status, first = post(base + "/api/route", {"customer": "chiguru", "kind": "start"})
    assert status == 200 and first["state"] == "GREET" and first["session_id"]
    sid, keep = first["session_id"], first["keep"]
    status, back = post(base + "/api/route", {"customer": "chiguru", "kind": "utterance", "source": "mic",
                                              "heard_by": "dictation", "text": "My cotton leaves are curling",
                                              "session_id": sid, "keep": keep})
    assert status == 200 and back["state"] == "CONFIRM"
    assert back["explain"]["heard_by"].startswith("a voice keyboard typing into the box (Wispr Flow")
    status, answer = post(base + "/api/route", {"customer": "chiguru", "kind": "utterance", "source": "mic",
                                                "heard_by": "dictation", "text": "yes", "session_id": sid,
                                                "keep": back["keep"]})
    assert answer["card"]["service"]["en"] == "Agronomist: pests and diseases"
    log = get(base + "/log?session=" + sid)[2]
    assert "Chiguru Crop Care: said back: article:cotton-leaf-curl" in log
    seen = json.loads(get(base + "/api/analysis?session=" + sid)[2])
    assert seen["summary"]["answered"] == 1 and seen["summary"]["answered_by_kind"]["kb"] == 1
    assert seen["summary"]["came"]["dictation"] == 2


def test_the_setup_page_customer_travels_with_each_turn_and_is_checked(base):
    status, reply = post(base + "/api/route", {"customer": "custom", "config": SMALL, "kind": "utterance",
                                               "source": "typed", "text": "where is the collection centre"})
    assert status == 200 and reply["card"]["answer"]["en"] == "Next to the bus stand."
    assert reply["customer"]["name"]["en"] == "Sahakari Dairy"
    status, out = post(base + "/api/customer/check", {"config": SMALL})
    assert status == 200 and out["ok"] and out["summary"]["name"]["en"] == "Sahakari Dairy"
    assert post(base + "/api/route", {"customer": "custom", "kind": "start"})[0] == 400
    status, refused = post(base + "/api/route", {"customer": "custom", "kind": "start", "config": {"name": ""}})
    assert status == 400 and refused["error"] == "name is missing"
    assert post(base + "/api/route", {"customer": "nobody", "kind": "start"})[0] == 400
    assert post(base + "/api/route", {"customer": "chiguru", "kind": "dance"})[0] == 400
    big = copy.deepcopy(SMALL)
    big["knowledge"] = [{"title": "Q%d" % i, "words": ["w%d" % i], "answer": "a" * 400} for i in range(40)]
    assert post(base + "/api/route", {"customer": "custom", "config": big, "kind": "start"})[0] == 200
    huge = copy.deepcopy(SMALL)
    huge["knowledge"] = [{"title": "Q%d" % i, "words": ["w"], "answer": "a" * 1400} for i in range(70)]
    assert post(base + "/api/route", {"customer": "custom", "config": huge, "kind": "start"})[0] == 413
    assert post(base + "/api/turn", {"kind": "start", "padding": "x" * 9000})[0] == 413   # Krishi Voice: as before
