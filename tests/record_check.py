"""What does handing the conversation record on change? A scripted check, with numbers.

    python tests/record_check.py

The same 40 short conversations (ten kinds, in four languages) are played twice through the real
dialogue code:

  record on    the district, the crop and the last service answered are handed on from turn to
               turn, each with the turn it came from (this is how the app runs)
  record off   every new question is read on its own (the judge-mode switch "Read each sentence
               on its own"); a reply to a question the app has just asked still counts

Each conversation ends with one question that is measured. A patient farmer is played: whatever the
app asks (which district, which crop, is it about X, which of two), the right button is tapped. The
check counts how many questions the app had to ask before it answered, whether the farmer had to
start the question again, and whether any answer was for the wrong service, district or crop.

What this does not show: the sentences are the app's own example sentences and the names of
districts and crops, typed, not speech from farmers. The price rows are made-up test rows. How often
real conversations contain follow-ups like these is not known.
"""
import datetime as dt
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from krishi_voice import catalogue as cat                      # noqa: E402
from krishi_voice.dialogue import Dialogue, Sessions           # noqa: E402
from krishi_voice.examples import TRY                          # noqa: E402
from krishi_voice.prices import PriceBook                      # noqa: E402
from krishi_voice.router import understand                     # noqa: E402
from krishi_voice.weather import IST, Forecasts                # noqa: E402

LANGS = ("en", "kn", "hi", "ta")
NOW = dt.datetime(2026, 11, 27, 14, 5, tzinfo=IST)
SAY = {item["id"]: item for item in TRY}


def forecast(lat, lon):
    """A fixed seven-day forecast in the shape Open-Meteo sends, so the check needs no network."""
    days = [(NOW.date() + dt.timedelta(days=i)).isoformat() for i in range(7)]
    return {"time": days, "precipitation_sum": [0.0, 4.2, 12.0, 0.0, 0.4, 2.0, 0.0],
            "precipitation_probability_max": [10, 60, 80, 20, 30, 45, 5]}


# Made-up rows, so that the price service has something to read. They are not real prices.
TEST_PRICES = "market,crop,date,price_rs_per_quintal\n" + "".join(
    "%s,%s,2026-11-27,%d\n" % (market, crop, 1000 + 50 * i)
    for i, (market, crop) in enumerate((m, c) for m in ("Kolar", "Mandya", "Tumakuru") for c in ("tomato", "onion")))


def district(key):
    return lambda lang: cat.DISTRICTS[key][lang]


def crop(key):
    return lambda lang: cat.CROPS[key][lang]


def example(key):
    return lambda lang: SAY[key][lang]


# (name, the opening questions, the question that is measured, what a right answer is about)
KINDS = [
    ("rain, then: and tomorrow?", ["rain"], example("tomorrow"),
     {"service": "weather", "district": "tumakuru", "tomorrow": True}),
    ("rain, then only another district", ["rain"], district("mysuru"),
     {"service": "weather", "district": "mysuru"}),
    ("price, then only another crop", ["no_price"], crop("onion"),
     {"service": "price", "district": "kolar", "crop": "onion"}),
    ("price, then only another district", ["no_price"], district("mandya"),
     {"service": "price", "district": "mandya", "crop": "tomato"}),
    ("rain, another district, then: and tomorrow?", ["rain", district("mysuru")], example("tomorrow"),
     {"service": "weather", "district": "mysuru", "tomorrow": True}),
    ("price, another crop, then another district", ["no_price", crop("onion")], district("mandya"),
     {"service": "price", "district": "mandya", "crop": "onion"}),
    ("rain, then: I want to sell my tomato", ["rain"], example("weak_hint"),
     {"service": "price", "district": "tumakuru", "crop": "tomato"}),
    ("pest, then: when can I claim crop insurance?", ["pest"], example("insurance"),
     {"service": "insurance"}),
    ("pest, then: my crop is damaged", ["pest"], example("two_services"),
     {"service": "insurance"}),                               # the patient farmer means the insurance
    ("rain, then a new question about a pest", ["rain"], example("pest"),
     {"service": "pest"}),
]


def play(dialogue, lang, opening, question, want, record_on):
    """One conversation. Returns what happened at the measured question."""
    session = Sessions().get(None)

    def turn(**what):
        return dialogue.turn(session, alone=not record_on, **what)

    def settle(reply):
        """Answer whatever the app asks, as a patient farmer would. Returns (reply, questions asked)."""
        asked = 0
        while reply["state"] in ("ASK", "CONFIRM") and asked < 5:
            asked += 1
            waiting = (session.pending or {}).get("type")
            if waiting == "district":
                reply = turn(kind="button", choice="district:" + want.get("district", "tumakuru"))
            elif waiting == "crop":
                reply = turn(kind="button", choice="crop:" + want.get("crop", "tomato"))
            elif waiting == "service":
                reply = turn(kind="button", choice="service:" + want["service"])
            else:                                             # "Is this about ...?" or the check of what was understood
                reply = turn(kind="button", choice="yes")
        return reply, asked

    for step in opening:
        text = SAY[step][lang] if isinstance(step, str) else step(lang)
        settle(turn(kind="utterance", text=text, source="typed"))
    reply, asked = settle(turn(kind="utterance", text=question(lang), source="typed"))
    x = reply["explain"]
    seen = {e["fact"]: e for e in x["evidence"]}
    answered = reply["state"] == "ANSWER"
    right = answered and x["service"] == cat.SERVICES[want["service"]]["name"]["en"]
    if right and "district" in want:
        right = seen.get("District", {}).get("value") == cat.DISTRICTS[want["district"]]["en"]
    if right and "crop" in want:
        right = seen.get("Crop", {}).get("value") == cat.CROPS[want["crop"]]["en"]
    if right and want.get("tomorrow"):
        right = "Day" in seen
    # Every fact handed on from an earlier turn must name that turn, and that turn must have given it.
    handed = [e for e in x["evidence"] if e["handed_on"]]
    traced = 0
    by_turn = {entry["n"]: entry for entry in session.log}
    for item in handed:
        origin = [int(word.rstrip(".,;:")) for word in item["origin"].split() if word.rstrip(".,;:").isdigit()]
        entry = by_turn.get(origin[-1]) if origin else None
        if not entry:
            continue
        earlier = understand(entry["heard"])
        if item["fact"] == "District":
            given = (earlier.district and cat.DISTRICTS[earlier.district]["en"] == item["value"]) or \
                    entry["input"].startswith("button")
        elif item["fact"] == "Crop":
            given = (earlier.crop and cat.CROPS[earlier.crop]["en"] == item["value"]) or \
                    entry["input"].startswith("button")
        else:                                                 # the service, or what a claim is for
            given = entry["state"] == "ANSWER" and bool(entry["service"])
        traced += 1 if given else 0
    return {"answered": answered, "right": bool(right), "asked": asked, "handed": len(handed), "traced": traced,
            "claim_for_damage": "What the claim is for" in seen}


def run():
    """Play every conversation both ways. Returns {"on": {...}, "off": {...}, "kinds": [...]}."""
    folder = tempfile.mkdtemp()
    price_file = os.path.join(folder, "prices.csv")
    with open(price_file, "w", encoding="utf-8") as f:
        f.write(TEST_PRICES)
    clock = lambda: NOW                                        # noqa: E731
    dialogue = Dialogue(Forecasts(fetch=forecast, clock=clock), PriceBook(price_file), clock=clock)
    out = {"kinds": []}
    for mode, record_on in (("on", True), ("off", False)):
        total = {"conversations": 0, "at_once": 0, "after_1": 0, "after_2": 0, "start_again": 0, "wrong": 0,
                 "handed": 0, "traced": 0, "claim_for_damage": 0}
        for index, (name, opening, question, want) in enumerate(KINDS):
            row = {"at_once": 0, "after_1": 0, "after_2": 0, "start_again": 0, "wrong": 0}
            for lang in LANGS:
                got = play(dialogue, lang, opening, question, want, record_on)
                if got["answered"] and not got["right"]:
                    key = "wrong"
                elif not got["answered"]:
                    key = "start_again"
                else:
                    key = ("at_once", "after_1", "after_2")[min(got["asked"], 2)]
                row[key] += 1
                total[key] += 1
                total["conversations"] += 1
                total["handed"] += got["handed"]
                total["traced"] += got["traced"]
                total["claim_for_damage"] += 1 if got["claim_for_damage"] else 0
            if mode == "on":
                out["kinds"].append({"name": name, "on": row})
            else:
                out["kinds"][index]["off"] = row
        out[mode] = total
    return out


def words(row):
    parts = []
    for key, label in (("at_once", "at once"), ("after_1", "after 1 question"), ("after_2", "after 2 questions"),
                       ("start_again", "start again"), ("wrong", "wrong")):
        if row[key]:
            parts.append("%d %s" % (row[key], label))
    return ", ".join(parts)


def main():
    result = run()
    on, off = result["on"], result["off"]
    print("%d conversations: %d kinds, each in English, Kannada, Hindi and Tamil.\n" % (on["conversations"], len(KINDS)))
    print("| What happened at the measured question | Record handed on | Each sentence on its own |")
    print("|---|---|---|")
    for key, label in (("at_once", "Answered at once"), ("after_1", "Answered after the app asked 1 question"),
                       ("after_2", "Answered after the app asked 2 questions"),
                       ("start_again", "Not answered: the farmer has to say the whole question again"),
                       ("wrong", "Answered for the wrong service, district or crop")):
        print("| %s | %d | %d |" % (label, on[key], off[key]))
    print("\n| Kind of conversation (4 languages each) | Record handed on | Each sentence on its own |")
    print("|---|---|---|")
    for kind in result["kinds"]:
        print("| %s | %s | %s |" % (kind["name"], words(kind["on"]), words(kind["off"])))
    print("\nFacts handed on from an earlier turn in the measured answers: %d. Traced to a turn that gave them: %d."
          % (on["handed"], on["traced"]))
    print("Insurance answers that were about the damage just described: %d with the record, %d without."
          % (on["claim_for_damage"], off["claim_for_damage"]))


if __name__ == "__main__":
    main()
