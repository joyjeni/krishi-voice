"""Take the screenshots the README shows, into assets/.

    python tests/readme_shots.py

Needs Playwright, like ui_check.py.

What is real here: the page, the server and the conversation rules, and the forecast, which
is the reply api.open-meteo.com gave for Tumakuru on 27 November 2026
(tests/recorded_open_meteo_reply.json), with the clock set to that day.
What is replaced: Wispr Flow (a stand-in puts the words into the box in one step, as the Flow app
types them) and the loudspeaker. The page is the demo page, Wispr Flow only. So these pictures
show the layout and the wording. They say nothing about how well Flow hears any of the four
languages.
"""
import json
import os
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

from playwright.sync_api import sync_playwright          # noqa: E402

from conftest import NOW                                 # noqa: E402
from krishi_voice.dialogue import Dialogue                       # noqa: E402
from krishi_voice.prices import PriceBook                        # noqa: E402
from krishi_voice.server import App, make_server                 # noqa: E402
from krishi_voice.weather import Forecasts                       # noqa: E402
from ui_check import STAND_INS                           # noqa: E402


def main(out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(HERE, "recorded_open_meteo_reply.json"), encoding="utf-8") as f:
        recorded = json.load(f)["daily"]
    clock = lambda: NOW
    dialogue = Dialogue(Forecasts(fetch=lambda lat, lon: recorded, clock=clock),
                        PriceBook(os.path.join(ROOT, "data", "prices.csv")), clock)
    server = make_server("127.0.0.1", 0, App(dialogue))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_address[1]

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def open_page(width, height, scale, path="/"):
            ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
            ctx.add_init_script(STAND_INS)
            page = ctx.new_page()
            page.goto(base + path)
            page.wait_for_function("document.getElementById('message').textContent.length > 0")
            return page

        def settle(page):
            page.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
            page.wait_for_timeout(200)

        def hear(page, text):                             # Wispr Flow types the words into the box in one step
            before = page.evaluate("window.__spoken.length")
            page.click("#mic")                            # the Wispr Flow button: the cursor goes to the box
            page.keyboard.press("Control+A")
            page.keyboard.insert_text(text)
            page.wait_for_function("n => window.__spoken.length > n", arg=before, timeout=10000)
            settle(page)

        def ask_aloud(page, text):                        # a spoken question, said back by the app, then a tap on Yes
            hear(page, text)
            page.click("#options button >> nth=0")
            settle(page)

        def quiet(page):                                  # the reading has ended, so the card is at rest
            page.evaluate("window.__utterance && window.__utterance.onend && window.__utterance.onend()")
            page.wait_for_timeout(350)

        def shot(page, name, full=True):
            page.evaluate("document.activeElement && document.activeElement.blur()")   # no selected words in the box
            page.wait_for_timeout(150)
            page.evaluate("window.scrollTo(0, 0)")
            page.screenshot(path=os.path.join(out, name), full_page=full)
            print("saved", name)

        # 1: the farmer's page at phone width, as it opens (in Kannada)
        phone = open_page(390, 780, 1.5, "/?lang=kn&judge=0")
        shot(phone, "1_start.png")

        # 2: a rain question asked and answered in Hindi
        hindi = open_page(390, 780, 1.5, "/?lang=hi&judge=0")
        ask_aloud(hindi, "क्या इस हफ़्ते तुमकुरु में बारिश होगी?")
        quiet(hindi)
        shot(hindi, "2_answer_hindi.png")

        # 3: a spoken question, said back in Tamil as the app understood it, before any answer
        tamil = open_page(390, 780, 1.5, "/?lang=ta&judge=0")
        hear(tamil, "கோலாரில் நாளை மழை பெய்யுமா?")
        shot(tamil, "3_said_back_tamil.png")

        # 4: after two misses, the four large buttons and the helpline (in Kannada): twice a mumble that says
        #    nothing, as Wispr Flow might type it
        for _ in range(2):
            hear(phone, "ಹ್ಮ್ ಹ್ಮ್ ಹ್ಮ್")
        shot(phone, "4_buttons.png")

        # 5: judge mode on a laptop screen, in English: the second turn of a conversation, so that the
        #    ranking, the routing rule and the evidence show what was handed on from the first turn
        wide = open_page(1280, 1960, 1.5, "/?lang=en&judge=1")
        ask_aloud(wide, "Will it rain in Tumakuru this week?")
        quiet(wide)
        ask_aloud(wide, "And tomorrow?")
        quiet(wide)
        shot(wide, "5_judge_mode.png", full=False)

        # 6: the farmer's page on a laptop screen, as in the demo video
        laptop = open_page(1280, 720, 1.5, "/?lang=kn&judge=0")
        ask_aloud(laptop, "ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?")
        quiet(laptop)
        ask_aloud(laptop, "ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ")
        quiet(laptop)
        shot(laptop, "6_laptop.png", full=False)

        browser.close()
    server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets")))
