"""Drive the real page in a headless browser and save screenshots.

    python tests/ui_check.py [folder for screenshots]

Needs Playwright (pip install playwright; playwright install chromium). It is not part of
pytest, so the ordinary tests need nothing installed.

What is real here: the page, its script, the server and the conversation rules.
What is replaced: the microphone (a stand-in hands the page a sentence and a confidence),
the loudspeaker (a stand-in notes what would be spoken) and the weather service (the test
forecast of conftest.py). So the weather numbers in these screenshots are TEST DATA, and
this script says nothing about how well a real browser hears any of the four languages. For
that, open /check in Chrome on a real device.
"""
import base64
import datetime as dt
import os
import re
import sys
import threading
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright.sync_api import sync_playwright          # noqa: E402

from conftest import NOW, FakeWeather                    # noqa: E402
from krishi_voice.dialogue import Dialogue                       # noqa: E402
from krishi_voice.prices import PriceBook                        # noqa: E402
from krishi_voice.server import App, make_server                 # noqa: E402
from krishi_voice.weather import IST, Forecasts                  # noqa: E402
from krishi_voice.flow import Ears, check_wav                    # noqa: E402
from krishi_voice.mandi import MandiBook                         # noqa: E402
from krishi_voice.nearby import Stall                            # noqa: E402
from test_server import post                                     # noqa: E402
from test_flow import FakeFlow                                   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# A stand-in microphone for the Wispr Flow path: 0.7 seconds of a tone, then quiet. The page's own recorder,
# its end-of-speech check and its WAV writer are the real ones.
FAKE_MIC = """
navigator.mediaDevices.getUserMedia = () => {
  const ac = new AudioContext(), osc = ac.createOscillator(), gain = ac.createGain();
  const out = ac.createMediaStreamDestination();
  osc.frequency.value = 220; gain.gain.value = 0.25; osc.connect(gain); gain.connect(out); osc.start();
  setTimeout(() => { gain.gain.value = 0; }, 700);
  window.__mics = (window.__mics || 0) + 1;
  return Promise.resolve(out.stream);
};
"""

STAND_INS = """
window.__queue = []; window.__spoken = []; window.__voices = []; window.__utterance = null; window.__listened = [];
window.__continuous = [];
class FakeRecognition {
  start() {
    window.__listened.push(this.lang);
    window.__continuous.push(this.continuous);
    const next = window.__queue.shift();
    if (next && next.parts) {          // a sentence that arrives in parts, with pauses; ends only when stopped
      const results = [];
      this.ended = false;
      next.parts.forEach(part => setTimeout(() => {
        if (this.ended) { return; }
        const result = [{ transcript: part.text, confidence: part.confidence }]; result.isFinal = true;
        results.push(result);
        this.onresult && this.onresult({ results: results.slice() });
      }, part.at));
      return;
    }
    setTimeout(() => {
      if (!next) { this.onerror && this.onerror({ error: 'no-speech' }); this.onend && this.onend(); return; }
      const result = [{ transcript: next.text, confidence: next.confidence }]; result.isFinal = true;
      this.onresult && this.onresult({ results: [result] });
      this.onend && this.onend();
    }, 40);
  }
  stop() { if (!this.ended) { this.ended = true; setTimeout(() => this.onend && this.onend(), 20); } }
  abort() { this.ended = true; }
}
if (!window.__no_mic) { window.SpeechRecognition = FakeRecognition; window.webkitSpeechRecognition = FakeRecognition; }
window.SpeechSynthesisUtterance = function (text) { this.text = text; };
Object.defineProperty(window, 'speechSynthesis', { value: {
  cancel() {}, getVoices() { return window.__voices; }, addEventListener() {},
  speak(u) { window.__spoken.push({ text: u.text, lang: u.lang, rate: u.rate, pitch: u.pitch, voice: u.voice && u.voice.name });
             window.__utterance = u; u.onstart && u.onstart(); } } });
"""

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("  [" + detail + "]") if detail and not ok else ""))


def main(out):
    os.makedirs(out, exist_ok=True)
    clock = lambda: NOW
    dialogue = Dialogue(Forecasts(fetch=FakeWeather(), clock=clock), PriceBook(os.path.join(out, "none.csv")), clock)
    server = make_server("127.0.0.1", 0, App(dialogue, mic="both"))    # the browser's listening is on here
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_address[1]

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        ctx.add_init_script(STAND_INS)
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))

        def shot(name, target=None):
            (target or page).screenshot(path=os.path.join(out, name), full_page=True)

        def settle(target=None):
            target = target or page
            target.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
            target.wait_for_timeout(150)

        def hear(text, confidence):
            page.evaluate("x => window.__queue.push(x)", {"text": text, "confidence": confidence})
            page.click("#mic")
            settle()

        def ask_aloud(text, confidence, yes=None):
            """A spoken question: the app says back what it understood, and the farmer says yes (or taps Yes)."""
            hear(text, confidence)
            assert page.locator("#options button").count() == 2 and page.locator("#card").is_hidden(), page.inner_text("#message")
            if yes:
                hear(yes, 0.9)
            else:
                page.click("#options button >> nth=0")
                settle()

        def silence():
            page.click("#mic")
            settle()

        def typed(text, target=None):
            """Words typed by hand: they reach the box without the one-step arrival of a paste or a voice keyboard."""
            (target or page).evaluate("t => { const b = document.getElementById('heard'); b.focus(); b.value = t; "
                                      "b.dispatchEvent(new Event('input', { bubbles: true })); }", text)

        text = lambda sel: page.inner_text(sel)
        last_spoken = lambda: page.evaluate("window.__spoken[window.__spoken.length - 1]")
        last_listened = lambda: page.evaluate("window.__listened[window.__listened.length - 1]")

        # ------------------------------------------------------------ the farmer's page
        page.goto(base + "/")
        page.wait_for_function("document.getElementById('message').textContent.length > 0")
        check("starts in Kannada with the greeting", "ನಮಸ್ಕಾರ" in text("#message") and text("#mic-label") == "ಒತ್ತಿ ಮಾತನಾಡಿ"
              and text("#title") == "ಕೃಷಿ ವಾಯ್ಸ್")
        check("the four languages are offered, each named in its own script",
              [b.inner_text() for b in page.locator(".lang button").all()] == ["ಕನ್ನಡ", "हिंदी", "தமிழ்", "English"]
              and page.input_value("#lang-pick") == "kn")
        check("nothing is spoken before the farmer acts", page.evaluate("window.__spoken.length") == 0)
        check("the greeting lists what can be asked about", "ಹವಾಮಾನ ಮತ್ತು ಮಳೆ" in text("#can-ask")
              and "ರೈತ ಸಹಾಯವಾಣಿ" in text("#can-ask"), text("#can-ask"))
        check("judge mode is off until it is asked for", page.locator("#judge").is_hidden())
        shot("01_start_kannada.png")

        hear("ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?", 0.92)
        check("a spoken question is first said back as the app understood it, with yes and no, and nothing is answered",
              text("#message") == "ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನಿಮಗೆ ತುಮಕೂರು ಜಿಲ್ಲೆಯ ಮುಂದಿನ ದಿನಗಳ ಮಳೆ ಮುನ್ಸೂಚನೆ ಬೇಕು. ಸರಿ ಇದ್ದರೆ ಹೌದು "
                                  "ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ."
              and [b.inner_text() for b in page.locator("#options button").all()] == ["ಹೌದು", "ಇಲ್ಲ"]
              and page.locator("#card").is_hidden() and "ನನಗೆ ಅರ್ಥವಾದದ್ದು" in last_spoken()["text"], text("#message"))
        shot("01b_said_back_kannada.png")
        hear("ಹೌದು ಸರಿ", 0.9)
        check("after a spoken yes the Kannada rain question gives a weather card", "ತುಮಕೂರು" in text("#card-answer")
              and text("#card-service") == "ಹವಾಮಾನ ಮತ್ತು ಮಳೆ", text("#card-answer"))
        check("the card names its source", text("#card-source").startswith("ಮೂಲ: ಓಪನ್-ಮೀಟಿಯೊ"), text("#card-source"))
        check("the round button listens in Kannada and the answer is sent to the loudspeaker in Kannada",
              last_listened() == "kn-IN" and last_spoken()["lang"] == "kn-IN" and "ತುಮಕೂರು" in last_spoken()["text"])
        check("the card and the box show the question that was answered, not the yes",
              "ತುಮಕೂರಿನಲ್ಲಿ" in text("#card-heard") and "ತುಮಕೂರಿನಲ್ಲಿ" in page.input_value("#heard"),
              text("#card-heard") + " | " + page.input_value("#heard"))
        check("the page shows what it remembers", text("#remembered") == "ನನಗೆ ನೆನಪಿದೆ: ತುಮಕೂರು", text("#remembered"))
        check("the list of services goes away after the greeting", page.locator("#can-ask").is_hidden())
        check("the page marks that it is reading aloud, and stops marking when the reading ends",
              page.evaluate("document.body.classList.contains('speaking')")
              and page.evaluate("(window.__utterance.onend(), !document.body.classList.contains('speaking'))"))
        shot("02_weather_kannada.png")

        # ------------------------------------------------------------ the same answer in the other languages
        page.select_option("#lang-pick", "hi")
        check("switching to Hindi repaints the same answer", text("#card-answer").startswith("तुमकुरु: अगले 7 दिनों में से 3 दिन")
              and text("#card-service") == "मौसम और बारिश" and text("#mic-label") == "दबाकर बोलिए"
              and page.get_attribute("html", "lang") == "hi" and text("#remembered") == "मुझे याद है: तुमकुरु"
              and text("#title") == "कृषि वॉइस" and text("#card-source").startswith("स्रोत: ओपन-मीटियो"),
              text("#card-answer"))
        ask_aloud("और कल?", 0.9, yes="हाँ")
        check("in Hindi the round button listens in Hindi, a follow-up is answered and it is read in Hindi",
              last_listened() == "hi-IN" and text("#card-answer").startswith("तुमकुरु, कल, 28 नवंबर 2026")
              and last_spoken()["lang"] == "hi-IN" and "तुमकुरु, कल" in last_spoken()["text"], text("#card-answer"))
        shot("03_weather_hindi.png")

        page.select_option("#lang-pick", "ta")
        check("switching to Tamil repaints the same answer", text("#card-answer").startswith("தும்கூர், நாளை, 28 நவம்பர் 2026")
              and text("#card-service") == "வானிலை மற்றும் மழை" and text("#mic-label") == "அழுத்திப் பேசுங்கள்"
              and page.get_attribute("html", "lang") == "ta" and text("#title") == "கிருஷி வாய்ஸ்", text("#card-answer"))
        ask_aloud("கோலாரில் இந்த வாரம் மழை பெய்யுமா?", 0.91, yes="ஆம்")
        check("in Tamil the round button listens in Tamil, the question is answered and it is read in Tamil",
              last_listened() == "ta-IN" and text("#card-answer").startswith("கோலார்: அடுத்த 7 நாட்களில் 3 நாள் மழை")
              and last_spoken()["lang"] == "ta-IN" and text("#remembered") == "எனக்கு நினைவிருப்பது: கோலார்",
              text("#card-answer") + " | " + text("#remembered"))
        shot("03_weather_tamil.png")
        ask_aloud("ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?", 0.92)       # back to Tumakuru for the rest of the walk-through
        check("a sentence in another of the four languages is understood, and the page follows the language used",
              "ತುಮಕೂರು" in text("#card-answer") and page.input_value("#lang-pick") == "kn",
              text("#card-answer"))

        page.select_option("#lang-pick", "en")
        check("switching to English repaints the same answer", text("#card-answer").startswith("Tumakuru, next 7 days")
              and text("#mic-label") == "Press and speak" and page.get_attribute("html", "lang") == "en"
              and text("#remembered") == "I remember: Tumakuru" and text("#title") == "Krishi Voice")
        shot("03_weather_english.png")

        hear("My ragi leaves are turning yellow with dry patches", 0.7)
        check("the app says back what it understood, not the words it heard",
              text("#message") == "I understood this: your ragi crop has a pest or disease problem. Is that right? Say yes or no."
              and page.locator("#options button").count() == 2 and page.locator("#card").is_hidden(), text("#message"))
        shot("04_said_back.png")
        page.click("#options button >> nth=0")
        page.wait_for_function("document.getElementById('card-service').textContent === 'Pest and disease advisory'")
        check("yes leads to the pest advice", "Please do not spray anything yet" in text("#card-answer"))

        hear("Will it rain in Mandya this week?", 0.9)
        hear("no", 0.9)
        check("a no drops what was understood: nothing is answered and Mandya is not remembered",
              text("#message").startswith("Thank you for telling me.") and text("#remembered") == "I remember: Tumakuru, ragi"
              and "Pest and disease advisory" == text("#card-service"), text("#message") + " | " + text("#remembered"))
        ask_aloud("When can I claim crop insurance?", 0.95)
        check("the insurance follow-up uses the damage just described",
              text("#card-answer").startswith("Your last question was about crop damage"), text("#card-answer"))
        shot("05_insurance_follow_up.png")

        silence()
        check("silence is answered", text("#message").startswith("Please say it once more"), text("#message"))
        silence()
        check("two silences bring up four buttons and the helpline", page.locator("#buttons button").count() == 4
              and page.locator("#helpline").is_visible() and page.get_attribute("#helpline", "href") == "tel:18001801551"
              and "\n" not in text("#helpline"))
        shot("06_buttons.png")
        box_before = page.input_value("#heard")
        page.select_option("#lang-pick", "kn")
        page.click("#buttons button >> nth=1")
        page.wait_for_function("document.getElementById('card-service').textContent === 'ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ'")
        check("a tap on a button answers and the buttons go away", page.locator("#buttons button").count() == 0)
        check("after a tap the card names the button in the page's language and the box is left alone",
              text("#card-heard") == "ನೀವು ಹೇಳಿದ್ದು: ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ" and page.input_value("#heard") == box_before,
              text("#card-heard") + " | " + page.input_value("#heard"))
        page.select_option("#lang-pick", "en")

        typed("আমার ফসলে পোকা লেগেছে")              # Bengali, which the app does not serve yet
        page.click("#send")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('Kannada, Hindi, Tamil and English') > 0")
        check("a language the app does not serve gets the plain message and the helpline", page.locator("#helpline").is_visible())
        shot("07_other_language.png")

        typed("<img src=x onerror=window.__hacked=1> rain in Kolar")
        page.press("#heard", "Enter")
        page.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Kolar') === 0")
        check("text is shown as text, never run as code", page.evaluate("window.__hacked") is None
              and "<img" in text("#card-heard"))

        page.select_option("#lang-pick", "kn")
        page.evaluate("window.__voices = [{ lang: 'en-US', name: 'test voice' }]")
        page.click("#replay")
        check("with no Kannada voice the page says so and reads in English", last_spoken()["lang"] == "en-IN"
              and "ಕನ್ನಡ ಧ್ವನಿ ಇಲ್ಲ" in text("#notice"), str(last_spoken()))
        shot("08_no_kannada_voice.png")
        page.select_option("#lang-pick", "hi")
        hidden_after_switch = page.locator("#notice").is_hidden()
        page.evaluate("window.__voices = [{ lang: 'en-US', name: 'test voice' }, { lang: 'hi-IN', name: 'Google हिन्दी' }]")
        page.click("#replay")
        check("with a Hindi voice on the device the reply is read in Hindi, and the notice is gone",
              hidden_after_switch and last_spoken()["lang"] == "hi-IN" and page.locator("#notice").is_hidden(),
              str(last_spoken()))
        page.select_option("#lang-pick", "ta")
        page.click("#replay")
        check("with no Tamil voice the page says so in Tamil and reads in English", last_spoken()["lang"] == "en-IN"
              and "தமிழ்க் குரல் இல்லை" in text("#notice"), str(last_spoken()))
        page.evaluate("window.__voices = []")
        page.select_option("#lang-pick", "kn")

        page.click("#restart")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('ನಮಸ್ಕಾರ') === 0")
        check("start over clears the card, the box and what was remembered", page.locator("#card").is_hidden()
              and page.input_value("#heard") == "" and page.locator("#remembered").is_hidden())

        # ------------------------------------------------------------ a second question in the box
        # Typed with real key presses, as a person or a voice keyboard types. On the real page on
        # 30 November 2026 a second question was added to the first and the two were read as one.
        page.select_option("#lang-pick", "en")
        page.click("#heard")
        page.keyboard.type("Will it rain in Tumakuru this week?")
        page.keyboard.press("Enter")
        page.keyboard.type("And tomorrow?")                      # typed at once, while the reply is on its way
        page.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Tumakuru, next 7 days') === 0")
        settle()
        check("words typed while a reply is on its way replace the last question and are not overwritten",
              page.input_value("#heard") == "And tomorrow?", page.input_value("#heard"))
        page.keyboard.press("Enter")
        page.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Tumakuru, tomorrow') === 0")
        settle()
        check("the second question is read on its own, not added to the first",
              text("#card-heard") == "You said: And tomorrow?", text("#card-heard"))
        page.keyboard.type("My ragi leaves are turning yellow")  # typed after the reply came; the cursor never left the box
        page.keyboard.press("Enter")
        page.wait_for_function("document.getElementById('card-service').textContent === 'Pest and disease advisory'")
        settle()
        check("a question typed after the reply has come also replaces the last one",
              text("#card-heard") == "You said: My ragi leaves are turning yellow", text("#card-heard"))
        page.click("#tagline")                                   # the cursor leaves the box...
        page.click("#heard")                                     # ...and a tap brings it back
        page.wait_for_timeout(100)
        page.keyboard.type("When can I claim crop insurance?")
        page.keyboard.press("Enter")
        page.wait_for_function("document.getElementById('card-service').textContent === 'Crop insurance'")
        settle()
        check("a tap into the box selects the old question, so the next one replaces it",
              text("#card-heard") == "You said: When can I claim crop insurance?", text("#card-heard"))
        page.click("#heard")                                     # a second tap puts the cursor in the words
        page.keyboard.press("Control+End")
        page.keyboard.type(" Soon?")
        check("a second tap puts the cursor in the words, so they can be changed",
              page.input_value("#heard") == "When can I claim crop insurance? Soon?", page.input_value("#heard"))
        page.click("#restart")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('Tell me your problem') > 0")
        page.select_option("#lang-pick", "kn")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('ನಮಸ್ಕಾರ') === 0")

        # ------------------------------------------------------------ every language at every width
        page.evaluate("window.__queue.push({ text: 'ನನ್ನ ಬೆಳೆ ಹಾಳಾಗಿದೆ', confidence: 0.95 })")   # brings up two option buttons
        page.click("#mic")
        settle()
        page.click("#mic")                                   # then a silence, and a second one: the four large buttons
        settle()
        page.click("#mic")
        settle()
        for width in (320, 360, 390, 768, 1280):
            page.set_viewport_size({"width": width, "height": 800})
            spilt = []
            for lang in ("kn", "hi", "ta", "te", "ml", "mr", "en"):
                page.select_option("#lang-pick", lang)
                if page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"):
                    spilt.append(lang)
            check("no sideways scroll at %d px in any of the four languages, with the large buttons showing" % width,
                  not spilt and page.locator("#buttons button").count() == 4, ", ".join(spilt))
        page.set_viewport_size({"width": 390, "height": 844})
        page.select_option("#lang-pick", "ta")
        shot("08b_buttons_tamil.png")
        page.select_option("#lang-pick", "kn")
        page.click("#restart")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('ನಮಸ್ಕಾರ') === 0")

        # ------------------------------------------------------------ judge mode
        page.select_option("#lang-pick", "en")
        page.click("#judge-toggle")
        check("How it decided opens judge mode, with the test sentences", page.locator("#judge").is_visible()
              and page.locator("#judge-try button").count() == 13
              and page.get_attribute("#judge-toggle", "aria-pressed") == "true")

        hear("Will it rain in Tumakuru this week?", 0.92)
        facts = text("#judge-facts")
        check("judge mode shows how the turn arrived and the words that counted",
              "By microphone, confidence 0.92" in facts and "Weather and rain" in facts and "rain +2" in facts
              and "district Tumakuru" in facts, facts)
        check("judge mode says that a spoken question is said back before it is answered",
              "Nothing is answered from speech until the farmer has said yes" in facts
              and "says back what it understood (you want the rain forecast for Tumakuru district for the coming days)" in facts
              and text("#message").startswith("I understood this: you want the rain forecast for Tumakuru district"), facts)
        check("the confidence scale is drawn for a microphone turn", page.locator("#judge-facts .scale-pin").count() == 1)
        ranks = page.locator("#judge-facts .rank tr")
        check("judge mode ranks all six services for the turn, best first, with the words and the conversation apart",
              ranks.count() == 7 and "1. Weather and rain" in ranks.nth(1).inner_text()
              and ranks.nth(1).locator("td").all_inner_texts()[1:] == ["2", "0", "2"]
              and "Service" in ranks.nth(0).inner_text() and "Conversation" in ranks.nth(0).inner_text()
              and page.locator("#judge-facts .rank-top").count() == 1, ranks.nth(1).inner_text())
        check("the ranking table stays inside the panel on a phone",
              page.evaluate("""() => { const t = document.querySelector('#judge-facts .rank').getBoundingClientRect();
                  const s = document.querySelector('.slip').getBoundingClientRect();
                  return t.left >= s.left && t.right <= s.right + 1; }"""))
        shot("09a_judge_mode_said_back.png")
        page.click("#options button >> nth=0")                       # Yes
        settle()
        facts = text("#judge-facts")
        check("judge mode lists the steps and the source of the answer",
              page.locator("#judge-facts .steps li").count() >= 4 and "The farmer said yes to what the app understood" in facts
              and "Open-Meteo forecast" in facts and "None. The words of the reply are fixed text" in facts, facts)
        check("judge mode names the routing rule and lists the evidence with where each fact came from",
              "Clear match: the words of this sentence point to one service. Service: Weather and rain." in facts
              and "District: Tumakuru" in facts and "The farmer's yes: you want the rain forecast for Tumakuru district" in facts
              and "Answer text: Open-Meteo forecast" in facts and page.locator("#judge-facts .evidence li").count() == 4, facts)
        shot("09_judge_mode.png")

        ask_aloud("And tomorrow?", 0.95)
        facts = text("#judge-facts")
        carried = page.locator("#judge-facts .rank tr").nth(1)
        check("a follow-up is ranked by the conversation: carried over, with the turn it leans on",
              carried.locator("td").all_inner_texts()[1:] == ["0", "+2", "2"] and "carried over from turn" in carried.inner_text()
              and "Carried over: no service word in this sentence" in facts, carried.inner_text())
        check("the evidence marks what was handed on from an earlier turn",
              page.locator("#judge-facts .evidence .tag").count() == 2 and "the conversation record: said in the sentence in turn" in facts
              and "Day: tomorrow" in facts and "Conversation record" in facts and "District: Tumakuru (turn" in facts, facts)
        last = page.locator("#judge-history button").last.inner_text()
        check("the list of turns says how each turn was routed and what it took from earlier turns",
              "Tap: Yes" in last and "Routing: carried over from the last question." in last
              and "From earlier turns: service (Weather and rain), district (Tumakuru)." in last, last)
        shot("09b_judge_follow_up.png")

        page.check("#judge-alone")
        typed("And tomorrow?")
        page.click("#send")
        settle()
        facts = text("#judge-facts")
        check("read on its own, the same follow-up has nothing to lean on, and the app asks for the full question",
              text("#message") == "Please tell me the full question, and I will find the right service for you."
              and "read on its own" in facts and "Not routed: it reads like a follow-up" in facts
              and "Empty after this turn." in facts and page.locator("#judge-facts .evidence").count() == 0, facts)
        page.uncheck("#judge-alone")
        typed("Will it rain in Tumakuru this week?")
        page.click("#send")
        settle()

        typed("How to cultivate ragi?")
        page.click("#send")
        settle()
        facts = text("#judge-facts")
        check("a question with no checked source is not answered with the last forecast: the app says it cannot answer",
              text("#message").startswith("I share only checked answers. For this question about ragi,")
              and not page.is_visible("#card") and page.is_visible("#helpline")
              and "Not routed: a full question about a crop that none of the six services covers" in facts
              and "says more than a follow-up does (to, cultivate)" in facts, text("#message") + " | " + facts[:300])
        last = page.locator("#judge-history button").last.inner_text()
        check("the list of turns names that routing too", "Routing: no checked source for this crop question." in last, last)
        typed("Will it rain in Tumakuru this week?")
        page.click("#send")
        settle()

        page.click("#judge-try button >> nth=4")                     # "My crop is damaged"
        settle()
        check("a test sentence from the list is sent and explained", text("#message").startswith("Is this about Pest")
              and "both score 1" in text("#judge-facts"), text("#judge-facts"))
        page.click("#judge-try button >> nth=7")                     # tomato price: asked while a question is open
        settle()
        check("a sentence from the list is read as a new question",
              text("#card-answer").startswith("Prices are not loaded in this prototype yet.")
              and "the question the app was waiting on is dropped" in text("#judge-facts"), text("#judge-facts"))

        page.check("input[name='send-as'][value='0.70']")
        typed("My ragi leaves are turning yellow")
        page.click("#send")
        settle()
        check("a stand-in for the microphone at 0.70 is said back as understood, and is marked as a stand-in",
              text("#message").startswith("I understood this: your ragi crop") and "A stand-in for the microphone" in text("#judge-facts")
              and "confidence 0.70" in text("#judge-facts"), text("#judge-facts"))
        page.check("input[name='send-as'][value='typed']")

        page.check("#judge-down")
        page.click("#judge-try button >> nth=0")
        settle()
        check("the forecast switch shows the network failure case",
              text("#card-answer").startswith("The weather forecast is not available just now.")
              and "no checked source for this yet" in text("#card-source") and "Nothing: no source could be used" in text("#judge-facts"),
              text("#card-answer"))
        page.uncheck("#judge-down")

        page.click("#judge-silence")
        settle()
        check("a silence can be sent from judge mode", text("#message").startswith("Please say it once more")
              and "A silence sent from judge mode" in text("#judge-facts"))

        page.check("#judge-quiet")
        spoken_before = page.evaluate("window.__spoken.length")
        page.click("#judge-try button >> nth=2")                     # ragi leaves
        settle()
        quiet_ok = page.evaluate("window.__spoken.length") == spoken_before and "Please do not spray" in text("#card-answer")
        page.click("#replay")
        check("replies can be kept quiet in judge mode, and Play again still reads them",
              quiet_ok and page.evaluate("window.__spoken.length") == spoken_before + 1)
        page.uncheck("#judge-quiet")
        rows = page.locator("#judge-history button").count()
        page.click("#judge-history button >> nth=1")                 # the rain question, earlier in the conversation
        check("an earlier turn can be opened again from the list", rows >= 6
              and "By microphone, confidence 0.92" in text("#judge-facts"), str(rows))

        page.set_viewport_size({"width": 1280, "height": 800})
        page.click("#judge-try button >> nth=0")
        settle()
        boxes = page.evaluate("""() => { const r = id => document.getElementById(id).getBoundingClientRect();
            return { mic: r('mic'), card: r('card'), judge: r('judge') }; }""")
        check("on a wide screen the reply sits beside the microphone",
              boxes["card"]["left"] > boxes["mic"]["right"] and boxes["card"]["top"] < boxes["mic"]["bottom"]
              and boxes["judge"]["left"] > boxes["mic"]["right"], str(boxes))
        page.screenshot(path=os.path.join(out, "10_judge_mode_wide.png"), full_page=True)
        page.set_viewport_size({"width": 390, "height": 844})

        page.click("#judge-toggle")
        check("judge mode can be closed again", page.locator("#judge").is_hidden())

        # ------------------------------------------------------------ the test log
        page.click("#log-link")
        page.wait_for_selector("tbody tr")
        check("the test log opens on this conversation and lists its turns with their steps",
              "session=" in page.url and page.locator("tbody tr").count() >= 12 and "said back what it understood" in page.content()
              and page.locator("tbody tr td ol li").count() >= 12)
        shot("11_test_log.png")
        page.goto(base + "/log")
        check("without a conversation in the link, the log shows no one's turns", page.locator("tbody tr").count() == 1
              and "No conversation chosen" in page.content())

        # ------------------------------------------------------------ the listening check
        page.goto(base + "/check")
        page.wait_for_selector("#check-list li")
        check("the listening check lists the five test sentences", page.locator("#check-list li").count() == 5
              and "ತುಮಕೂರಿನಲ್ಲಿ" in page.inner_text("#check-list")
              and page.locator("input[name='check-lang']").count() == 4)
        page.evaluate("window.__queue.push({ text: 'ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ', confidence: 0.88 })")
        page.click("#check-list li >> nth=0 >> button")
        page.wait_for_selector("#check-list li >> nth=0 >> .verdict")
        page.evaluate("window.__queue.push({ text: 'ನನ್ನ ರಾಗಿ ಹಾಡು', confidence: 0.41 })")    # a mishearing
        page.click("#check-list li >> nth=1 >> button")
        page.wait_for_selector("#check-list li >> nth=1 >> .verdict")
        first, second = page.inner_text("#check-list li >> nth=0"), page.inner_text("#check-list li >> nth=1")
        check("the listening check reports what was heard and how it was read",
              "0.88" in first and "service: Weather and rain, district: Tumakuru" in first
              and "Read as it should be" in first and "Differs from what it should be" in second
              and page.inner_text("#check-sum").startswith("1 of 2 tried"), first + " | " + second)
        check("the listening check keeps a record that can be copied",
              "Result: 1 of 2 tried were read as they should be; 3 not tried" in page.input_value("#check-report"))
        shot("12_listening_check.png")
        page.check("input[name='check-lang'][value='ta']")
        page.evaluate("window.__queue.push({ text: 'இன்று கோலாரில் தக்காளி விலை என்ன', confidence: 0.9 })")
        page.click("#check-list li >> nth=3 >> button")
        page.wait_for_selector("#check-list li >> nth=3 >> .verdict")
        fourth = page.inner_text("#check-list li >> nth=3")
        check("the listening check works in Tamil: it listens in Tamil and reads the sentence as it should be",
              last_listened() == "ta-IN" and "இன்று கோலாரில் தக்காளி விலை என்ன?" in fourth
              and "service: Mandi price, district: Kolar, crop: tomato" in fourth and "Read as it should be" in fourth
              and "Language: Tamil (ta-IN)" in page.input_value("#check-report"), fourth)
        page.goto(base + "/check?lang=hi")
        page.wait_for_selector("#check-list li")
        check("/check?lang=hi opens the listening check in Hindi", "तुमकुरु में बारिश" in page.inner_text("#check-list")
              and page.is_checked("input[name='check-lang'][value='hi']"))

        # ------------------------------------------------------------ a browser that cannot listen
        bare = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        bare.add_init_script("window.__no_mic = true; delete window.SpeechRecognition; "
                             "delete window.webkitSpeechRecognition;" + STAND_INS)
        page2 = bare.new_page()
        page2.goto(base + "/")
        page2.wait_for_function("document.getElementById('message').textContent.length > 0")
        has_api = page2.evaluate("!!(window.SpeechRecognition || window.webkitSpeechRecognition)")
        if has_api:
            print("SKIP  this browser always has speech recognition, so the no-microphone page cannot be shown")
        else:
            check("a browser that cannot listen says so and keeps the text box", page2.is_disabled("#mic")
                  and "ವಿಸ್ಪರ್ ಫ್ಲೋ" in page2.inner_text("#notice") and page2.is_enabled("#heard"))
            page2.screenshot(path=os.path.join(out, "13_no_microphone.png"), full_page=True)

        # ------------------------------------------------------------ judge mode from the address
        page3 = ctx.new_page()
        page3.goto(base + "/?judge=1")
        page3.wait_for_function("document.getElementById('message').textContent.length > 0")
        check("?judge=1 in the address opens judge mode", page3.locator("#judge").is_visible()
              and page3.locator("#judge-empty").is_visible())

        # ------------------------------------------------------------ the language from the address or the browser
        page4 = ctx.new_page()
        page4.goto(base + "/?lang=ta&judge=1")
        page4.wait_for_function("document.getElementById('message').textContent.indexOf('வணக்கம்') === 0")
        check("?lang=ta in the address opens the page in Tamil, and a browser tab is given nothing to keep",
              page4.get_attribute("#lang-ta", "aria-pressed") == "true"
              and page4.evaluate("localStorage.length") == 0)
        page4.click("#judge-try button >> nth=3")              # the insurance sentence, in Tamil
        page4.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
        page4.wait_for_timeout(150)
        check("judge mode sends its test sentences in the page's language and explains them in English",
              "பயிர் காப்பீட்டு கிளைம்" in page4.input_value("#heard") and "பயிர் காப்பீடு" in page4.inner_text("#card-service")
              and "Crop insurance" in page4.inner_text("#judge-facts") and "காப்பீட +2" in page4.inner_text("#judge-facts"),
              page4.inner_text("#judge-facts"))
        hindi_phone = browser.new_context(viewport={"width": 390, "height": 844}, locale="hi-IN")
        hindi_phone.add_init_script(STAND_INS)
        page5 = hindi_phone.new_page()
        page5.goto(base + "/")
        page5.wait_for_function("document.getElementById('message').textContent.length > 0")
        check("a browser set to Hindi opens the page in Hindi", page5.inner_text("#message").startswith("नमस्ते")
              and page5.get_attribute("#lang-hi", "aria-pressed") == "true")

        # ------------------------------------------------------------ a pause in the middle of a sentence
        page6 = ctx.new_page()
        page6.goto(base + "/?lang=kn&judge=1")
        page6.wait_for_function("document.getElementById('message').textContent.indexOf('ನಮಸ್ಕಾರ') === 0")
        whole = "ಯಾದಗಿರಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಬೆಲೆ ಎಷ್ಟು"
        page6.evaluate("x => window.__queue.push(x)", {"parts": [
            {"text": "ಯಾದಗಿರಿ", "confidence": 0.84, "at": 40},
            {"text": "ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಬೆಲೆ ಎಷ್ಟು", "confidence": 0.86, "at": 900}]})
        page6.click("#mic")
        page6.wait_for_timeout(600)                            # the first word has arrived, then a pause
        check("a pause after the first word does not end listening",
              page6.get_attribute("#mic", "data-state") == "listening" and page6.input_value("#heard") == "ಯಾದಗಿರಿ",
              page6.input_value("#heard"))
        page6.wait_for_function("document.getElementById('mic').dataset.state === 'idle'", timeout=8000)
        page6.wait_for_timeout(200)
        check("a sentence spoken with a pause in the middle is sent whole, to the right service",
              page6.input_value("#heard") == whole and page6.inner_text("#card-service") == "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ"
              and "Mandi price" in page6.inner_text("#judge-facts"), page6.input_value("#heard"))
        check("the least sure part of the sentence decides the confidence",
              "By microphone, confidence 0.84" in page6.inner_text("#judge-facts"), page6.inner_text("#judge-facts")[:200])
        check("the browser is asked to keep listening through pauses", page6.evaluate("window.__continuous") == [True])
        page6.evaluate("x => window.__queue.push(x)", {"parts": [
            {"text": "ಧಾರವಾಡ ಕಡೆ ಹವಾಮಾನ ಹೇಗಿದೆ", "confidence": 0.9, "at": 40}]})
        page6.click("#mic")
        page6.wait_for_timeout(400)
        started = page6.evaluate("performance.now()")
        page6.click("#mic")                                    # a second press: "I have finished"
        page6.wait_for_function("document.getElementById('mic').dataset.state === 'idle'", timeout=8000)
        took = page6.evaluate("performance.now()") - started
        page6.wait_for_timeout(200)
        check("a second press of the button sends what was heard, without waiting for the pause",
              took < 2000 and "ಧಾರವಾಡ ಜಿಲ್ಲೆಯ ಮುಂದಿನ ದಿನಗಳ ಮಳೆ ಮುನ್ಸೂಚನೆ" in page6.inner_text("#message"), "%d ms" % took)
        page6.click("#options button >> nth=0")                # Yes
        page6.wait_for_function("document.getElementById('card-answer').textContent.indexOf('ಧಾರವಾಡ') === 0")
        page6.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
        page6.evaluate("x => window.__queue.push(x)", {"parts": []})
        page6.click("#mic")
        page6.wait_for_timeout(300)
        page6.click("#mic")                                    # pressed again with nothing heard: just stop
        page6.wait_for_timeout(300)
        check("a second press with nothing heard stops listening and sends nothing",
              page6.get_attribute("#mic", "data-state") == "idle" and "ಧಾರವಾಡ" in page6.inner_text("#card-answer"))

        # ---- mandi prices from the dated file (the app's clock is set to 5 December 2026) ----------------
        dec5 = lambda: dt.datetime(2026, 12, 5, 8, 0, tzinfo=IST)
        weather2 = FakeWeather()                               # the same test forecast, moved to start on 5 December
        weather2.daily = dict(weather2.daily, time=["2026-12-%02d" % day for day in range(5, 12)])
        talk2 = Dialogue(Forecasts(fetch=weather2, clock=dec5), PriceBook(os.path.join(out, "none.csv")), dec5,
                         mandi=MandiBook(os.path.join(ROOT, "data", "mandi")), stall=Stall())
        fake_flow = FakeFlow(text="ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು")
        server2 = make_server("127.0.0.1", 0, App(talk2, mic="both"))
        server3 = make_server("127.0.0.1", 0, App(talk2, ears=Ears("TEST-KEY", opener=fake_flow), mic="both"))
        for extra in (server2, server3):
            threading.Thread(target=extra.serve_forever, daemon=True).start()
        base2, base3 = ("http://127.0.0.1:%d" % x.server_address[1] for x in (server2, server3))
        said = lambda target: target.evaluate("window.__spoken.length")
        tts_done = lambda target: target.evaluate("window.__utterance && window.__utterance.onend && window.__utterance.onend()")

        page7 = ctx.new_page()
        page7.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page7.on("pageerror", lambda e: errors.append(str(e)))
        page7.goto(base2)
        settle(page7)
        page7.click("#lang-en")
        typed("tomato price in Kolar", page7)
        page7.click("#send")
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('800 rupees') > 0")
        check("a price answer is the dated report: its market, its three numbers and how old it is",
              page7.inner_text("#card-answer") == "tomato at Mulbagal APMC in Kolar district on 4 December 2026: the "
              "usual price was 800 rupees a quintal. Lowest 333, highest 1400. This is yesterday's price."
              and "AGMARKNET through data.gov.in" in page7.inner_text("#card-source"), page7.inner_text("#card-answer"))
        check("the report's row is on the screen as the source lists it",
              page7.locator("#card-rows tr").count() == 2 and all(
                  x in page7.inner_text("#card-rows") for x in ("Mulbagal APMC", "Tomato", "333", "1400", "800",
                                                                "Rupees per quintal")), page7.inner_text("#card-rows"))
        shot("20_mandi_price.png", page7)
        typed("arecanut price in Uttara Kannada", page7)
        page7.click("#send")
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('29 price reports') === 0")
        check("many reports for one crop: the range is spoken and every row is listed",
              page7.locator("#card-rows tr").count() == 30 and "45609" in page7.inner_text("#card-answer"))
        typed("sugarcane price in Tumakuru", page7)
        page7.click("#send")
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('They will be glad to help') > 0")
        check("no report for the crop anywhere: no price, no table, the helpline",
              page7.locator("#card-rows").is_hidden() and page7.locator("#helpline").is_visible())
        typed("ragi price in Tumakuru", page7)
        page7.click("#send")
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Chitradurga') > 0")
        check("no report for the district: it says so, then gives the nearest district's report and how far it is",
              page7.inner_text("#card-answer").startswith("There is no ragi price for Tumakuru district yet, so here "
                                                          "is the nearest one. It comes from Chitradurga district, "
                                                          "about 125 km away.")
              and page7.locator("#card-rows").is_visible(), page7.inner_text("#card-answer"))

        # ---- words from a voice keyboard such as Wispr Flow ---------------------------------------------
        check("the box tells a Wispr Flow user what to do", "Wispr Flow" in page7.inner_text("#flow-hint"))
        before = said(page7)
        page7.focus("#heard")
        page7.keyboard.press("Control+A")
        page7.keyboard.insert_text("Will it rain in Kolar this week?")      # arrives in one step, as dictation does
        page7.wait_for_function("document.getElementById('options').children.length === 2", timeout=5000)
        check("words that arrive in one step are sent on their own, with no button pressed, and said back first",
              page7.inner_text("#message").startswith("I understood this: you want the rain forecast")
              and page7.locator("#card").is_hidden(), page7.inner_text("#message"))
        check("after a voice keyboard the page does not read aloud by itself (sound stops Flow recording); "
              "Play the answer does", said(page7) == before and page7.inner_text("#replay-label") == "Play the answer"
              and page7.evaluate("document.getElementById('replay').classList.contains('unread')"),
              "%d %d %s" % (said(page7), before, page7.inner_text("#replay-label")))
        page7.click("#replay")
        check("a tap on Play reads it, and while it reads the button is Stop", said(page7) == before + 1
              and page7.inner_text("#replay-label") == "Stop"
              and page7.evaluate("document.getElementById('replay').classList.contains('stop')"),
              page7.inner_text("#replay-label"))
        tts_done(page7)
        check("when the reading ends the button goes back to Play again",
              page7.inner_text("#replay-label") == "Play again"
              and not page7.evaluate("document.getElementById('replay').classList.contains('stop')"),
              page7.inner_text("#replay-label"))
        page7.focus("#heard")
        page7.keyboard.press("Control+A")
        check("after dictation the cursor is in the box and the old words are selected, ready to be replaced",
              page7.evaluate("(() => { const b = document.getElementById('heard'); return document.activeElement === b"
                             " && b.selectionStart === 0 && b.selectionEnd === b.value.length; })()"))
        page7.keyboard.insert_text("Yes.")                                   # the reply is dictated too
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Kolar') === 0", timeout=5000)
        check("a short dictated reply is sent on its own too, and the answer follows",
              "rain" in page7.inner_text("#card-answer"), page7.inner_text("#card-answer"))
        before = said(page7)
        page7.keyboard.press("Control+A")
        page7.keyboard.type("rain in Mandya")
        page7.wait_for_timeout(1800)
        check("words typed key by key are not sent until Ask is pressed", said(page7) == before
              and "Kolar" in page7.inner_text("#card-answer"))
        page7.keyboard.press("Enter")
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Mandya') === 0")
        check("and typed words are answered at once, as before", page7.locator("#options button").count() == 0)

        # ---- the reply to the app's own question is listened for without a second press ----------------
        page7.evaluate("window.__queue.push({ text: 'Will it rain in Hassan this week?', confidence: 0.9 })")
        page7.click("#mic")
        page7.wait_for_function("document.getElementById('message').textContent.indexOf('Hassan') > 0")
        settle(page7)
        heard_so_far = page7.evaluate("window.__listened.length")
        page7.evaluate("window.__queue.push({ text: 'yes right', confidence: 0.9 })")
        tts_done(page7)                                                      # the app has finished asking aloud
        page7.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Hassan') === 0", timeout=5000)
        check("after the app asks aloud, it listens for the reply by itself and the answer follows",
              page7.evaluate("window.__listened.length") == heard_so_far + 1)
        check("a short reply is listened for until the first pause, a new question through pauses",
              page7.evaluate("window.__continuous.slice(-2)") == [True, False], str(page7.evaluate("window.__continuous")))
        page7.evaluate("window.__queue.push({ text: 'Will it rain in Bidar this week?', confidence: 0.9 })")
        page7.click("#mic")
        page7.wait_for_function("document.getElementById('message').textContent.indexOf('Bidar') > 0")
        settle(page7)
        tts_done(page7)                                                      # listens by itself; nobody speaks
        page7.wait_for_function("window.__spoken.length > %d" % said(page7), timeout=9000)
        settle(page7)
        heard_so_far = page7.evaluate("window.__listened.length")
        tts_done(page7)
        page7.wait_for_timeout(500)
        check("when nothing is heard it does not start listening again on its own",
              page7.evaluate("window.__listened.length") == heard_so_far and page7.get_attribute("#mic", "data-state") == "idle")

        # ---- the page as an app on a phone, and following the language that was spoken -----------------
        page10 = ctx.new_page()
        page10.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page10.on("pageerror", lambda e: errors.append(str(e)))
        page10.goto(base2)
        settle(page10)
        manifest = page10.evaluate("fetch(document.querySelector('link[rel=manifest]').href).then(r => r.json())")
        check("a phone is given what it needs to put the page on its home screen as an app",
              manifest["display"] == "standalone" and manifest["start_url"] == "/"
              and {"192x192", "512x512"} <= {i["sizes"] for i in manifest["icons"]}, str(manifest)[:160])
        page10.click("#lang-en")
        page10.focus("#heard")
        page10.keyboard.insert_text("Mandya ನಲ್ಲಿ ಈ ವಾರ rain ಬರುತ್ತಾ?")       # Kannada and English in one sentence
        page10.wait_for_function("document.getElementById('options').children.length === 2", timeout=5000)
        check("spoken in Kannada on the English page: the app follows, and says the question back in Kannada",
              "ಮಂಡ್ಯ" in page10.inner_text("#message") and page10.get_attribute("#lang-kn", "aria-pressed") == "true"
              and page10.evaluate("document.documentElement.lang") == "kn", page10.inner_text("#message"))
        page10.keyboard.insert_text("ஆம் சரி")                               # the farmer answers in Tamil
        page10.wait_for_function("!document.getElementById('card').hidden", timeout=5000)
        check("the yes comes in Tamil: it is taken as a yes, and the answer is given in Tamil",
              page10.get_attribute("#lang-ta", "aria-pressed") == "true"
              and "மண்டியா" in page10.inner_text("#card-answer"), page10.inner_text("#card-answer")[:120])
        typed("rain in Kolar", page10)
        page10.click("#send")
        page10.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Kolar') === 0")
        check("a question in English on the Tamil page is answered in English, and the page follows",
              page10.get_attribute("#lang-en", "aria-pressed") == "true", page10.inner_text("#card-answer")[:80])
        typed("Kolar", page10)
        page10.click("#send")
        page10.wait_for_function("document.getElementById('message').textContent.length > 0")
        settle(page10)
        check("a single word in Latin letters, such as a place, does not change the language",
              page10.get_attribute("#lang-en", "aria-pressed") == "true")
        typed("Kolar mein tamatar ka bhav kya hai", page10)
        page10.click("#send")
        page10.wait_for_function("document.documentElement.lang === 'hi'", timeout=5000)
        settle(page10)
        check("Hindi in Latin letters (Hinglish) is answered in Hindi", page10.get_attribute("#lang-hi", "aria-pressed")
              == "true", page10.inner_text("#message")[:80])
        shot("23_follows_the_language.png", page10)
        kept = page10.evaluate("""async () => ({
            local: localStorage.length, tab: sessionStorage.length, cookie: document.cookie,
            copies: (await caches.keys()).length, workers: (await navigator.serviceWorker.getRegistrations()).length,
            stores: indexedDB.databases ? (await indexedDB.databases()).length : 0 })""")
        check("after a whole conversation in a browser tab, the browser holds nothing from the app: "
              "no storage, no cookie, no copy of the page, no background worker",
              kept == {"local": 0, "tab": 0, "cookie": "", "copies": 0, "workers": 0, "stores": 0}, str(kept))
        home = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        home.add_init_script(STAND_INS + """
            (() => { const real = window.matchMedia.bind(window);
              window.matchMedia = q => /display-mode:\s*standalone/.test(q) ? { matches: true, media: q,
                addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} } : real(q); })();""")
        page11 = home.new_page()
        page11.goto(base2)
        settle(page11)
        page11.click("#lang-ta")
        page11.reload()
        settle(page11)
        check("on a phone's home screen as an app, it remembers one thing between visits: the language",
              page11.get_attribute("#lang-ta", "aria-pressed") == "true"
              and page11.evaluate("Object.keys(localStorage).join()") == "krishi-voice-lang")
        home.close()

        # ---- sellers nearby: a seller lists by voice on a phone, a buyer fifty metres away sees it --------
        corner = {"latitude": 12.84512, "longitude": 77.66012, "accuracy": 18}
        buyer_at = {"lat": 12.84557, "lon": 77.66012}                       # fifty metres north of the seller
        near_now = lambda: post(base2 + "/api/near", buyer_at)[1]["sellers"]
        stall_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                        geolocation=corner, permissions=["geolocation"])
        stall_ctx.add_init_script(STAND_INS + """
            window.__shared = [];
            navigator.share = data => { window.__shared.push(data.text); return Promise.resolve(); };""")
        page13 = stall_ctx.new_page()
        page13.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page13.on("pageerror", lambda e: errors.append(str(e)))
        page13.goto(base2 + "/?lang=ta")
        settle(page13)
        check("the greeting tells a seller what to say, and the foot of the page links to the buyer's page",
              page13.is_visible("#sell-hint") and "நான் அன்னாசி விற்கிறேன்" in page13.inner_text("#sell-hint")
              and page13.get_attribute("#near-link", "href") == "/near?lang=ta")
        page13.focus("#heard")
        page13.keyboard.insert_text("நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய்")      # dictated, as with Wispr Flow
        page13.wait_for_function("document.getElementById('options').children.length === 2", timeout=5000)
        check("a seller's sentence is said back with what buyers will see, and nothing is listed yet",
              "நீங்கள் அன்னாசி விற்கிறீர்கள், ஒன்று 40 ரூபாய்" in page13.inner_text("#message")
              and page13.locator("#card").is_hidden() and near_now() == [], page13.inner_text("#message"))
        page13.keyboard.insert_text("ஆம் சரி")
        page13.wait_for_function("!document.getElementById('card').hidden", timeout=8000)
        listed = near_now()
        check("after the yes the phone's place goes with it, and the offer is listed for buyers within 2 km",
              len(listed) == 1 and listed[0]["price"]["en"] == "40 rupees each" and 40 < listed[0]["metres"] < 60
              and "2 கி.மீ" in page13.inner_text("#card-answer"), page13.inner_text("#card-answer"))
        check("the card says whose words these are, and offers a way to stop and a way to send it to buyers",
              "உங்கள் சொந்த வார்த்தைகள்" in page13.inner_text("#card-source")
              and page13.inner_text("#options") == "என்னைக் காட்ட வேண்டாம்" and page13.is_visible("#card-share"))
        page13.click("#card-share")
        shared = page13.evaluate("window.__shared")
        check("one press hands the listing to the phone's share sheet, with a walking link to the seller's place",
              len(shared) == 1 and shared[0].startswith("அன்னாசி விற்பனைக்கு, ஒன்று 40 ரூபாய்.")
              and shared[0].endswith("destination=12.84512,77.66012"), str(shared))
        shot("24_seller_listed.png", page13)

        buyer_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                        geolocation={"latitude": buyer_at["lat"], "longitude": buyer_at["lon"]},
                                        permissions=["geolocation"])
        page14 = buyer_ctx.new_page()
        page14.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page14.on("pageerror", lambda e: errors.append(str(e)))
        page14.goto(base2 + "/near?lang=en")
        page14.wait_for_function("document.getElementById('near-note').textContent.length > 20")
        check("the buyer's page shows nothing until the buyer asks for it", page14.locator("#near-list li").count() == 0)
        page14.click("#near-find")
        page14.wait_for_selector("#near-list li")
        row = page14.inner_text("#near-list li")
        check("a buyer fifty metres away sees the seller: item, price, distance, the time it was said, and a way there",
              all(x in row for x in ("Pineapple", "40 rupees each", "about 50 m from you", "Said by the seller at",
                                     "Walk there"))
              and page14.get_attribute("#near-list li a", "href").endswith("destination=12.84512,77.66012"), row)
        check("the buyer is told whose words these are and that the place is not kept",
              "the seller's own words" in page14.inner_text("#near-note")
              and "is not kept" in page14.inner_text("#near-note"))
        shot("25_buyer_sees_seller.png", page14)

        # ---- picking it up with a code: no names, no numbers ---------------------------------------------
        buyer_ctx.grant_permissions(["geolocation", "clipboard-read", "clipboard-write"])
        check("the buyer is asked one thing only, how much, and may leave it empty",
              page14.locator("#near-list input").count() == 1
              and page14.get_attribute("#near-list .amount", "placeholder") == "How much? For example 5")
        page14.fill("#near-list .amount", "3")
        page14.click("#near-list .acts .send")                                # Send someone to pick it up
        page14.wait_for_selector("#near-list .ask.waiting")
        check("the buyer asks for an amount and is given no code yet: the seller has not said yes",
              page14.inner_text("#near-list .ask .told") == "Asked: pineapple, 3. Waiting for the seller to say yes."
              and page14.locator("#near-list .ask .code").count() == 0
              and page14.locator("#near-list input").count() == 0
              and "No name and no phone number is asked for" in page14.inner_text("#near-list .ask .private"),
              page14.inner_text("#near-list .ask"))
        tts_done(page13)                                                      # the seller's phone is quiet again
        page13.wait_for_function("!document.getElementById('stall-asks').hidden", timeout=15000)
        page13.wait_for_function("window.__spoken.some(s => s.text.indexOf('வைத்திருக்க முடியுமா') >= 0)", timeout=15000)
        asked_row = page13.inner_text("#stall-asks-list")
        check("the seller's phone reads the request out, with how much, and shows a yes and a no but no code",
              "ஒரு வாங்குபவர் அன்னாசி, 3 கேட்கிறார்" in asked_row and page13.inner_text("#stall-asks-list .code") == "?"
              and [b.inner_text() for b in page13.locator("#stall-asks-list .answer button").all()] == ["ஆம்", "இல்லை"],
              asked_row)
        shot("25b_seller_is_asked.png", page13)
        tts_done(page13)
        page13.focus("#heard")
        page13.keyboard.insert_text("ஆம் சரி")                               # the seller says yes: dictated, sent on its own
        page13.wait_for_function("document.getElementById('message').textContent.indexOf('வைக்கப்பட்டது: அன்னாசி, 3') >= 0",
                                 timeout=8000)
        page14.wait_for_selector("#near-list .ask .code", timeout=8000)       # only now does the buyer's page hold a code
        code = page14.inner_text("#near-list .ask .code")
        note = page14.input_value("#near-list .ask .note")
        check("after the seller's spoken yes the buyer is given a four-digit code, with no name and no number asked for",
              len(code) == 4 and code.isdigit() and page14.locator("#near-list input").count() == 0
              and page14.inner_text("#near-list .ask .wants").lower() == "pineapple, 3"
              and "No name and no phone number is asked for" in page14.inner_text("#near-list .ask .private"), code)
        check("for someone who is sent there is a note to hand them: the item, the place, the code, and that poor "
              "fruit is to be refused", "Pick up pineapple" in note and "Say the code %s" % code in note
              and "destination=12.84512,77.66012" in note and "If it is not good, do not take it." in note
              and "does not book or pay a rider" in page14.inner_text("#near-list .ask .rider"), note)
        page14.click("#near-list .ask .copy")
        page14.wait_for_function("document.querySelector('#near-list .ask .copy').textContent === 'Copied'")
        check("one press copies the note for the rider", page14.evaluate("navigator.clipboard.readText()") == note)
        shot("26_buyer_code.png", page14)
        page13.click("#replay")                     # the yes was dictated: the seller taps Play to hear the code
        page13.wait_for_function("x => window.__spoken.some(s => s.text.indexOf(x) >= 0)", arg=" ".join(code),
                                 timeout=15000)
        page13.wait_for_function("x => document.querySelector('#stall-asks-list .code').textContent === x", arg=code,
                                 timeout=15000)
        said_code = page13.evaluate("x => window.__spoken.filter(s => s.text.indexOf(x) >= 0).length", " ".join(code))
        check("the seller's phone shows the same code and reads it out once, digit by digit, and learns nothing else "
              "of the buyer", said_code == 1 and page13.inner_text("#stall-asks-list .code") == code
              and "சொல்பவரிடம் கொடுங்கள்" in page13.inner_text("#stall-asks-list")
              and "சுமார் 50 மீட்டர் தொலைவில்" in page13.inner_text("#stall-asks-list"),
              page13.inner_text("#stall-asks"))
        shot("27_seller_hears_code.png", page13)
        page14.click("#near-list .ask .refused")                              # the picker looked, and did not take it
        page14.wait_for_selector("#near-list .ask .done")
        check("whoever picks it up may refuse poor fruit, and the buyer's page records it",
              page14.inner_text("#near-list .ask .done") == "Marked as not taken because the quality was not good. "
              "The seller has been told." and page14.locator("#near-list .ask .ends").count() == 0)
        tts_done(page13)
        page13.wait_for_function("document.getElementById('stall-asks-list').textContent.indexOf('தரம் சரியில்லை') >= 0",
                                 timeout=15000)
        check("and the seller is told that it was not taken, and why",
              page13.locator("#stall-asks-list li.settled").count() == 1)
        page14.fill("#near-text", "mango")
        page14.wait_for_function("!document.getElementById('near-none').hidden", timeout=5000)
        check("asked for something no one near has listed, the page says so plainly",
              page14.inner_text("#near-none") == "No seller within 2 km of you has listed mango."
              and page14.locator("#near-list li").count() == 0)
        page14.fill("#near-text", "அன்னாசி")                                  # the buyer may ask in any of the four
        page14.wait_for_selector("#near-list li")
        page14.click("#near-lang button[data-lang=kn]")
        check("the buyer's page works in the four languages", "ಅನಾನಸ್" in page14.inner_text("#near-list li")
              and "ಸುಮಾರು 50 ಮೀಟರ್" in page14.inner_text("#near-list li")
              and page14.inner_text("#near-find") == "ನನ್ನ ಹತ್ತಿರದವರನ್ನು ತೋರಿಸಿ", page14.inner_text("#near-list li"))
        kept = page14.evaluate("""async () => ({ local: localStorage.length, tab: sessionStorage.length,
            cookie: document.cookie, address: location.search, copies: (await caches.keys()).length })""")
        check("the buyer's page keeps nothing in the browser, and the buyer's place is not in the address",
              kept == {"local": 0, "tab": 0, "cookie": "", "address": "?lang=en", "copies": 0}, str(kept))
        page13.click("#options button")                                       # the seller: Stop showing me
        page13.wait_for_function("document.getElementById('message').textContent.indexOf('காட்டப்பட மாட்டீர்கள்') >= 0")
        check("Stop showing me takes the seller off the buyers' list at once", near_now() == [])
        buyer_ctx.close()
        stall_ctx.close()

        blind_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        blind_ctx.add_init_script(STAND_INS)
        page15 = blind_ctx.new_page()
        page15.on("pageerror", lambda e: errors.append(str(e)))
        page15.goto(base2 + "/?lang=en")
        settle(page15)
        page15.focus("#heard")
        page15.keyboard.insert_text("I am selling pineapple, 40 rupees each")
        page15.wait_for_function("document.getElementById('options').children.length === 2", timeout=5000)
        page15.click("#options button")                                       # Yes, on a phone that gives no place
        page15.wait_for_function("document.getElementById('message').textContent.indexOf('needs your location') >= 0",
                                 timeout=20000)
        check("a yes from a phone that will not say where it is lists nothing, and the app says why",
              near_now() == [] and page15.locator("#card").is_hidden()
              and "Please allow location on this phone" in page15.inner_text("#message"), page15.inner_text("#message"))
        blind_ctx.close()

        # ---- the backend-analysis page: a separate link, the farmer's page stays clean -------------------
        link = page7.get_attribute("#analysis-link", "href")
        check("the farmer's page has one link to the backend analysis, carrying the id of this conversation",
              link.startswith("/analysis?session=") and len(link) > 25
              and page7.get_attribute("#analysis-link", "target") == "_blank"
              and page7.inner_text("#analysis-link") == "Backend analysis", link)
        wide = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        page9 = wide.new_page()
        page9.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page9.on("pageerror", lambda e: errors.append(str(e)))
        page9.goto(base2 + link)
        page9.wait_for_function("document.querySelectorAll('#a-turns tbody tr').length > 0")
        rows = page9.locator("#a-turns tbody tr").count()
        tiles = [int(x) for x in page9.locator("#a-tiles b").all_inner_texts()]
        check("the analysis page lists every turn of that conversation, the opening included, and counts the rest",
              rows == tiles[0] + 1 and rows >= 9 and sum(tiles[1:]) == tiles[0]
              and "Page opened" in page9.locator("#a-turns tbody tr").last.inner_text(),
              "%d rows, tiles %s" % (rows, tiles))
        check("the newest turn is laid out in five steps: came in, read as, rule, what the app did, source",
              page9.locator("#a-steps > li").count() == 5
              and page9.inner_text("#a-step-title") == "Turn %d, step by step" % rows
              and page9.locator("#a-trail li").count() > 0, page9.inner_text("#a-step-title"))
        check("it says what is switched on, and that no language model is in the answer path",
              all(x in page9.inner_text("#a-setup") for x in ("none", "not set: the browser listens",
                                                              "not set: prices come from the dated file",
                                                              "2026-12-04", "6 services, 31 districts, 55 crops")))
        page9.locator("#a-turns tbody tr", has_text="tomato price in Kolar").first.click()
        check("a click on a turn shows that turn: the typed price question, its rule, and the report's own row",
              page9.inner_text("#a-step-title") == "Turn 2, step by step"
              and all(x in page9.inner_text("#a-steps") for x in ("Typed", "Mandi price, Kolar, tomato", "clear",
                                                                  "Answered from a source", "Mulbagal APMC", "800"))
              and page9.locator("#a-follow").is_visible(), page9.inner_text("#a-steps")[:300])
        shot("22_backend_analysis.png", page9)
        page9.click("#a-follow")
        check("and one press goes back to following the newest turn",
              page9.inner_text("#a-step-title") == "Turn %d, step by step" % rows and page9.locator("#a-follow").is_hidden())
        typed("ಮಂಡ್ಯದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು", page7)
        page7.click("#send")
        page9.wait_for_function("document.querySelectorAll('#a-turns tbody tr').length === %d" % (rows + 1), timeout=8000)
        check("a new turn on the farmer's page appears on the analysis page by itself",
              page9.inner_text("#a-step-title") == "Turn %d, step by step" % (rows + 1))
        typed('<img src=x onerror="window.__ran=1"> rain in Kolar', page7)
        page7.click("#send")
        page9.wait_for_function("document.querySelectorAll('#a-turns tbody tr').length === %d" % (rows + 2), timeout=8000)
        check("words a visitor typed are shown as text on the analysis page, never run as markup",
              page9.locator("#a-main img").count() == 0 and "<img" in page9.inner_text("#a-turns")
              and page9.evaluate("window.__ran === undefined"))
        page7.click("#judge-toggle")
        shown = page7.locator("#judge").is_visible()
        page7.reload()
        settle(page7)
        check("the judge panel does not stay on: after it was opened, the page still opens clean next time",
              shown and page7.locator("#judge").is_hidden())
        page9.goto(base2 + "/analysis")
        page9.wait_for_function("!document.getElementById('a-empty').hidden")
        check("opened with no conversation named, it shows none and says how to open it",
              "No conversation chosen" in page9.inner_text("#a-empty") and page9.locator("#a-main").is_hidden())
        wide.close()

        # ---- the microphone button listening through Wispr Flow (a stand-in takes Flow's place) ---------
        browser2 = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx2 = browser2.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        ctx2.add_init_script(STAND_INS + FAKE_MIC)
        page8 = ctx2.new_page()
        page8.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page8.on("pageerror", lambda e: errors.append(str(e)))
        page8.goto(base3)
        settle(page8)
        check("with a Flow key on the server, the page says the button listens through Wispr Flow",
              page8.inner_text("#flow-hint") == "ಮೈಕ್ ಬಟನ್ Wispr Flow ಮೂಲಕ ಕೇಳುತ್ತದೆ.", page8.inner_text("#flow-hint"))
        page8.click("#mic")
        page8.wait_for_function("document.getElementById('options').children.length === 2", timeout=15000)
        first = fake_flow.requests[0] if fake_flow.requests else None
        seconds = check_wav(base64.b64decode(first["body"]["audio"])) if first else 0
        check("one press: the page records, hears the voice stop, and sends 16 kHz sound to Flow for Kannada",
              bool(first) and first["body"]["language"] == ["kn", "hi", "en"] and 0.5 < seconds < 5
              and first["headers"]["Authorization"] == "Bearer TEST-KEY", "%.2f s" % seconds)
        check("Flow is handed the app's own names: services, 31 districts, 55 crops",
              bool(first) and all(x in first["body"]["context"]["dictionary_context"]
                                  for x in ("ಕೋಲಾರ", "ಟೊಮೆಟೊ", "ಪಿಎಂ ಕಿಸಾನ್ ಹಣ")))
        check("what Flow wrote is said back before any price is given",
              "ಕೋಲಾರ ಜಿಲ್ಲೆಯಲ್ಲಿ ಟೊಮೆಟೊ" in page8.inner_text("#message") and page8.locator("#card").is_hidden()
              and page8.input_value("#heard") == "ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು", page8.inner_text("#message"))
        fake_flow.text = "ಹೌದು ಸರಿ"
        tts_done(page8)                                                      # it listens for the reply by itself
        page8.wait_for_function("!document.getElementById('card').hidden", timeout=15000)
        second = fake_flow.requests[1] if len(fake_flow.requests) > 1 else None
        check("the reply is heard through Flow with the yes and no words first and the app's question as context",
              bool(second) and second["body"]["context"]["dictionary_context"][0] == "ಹೌದು"
              and "ಟೊಮೆಟೊ" in second["body"]["context"]["conversation"]["messages"][0]["content"]
              and page8.evaluate("window.__mics") == 2)
        check("and the answer is the dated report", "800" in page8.inner_text("#card-answer")
              and "Mulbagal APMC" in page8.inner_text("#card-rows"), page8.inner_text("#card-answer"))
        shot("21_heard_by_wispr_flow.png", page8)
        settle(page8)
        fake_flow.fail = urllib.error.URLError("test: Flow is out of reach")
        page8.click("#mic")
        page8.wait_for_function("!document.getElementById('notice').hidden", timeout=15000)
        settle(page8)
        check("if Flow cannot be reached the page says so and goes back to the browser's own listening",
              "Wispr Flow ಸಿಗುತ್ತಿಲ್ಲ" in page8.inner_text("#notice") and "ಕರ್ಸರ್" in page8.inner_text("#flow-hint"))
        page8.evaluate("window.__queue.push({ text: 'ಮಂಡ್ಯದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ', confidence: 0.9 })")
        page8.click("#mic")
        page8.wait_for_function("document.getElementById('message').textContent.indexOf('ಮಂಡ್ಯ') >= 0", timeout=8000)
        check("the next press is heard by the browser, and no key ever reached the page",
              page8.evaluate("window.__listened.length") == 1 and "TEST-KEY" not in page8.content())
        fake_flow.fail, fake_flow.text, fake_flow.language = None, "Will it rain in Mysuru this week", "en"
        page12 = ctx2.new_page()
        page12.on("pageerror", lambda e: errors.append(str(e)))
        page12.goto(base3)
        settle(page12)
        page12.click("#mic")
        page12.wait_for_function("document.getElementById('options').children.length === 2", timeout=15000)
        check("Flow says the farmer spoke English on the Kannada page: the page follows Flow and says the "
              "question back in English", page12.get_attribute("#lang-en", "aria-pressed") == "true"
              and page12.inner_text("#message").startswith("I understood this:")
              and "Mysuru" in page12.inner_text("#message"), page12.inner_text("#message"))
        browser2.close()

        # ------------------------------------------------------------ Wispr Flow first, with the round button
        # KRISHI_MIC=flow: the big round button is Wispr Flow's; the browser's own listening is a small mic in the
        # box, to compare the two. (The default is the phone page, checked further down.)
        server4 = make_server("127.0.0.1", 0, App(talk2, mic="flow"))
        threading.Thread(target=server4.serve_forever, daemon=True).start()
        base4 = "http://127.0.0.1:%d" % server4.server_address[1]
        ctx4 = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        ctx4.add_init_script(STAND_INS)
        flow = ctx4.new_page()
        flow.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        flow.on("pageerror", lambda e: errors.append(str(e)))
        flow.goto(base4 + "/?lang=en")
        flow.wait_for_function("document.getElementById('mic-label').textContent.length > 0 "
                               "&& document.getElementById('mic').dataset.state === 'idle'")
        shown = lambda sel: flow.evaluate("s => getComputedStyle(document.querySelector(s)).display !== 'none'", sel)
        check("the demo page puts Wispr Flow first: the big button carries the Flow mark, the line under it says so",
              flow.evaluate("document.body.classList.contains('flow-first')") and shown("#mic .wave-icon")
              and not shown("#mic .mic-icon") and flow.inner_text("#ears") == "Big button: Wispr Flow. Small mic in "
              "the box: the browser's own speech recognition, to compare.", flow.inner_text("#ears"))
        check("the big button and the Wispr Flow lines are in Wispr Flow's lavender",
              flow.evaluate("getComputedStyle(document.getElementById('mic')).backgroundColor") == "rgb(240, 215, 255)"
              and flow.evaluate("getComputedStyle(document.getElementById('ears')).backgroundColor")
              == "rgb(240, 215, 255)", flow.evaluate("getComputedStyle(document.getElementById('mic')).backgroundColor"))
        check("the cursor starts in the box where Flow types, and the button says which key starts Flow",
              flow.evaluate("document.activeElement.id") == "heard"
              and flow.inner_text("#mic-label") == "Now hold your Wispr Flow key and speak"
              and flow.get_attribute("#mic", "data-ready") == "1", flow.inner_text("#mic-label"))
        flow.evaluate("document.getElementById('heard').blur()")
        away = flow.inner_text("#mic-label")
        flow.click("#mic")
        check("pressing the round button puts the cursor back in the box and never starts the browser's listening",
              away == "Speak with Wispr Flow" and flow.evaluate("document.activeElement.id") == "heard"
              and flow.evaluate("window.__listened.length") == 0, away)
        flow.keyboard.insert_text("Will it rain in Kolar this week?")       # Wispr Flow types it in one step
        flow.wait_for_function("document.getElementById('options').children.length === 2", timeout=5000)
        check("a question dictated with Wispr Flow is sent on its own and said back, marked as Flow's",
              flow.inner_text("#message").startswith("I understood this: you want the rain forecast")
              and "flow-mark" in (flow.get_attribute("#heard-by", "class") or "")
              and "flow-mark" in (flow.get_attribute("#card-heard", "class") or ""), flow.inner_text("#message"))
        flow.keyboard.insert_text("Yes.")
        flow.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Kolar') === 0", timeout=5000)
        flow.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
        check("the dictated yes brings the answer; the browser never listened, and the cursor waits in the box",
              "rain" in flow.inner_text("#card-answer") and flow.evaluate("window.__listened.length") == 0
              and flow.evaluate("document.activeElement.id") == "heard", flow.inner_text("#card-answer"))
        trace = flow.inner_text("#card-trace") if flow.locator("#card-trace").is_visible() else ""
        check("the answer card shows the route it took: what was found, the service chosen, the source, the answer",
              all(x in trace for x in ("DETECTED", "Kolar", "\u201crain\u201d", "SELECTED", "Weather and rain",
                                       "SOURCE", "Open-Meteo", "ANSWER")) and "from earlier" not in trace, trace)
        shot("29_route_trace.png", flow)
        flow.keyboard.type("And tomorrow?")
        flow.keyboard.press("Enter")
        flow.wait_for_function("document.getElementById('card-trace').textContent.indexOf('from earlier') > 0",
                               timeout=8000)
        trace = flow.inner_text("#card-trace")
        check("on a follow-up, the district and the service handed on from the last question say so",
              "Kolar \u00b7 from earlier" in trace and "Weather and rain \u00b7 from earlier" in trace, trace)
        check("the small browser mic sits in the box, and no promo link is on the page",
              flow.locator("#browser-mic").is_visible() and flow.inner_text("#browser-mic") == "Browser mic"
              and flow.locator("#get-flow").count() == 0, flow.inner_text("#browser-mic"))
        flow.evaluate("x => window.__queue.push(x)", {"text": "Will it rain in Mandya this week?", "confidence": 0.9})
        flow.click("#browser-mic")
        flow.wait_for_function("document.getElementById('options').children.length === 2", timeout=8000)
        check("the small mic listens with the browser's own speech recognition; the big Wispr Flow button stays as it is",
              flow.evaluate("window.__listened.length") == 1 and flow.inner_text("#mic-label") != "Listening. Press to stop"
              and flow.inner_text("#heard-by").startswith("Written down by this browser"), flow.inner_text("#heard-by"))
        flow.evaluate("x => window.__queue.push(x)", {"text": "no", "confidence": 0.9})
        flow.evaluate("window.__utterance && window.__utterance.onend && window.__utterance.onend()")  # said back
        flow.wait_for_function("window.__listened.length === 2", timeout=8000)       # the reply, heard the same way
        flow.wait_for_function("document.getElementById('mic').dataset.state === 'idle' "
                               "&& document.getElementById('browser-mic').dataset.state === 'idle'", timeout=8000)
        panel = flow.inner_text("#compare") if flow.locator("#compare").is_visible() else ""
        check("once both were used, the side-by-side panel shows each spoken question and how far the app got",
              "1 of 1 spoken question understood the first time" in panel and "0 of 1 spoken question" in panel
              and "Will it rain in Kolar this week?" in panel and "Said back, but the farmer said no" in panel, panel)
        shot("28_wispr_flow_first.png", flow)
        flow.goto(base4 + "/?lang=en&mic=both")
        flow.wait_for_function("document.getElementById('mic-label').textContent.length > 0 "
                               "&& document.getElementById('mic').dataset.state === 'idle'")
        check("?mic=both brings the browser's listening back behind the round button",
              not flow.evaluate("document.body.classList.contains('flow-only')") and shown("#mic .mic-icon")
              and flow.inner_text("#mic-label") == "Press and speak", flow.inner_text("#mic-label"))
        # ---- the reading voice: a young Indian woman's voice, at normal speed
        flow.goto(base4 + "/?lang=en")
        flow.wait_for_function("document.getElementById('mic').dataset.state === 'idle' && window.krishiVoices")
        flow.evaluate("window.__voices = [{ lang: 'en-IN', name: 'Rishi' }, { lang: 'hi-IN', name: 'Google हिन्दी', "
                      "localService: false }, { lang: 'hi-IN', name: 'Lekha' }, { lang: 'kn-IN', name: 'Soumya' }, "
                      "{ lang: 'ta-IN', name: 'Vani' }]")
        chosen = flow.evaluate("window.krishiVoices()")
        check("answers are read by Indian women's voices; English only by an English voice (Rishi here), never Lekha",
              chosen == {"kn": "Soumya (kn-IN)", "hi": "Lekha (hi-IN)", "ta": "Vani (ta-IN)", "en": "Rishi (en-IN)"},
              str(chosen))
        flow.evaluate("window.__voices = [{ lang: 'hi-IN', name: 'Lekha' }, { lang: 'en-US', name: 'Samantha' }]")
        check("with no Indian English voice at all, English is read by another English voice, not a Hindi one",
              flow.evaluate("window.krishiVoices().en") == "Samantha (en-US)", flow.evaluate("window.krishiVoices().en"))
        told = flow.evaluate("[window.krishiLanguageOf('What is the price of tomato in Kolar?'), "
                             "window.krishiLanguageOf('Kolar tomato price'), "
                             "window.krishiLanguageOf('Kolar mein tamatar ka bhav kya hai'), "
                             "window.krishiLanguageOf('Yes'), window.krishiLanguageOf('Mulbagal'), "
                             "window.krishiLanguageOf('ಕೋಲಾರ ಟೊಮೆಟೊ ಬೆಲೆ')]")
        check("Latin letters: English and Hinglish are told apart; one word, a yes or a place, decides nothing",
              told == ["en", "en", "hi", None, None, "kn"], str(told))
        flow.evaluate("window.__voices = [{ lang: 'en-IN', name: 'Rishi' }, { lang: 'hi-IN', name: 'Lekha' }, "
                      "{ lang: 'kn-IN', name: 'Soumya' }]")
        flow.evaluate("window.__voices.push({ lang: 'en-IN', name: 'Veena' })")
        check("with Veena on the device, English is read by Veena", flow.evaluate("window.krishiVoices().en") ==
              "Veena (en-IN)", flow.evaluate("window.krishiVoices().en"))
        flow.click("#replay")
        read = flow.evaluate("window.__spoken[window.__spoken.length - 1]")
        check("the answer is read at normal speed, a little higher than the voice's own pitch",
              read["voice"] == "Veena" and read["rate"] == 1 and abs(read["pitch"] - 1.08) < 0.001, str(read))
        # ------------------------------------------------------------ the voice service router: many customers
        # The same page and the same rules serve every customer; only the config differs. The demo customers are in
        # customers/; the setup page makes one more, kept in this browser.
        router = ctx4.new_page()
        router.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        router.on("pageerror", lambda e: errors.append(str(e)))
        router.goto(base4 + "/?lang=en")
        router.wait_for_selector("#customers:not([hidden]) .customer")
        router.wait_for_function("document.getElementById('message').textContent.length > 0")
        names = router.eval_on_selector_all("#customer-list .customer", "els => els.map(e => e.textContent)")
        pressed = router.eval_on_selector_all("#customer-list .customer[aria-pressed='true']",
                                              "els => els.map(e => e.textContent)")
        check("one voice engine, many customers: Krishi Voice first, then the five demo customers, and Set up your own",
              names == ["Krishi Voice", "Chiguru Crop Care", "Mungaru FPO", "Hanate Microfinance", "Tejas Nutrition", "Shefa Nutrition"]
              and pressed == ["Krishi Voice"] and router.inner_text("#setup-link") == "Set up your own", str(names))
        router.click("#customer-list .customer >> text=Chiguru Crop Care")
        router.wait_for_function("document.getElementById('message').textContent.indexOf('Chiguru Crop Care') >= 0")
        check("a tap on a customer: its name, what it is, that it is made up, its greeting, and ?customer= in the address",
              router.inner_text("#title") == "Chiguru Crop Care" and router.inner_text("#tagline") ==
              "Agri-input company helpline" and router.inner_text("#made-up").startswith("Demo customer:")
              and "customer=chiguru" in router.url and not router.locator("#near-link").is_visible(),
              router.inner_text("#title") + " | " + router.url)
        router.click("#heard")
        router.keyboard.insert_text("My cotton leaves are curling")                # as the Wispr Flow app types it
        router.wait_for_function("document.getElementById('options').children.length === 2", timeout=8000)
        check("a question dictated with Wispr Flow is said back in the customer's own words before any answer",
              router.inner_text("#message") == "I understood this: the leaves of your cotton are curling. Is that "
              "right? Say yes or no." and router.locator("#card").is_hidden(), router.inner_text("#message"))
        router.keyboard.insert_text("Yes.")
        router.wait_for_function("document.getElementById('card-service').textContent.indexOf('Agronomist') === 0 "
                                 "&& !document.getElementById('card').hidden", timeout=8000)
        trace = router.inner_text("#card-trace")
        check("the yes brings the knowledge-base answer, with its route: the article, the words, the service, the source",
              all(x in trace for x in ("Leaf curl in cotton", "\u201ccurling\u201d", "\u201ccotton\u201d",
                                       "Agronomist: pests and diseases", "Chiguru Crop Care knowledge base"))
              and "whiteflies" in router.inner_text("#card-answer"), trace)
        check("the answer offers a request by voice, with Yes and No",
              router.inner_text("#message") == "Shall I book a field visit by our agronomist? Say yes or no."
              and router.eval_on_selector_all("#options button", "els => els.map(e => e.textContent)") == ["Yes", "No"],
              router.inner_text("#message"))
        for said, next_line in (("Yes", "Which village is the field in?"), ("Oorukere", "Which crop is it?"),
                                ("cotton", "I will book a field visit to Oorukere, for cotton.")):
            router.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
            router.keyboard.insert_text(said)
            router.wait_for_function("t => document.getElementById('message').textContent.indexOf(t) === 0",
                                     arg=next_line, timeout=8000)
        check("each detail is asked for and taken down by voice, then the whole request is said back",
              router.inner_text("#remembered") == "I remember: Field visit request, Village: Oorukere, Crop: cotton",
              router.inner_text("#remembered"))
        router.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
        router.keyboard.insert_text("yes")
        router.wait_for_function("document.getElementById('card-service').textContent === 'Field visit request'",
                                 timeout=8000)
        check("the yes books it: a request number, and the card says these are the caller's words and, here, a demo",
              re.match(r"Booked\. Your request number is CCC-\d{4}\.", router.inner_text("#card-answer")) is not None
              and "sent nowhere" in router.inner_text("#card-source"), router.inner_text("#card-answer"))
        shot("30_router_request.png", router)
        router.click("#customer-list .customer >> text=Hanate Microfinance")
        router.wait_for_function("document.getElementById('message').textContent.indexOf('press 1 or 2') >= 0")
        router.click("#lang-hi")
        router.click("#heard")
        router.keyboard.insert_text("इस महीने किस्त भरना मुश्किल है")
        router.wait_for_function("document.getElementById('options').children.length === 2", timeout=8000)
        check("in Hindi, the microfinance helpline says the question back in Hindi: no Press 1, Press 2",
              router.inner_text("#message").startswith("मैंने यह समझा: इस बार किस्त भरना मुश्किल है।"),
              router.inner_text("#message"))
        router.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
        router.keyboard.insert_text("हाँ")
        router.wait_for_function("document.getElementById('card-service').textContent === 'इस बार भरना मुश्किल'",
                                 timeout=8000)
        check("the Hindi answer says not to borrow from a moneylender, and offers a loan officer's visit",
              "साहूकार" in router.inner_text("#card-answer")
              and router.inner_text("#message").startswith("क्या लोन अधिकारी को आपसे मिलने भेजें?"),
              router.inner_text("#message"))
        router.click("#lang-en")
        router.click("#customer-list .customer >> text=Mungaru FPO")
        router.wait_for_function("document.getElementById('message').textContent.indexOf('Mungaru') >= 0")
        router.click("#heard")
        router.keyboard.type("What is today's ragi price?")
        router.keyboard.press("Enter")
        router.wait_for_function("document.getElementById('card-service').textContent === \"Today's buying price\"",
                                 timeout=8000)
        check("a typed question is answered at once, as on Krishi Voice: the caller has already seen the words",
              "5,250 rupees a quintal" in router.inner_text("#card-answer"), router.inner_text("#card-answer"))
        router.click("#judge-toggle")
        facts = router.inner_text("#judge-facts")
        check("judge mode shows the router's own lede, its ranking, and the customer the sentence was read for",
              router.inner_text("#judge-lede").startswith("For testers and judges. This customer is a config, not code")
              and "Today's buying price" in facts and "Customer: Mungaru FPO" in facts, facts[:300])
        router.click("#judge-toggle")
        router.click("#customer-list .customer >> text=Tejas Nutrition")
        router.wait_for_function("document.getElementById('message').textContent.indexOf('Tejas') >= 0")
        router.click("#heard")
        router.keyboard.type("I have carrots to sell today")
        router.keyboard.press("Enter")
        router.wait_for_function("document.getElementById('card-service').textContent === 'Sell us your fresh produce'",
                                 timeout=8000)
        check("a farmer with fresh produce to sell is answered at once and offered a pickup by voice",
              "within the last two days" in router.inner_text("#card-answer")
              and router.inner_text("#message") == "Shall I book a pickup for your produce? Say yes or no.",
              router.inner_text("#message"))
        # ---- the setup page: a customer of one's own, from a pasted list of questions and answers
        router.goto(base4 + "/setup")
        router.wait_for_selector("#start-from button >> nth=3")
        router.click("#start-from [data-start='blank']")
        router.fill("#f-name", "Sahakari Dairy")
        router.fill("#f-kind", "Dairy cooperative helpline")
        router.click("#add-service")                          # a blank customer starts with no service
        router.fill("#services li:nth-child(1) label:nth-of-type(1) input", "Milk payments")
        router.fill("#services li:nth-child(1) label:nth-of-type(2) input", "payment, money, paid")
        router.fill("#services li:nth-child(1) label:nth-of-type(3) textarea",
                    "Milk payments go to your bank account every 10 days.")
        router.fill("#paste-faq", "Q: Where is the collection centre?\nA: Next to the bus stand, open 6 to 9 in the "
                                  "morning.\n\nQ: How much is the cattle feed?\nA: 1,250 rupees for a 50 kilo bag.")
        router.click("#add-faq")
        router.fill("#w-name", "Vet visit")
        router.fill("#w-asks", "Village: Which village are you in?\nAnimal: Which animal is unwell?")
        router.fill("#f-try", "My milk payment has not come\nWhere is the collection centre?")
        router.click("#check")
        router.wait_for_selector("#result:not([hidden])")
        result = router.inner_text("#result")
        check("the setup page turns pasted questions and answers into a knowledge base, and the check says where each "
              "test question goes", result.startswith("Ready: Sahakari Dairy. 2 services, 2 articles")
              and "Goes to Milk payments" in result and "Goes to Where is the collection centre" in result
              and router.input_value("#articles li:nth-child(2) label:nth-of-type(2) input") == "cattle, feed", result)
        shot("31_setup_page.png", router)
        router.click("#talk")
        router.wait_for_url("**/?customer=custom")
        router.wait_for_function("document.getElementById('message').textContent.indexOf('Sahakari Dairy') >= 0")
        check("Talk to it opens the voice page with the new customer, kept in this browser and named in the row",
              router.inner_text("#title") == "Sahakari Dairy" and router.inner_text("#made-up") ==
              "Set up on the setup page, in this browser." and "Sahakari Dairy" in router.eval_on_selector_all(
                  "#customer-list .customer[aria-pressed='true']", "els => els.map(e => e.textContent)"),
              router.inner_text("#title"))
        router.click("#heard")
        router.keyboard.type("How much is the cattle feed?")
        router.keyboard.press("Enter")
        router.wait_for_function("document.getElementById('card-answer').textContent.indexOf('1,250') === 0",
                                 timeout=8000)
        check("the new customer answers from its own knowledge base, under its help desk, with no new code",
              router.inner_text("#card-service") == "Sahakari Dairy help desk"
              and "Sahakari Dairy knowledge base" in router.inner_text("#card-source"), router.inner_text("#card-source"))
        router.fill("#heard", "")                          # a second click in the box puts the cursor in the words
        router.keyboard.type("My milk payment has not come")
        router.keyboard.press("Enter")
        router.wait_for_function("document.getElementById('card-service').textContent === 'Milk payments'", timeout=8000)
        check("its own request is offered after its own answer",
              router.inner_text("#message") == "Shall I take a request for Vet visit? Say yes or no.",
              router.inner_text("#message"))
        shot("32_router_own_customer.png", router)
        # ---- as on stage: a customer made from nothing but a name and pasted questions, then asked by voice
        router.goto(base4 + "/setup")
        router.wait_for_selector("#start-from button >> nth=3")
        router.click("#clear")
        router.fill("#f-name", "Sahakari Dairy")
        router.fill("#paste-faq", "Q: When is the milk payment made?\nA: Every 10 days, to the bank account on your "
                                  "member card.\n\nQ: Where is the collection centre?\nA: Next to the bus stand.")
        router.click("#add-faq")
        router.click("#talk")
        router.wait_for_url("**/?customer=custom")
        router.wait_for_function("document.getElementById('message').textContent.indexOf('Sahakari Dairy') >= 0")
        router.click("#heard")
        router.keyboard.insert_text("When is the milk payment made?")
        router.wait_for_function("document.getElementById('options').children.length === 2", timeout=8000)
        said = router.inner_text("#message")
        router.wait_for_function("document.getElementById('mic').dataset.state === 'idle'")
        router.keyboard.insert_text("Yes")
        router.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Every 10 days') === 0",
                                 timeout=8000)
        check("as on stage: a name and two pasted questions make a customer that is asked by voice, says the question "
              "back as asked, and answers after a yes", said == "I understood this: you asked, when is the milk "
              "payment made. Is that right? Say yes or no." and router.inner_text("#card-service") ==
              "Sahakari Dairy help desk", said)
        router.click("#customer-list .customer.first")
        router.wait_for_function("document.getElementById('title').textContent === 'Krishi Voice'")
        check("back to Krishi Voice: its own title, its sellers link, and no customer in the address",
              "customer=" not in router.url and router.locator("#near-link").is_visible()
              and router.locator("#made-up").is_hidden(), router.url)
        router.close()
        ctx4.close()
        server4.shutdown()

        # ------------------------------------------------------------ the phone page (the default)
        # No KRISHI_MIC: the page made to be shown from a phone. Wispr Flow's keyboard is the way to speak, so there is
        # no microphone button; a globe key in the box points to the Flow keyboard. The speaker plays and stops.
        server5 = make_server("127.0.0.1", 0, App(talk2))
        threading.Thread(target=server5.serve_forever, daemon=True).start()
        base5 = "http://127.0.0.1:%d" % server5.server_address[1]
        iphone = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
                  "Version/18.0 Mobile/15E148 Safari/604.1")
        ctx5 = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                                   has_touch=True, user_agent=iphone)
        ctx5.add_init_script(STAND_INS)
        phone = ctx5.new_page()
        phone.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        phone.on("pageerror", lambda e: errors.append(str(e)))
        phone.goto(base5 + "/?lang=en")
        phone.wait_for_function("document.getElementById('message').textContent.length > 0 "
                                "&& document.body.classList.contains('keyboard')")
        read_count = lambda: phone.evaluate("window.__spoken.length")    # how many times the page has read aloud
        seen = lambda sel: phone.evaluate("s => { const n = document.querySelector(s); return !!n && !n.hidden "
                                          "&& n.getClientRects().length > 0; }", sel)
        check("the phone page has no microphone button: no round button, no browser mic, and a globe key in the box",
              not seen("#mic") and not seen("#browser-mic") and seen("#globe")
              and "Wispr Flow" in phone.inner_text("#globe"), str([seen("#mic"), seen("#browser-mic"), seen("#globe")]))
        check("the greeting does not ask for a button press", phone.inner_text("#message").endswith(
              "Tell me your problem. Say it, or type it in the box."), phone.inner_text("#message"))
        check("the top says which language the page is in; the four languages to set by hand are at the foot",
              phone.inner_text("#lang-now") == "English" and phone.locator("footer .lang #lang-kn").count() == 1
              and phone.inner_text("#lang-label") == "The page changes to the language you speak in.",
              phone.inner_text("#lang-now"))
        check("nothing on the phone page is wider than the phone",
              phone.evaluate("document.documentElement.scrollWidth") <= 390,
              str(phone.evaluate("document.documentElement.scrollWidth")))
        phone.evaluate("document.getElementById('heard').blur()")
        check("out of the box, the line under it says how to reach Wispr Flow on a phone",
              phone.inner_text("#flow-hint").startswith("Wispr Flow: tap the box, hold 🌐 on the keyboard"),
              phone.inner_text("#flow-hint"))
        phone.click("#globe")
        check("the globe key puts the cursor in the box and says: switch to the Wispr Flow keyboard and tap its mic",
              phone.evaluate("document.activeElement.id") == "heard"
              and phone.inner_text("#flow-hint") == "Now switch to the Wispr Flow keyboard (🌐) and tap its mic"
              and phone.evaluate("document.getElementById('flow-chip').classList.contains('nudge')")
              and phone.evaluate("window.__listened.length") == 0, phone.inner_text("#flow-hint"))
        before5 = read_count()
        phone.keyboard.insert_text("Will it rain in Kolar this week?")         # the Flow keyboard types it in one step
        phone.wait_for_function("document.getElementById('options').children.length === 2", timeout=5000)
        check("a question from the Flow keyboard is sent on its own and said back, without being read aloud",
              phone.inner_text("#message").startswith("I understood this: you want the rain forecast")
              and read_count() == before5 and phone.inner_text("#replay-label") == "Play the answer",
              phone.inner_text("#replay-label"))
        phone.click("#replay")
        check("Play reads it, and the speaker turns into Stop while it reads",
              read_count() == before5 + 1 and phone.inner_text("#replay-label") == "Stop",
              phone.inner_text("#replay-label"))
        phone.click("#replay")
        check("Stop ends the reading, and the speaker goes back to Play again",
              phone.inner_text("#replay-label") == "Play again" and read_count() == before5 + 1
              and not phone.evaluate("document.body.classList.contains('speaking')"), phone.inner_text("#replay-label"))
        phone.click("#options button >> nth=0")
        phone.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Kolar') === 0",
                                timeout=5000)
        check("a tap on Yes reads the answer at once, with Stop there to end it",
              read_count() == before5 + 2 and phone.inner_text("#replay-label") == "Stop",
              phone.inner_text("#replay-label"))
        phone.click("#replay")
        phone.click("#globe")
        phone.keyboard.insert_text("ಕೋಲಾರದಲ್ಲಿ ನಾಳೆ ಮಳೆ ಬರುತ್ತದೆಯೇ?")
        phone.wait_for_function("document.getElementById('lang-now').textContent === 'ಕನ್ನಡ'", timeout=5000)
        check("the page follows the language Wispr Flow writes: Kannada words turn the page to Kannada",
              phone.evaluate("document.documentElement.lang") == "kn" and phone.inner_text("#lang-now") == "ಕನ್ನಡ",
              phone.inner_text("#lang-now"))
        phone.close()
        ctx5.close()
        server5.shutdown()

        check("no errors in the browser console", not errors, "; ".join(errors))
        browser.close()
    server.shutdown()
    server2.shutdown()
    server3.shutdown()
    print("\n%d of %d checks passed. Screenshots: %s" % (sum(results), len(results), out))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "ui_check_output"))
