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
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright.sync_api import sync_playwright          # noqa: E402

from conftest import NOW, FakeWeather                    # noqa: E402
from krishi_voice.dialogue import Dialogue                       # noqa: E402
from krishi_voice.prices import PriceBook                        # noqa: E402
from krishi_voice.server import App, make_server                 # noqa: E402
from krishi_voice.weather import Forecasts                       # noqa: E402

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
  speak(u) { window.__spoken.push({ text: u.text, lang: u.lang }); window.__utterance = u; u.onstart && u.onstart(); } } });
"""

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("  [" + detail + "]") if detail and not ok else ""))


def main(out):
    os.makedirs(out, exist_ok=True)
    clock = lambda: NOW
    dialogue = Dialogue(Forecasts(fetch=FakeWeather(), clock=clock), PriceBook(os.path.join(out, "none.csv")), clock)
    server = make_server("127.0.0.1", 0, App(dialogue))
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
              and page.get_attribute("#lang-kn", "aria-pressed") == "true")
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
        page.click("#lang-hi")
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

        page.click("#lang-ta")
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
        check("a sentence in another of the four languages is still understood", "தும்கூர்" in text("#card-answer"))

        page.click("#lang-en")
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
        check("yes leads to the pest advice", "Do not spray anything yet" in text("#card-answer"))

        hear("Will it rain in Mandya this week?", 0.9)
        hear("no", 0.9)
        check("a no drops what was understood: nothing is answered and Mandya is not remembered",
              text("#message").startswith("Sorry, I understood it wrongly.") and text("#remembered") == "I remember: Tumakuru, ragi"
              and "Pest and disease advisory" == text("#card-service"), text("#message") + " | " + text("#remembered"))
        ask_aloud("When can I claim crop insurance?", 0.95)
        check("the insurance follow-up uses the damage just described",
              text("#card-answer").startswith("Your last question was about crop damage"), text("#card-answer"))
        shot("05_insurance_follow_up.png")

        silence()
        check("silence is answered", text("#message").startswith("I could not hear you"), text("#message"))
        silence()
        check("two silences bring up four buttons and the helpline", page.locator("#buttons button").count() == 4
              and page.locator("#helpline").is_visible() and page.get_attribute("#helpline", "href") == "tel:18001801551"
              and "\n" not in text("#helpline"))
        shot("06_buttons.png")
        box_before = page.input_value("#heard")
        page.click("#lang-kn")
        page.click("#buttons button >> nth=1")
        page.wait_for_function("document.getElementById('card-service').textContent === 'ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ'")
        check("a tap on a button answers and the buttons go away", page.locator("#buttons button").count() == 0)
        check("after a tap the card names the button in the page's language and the box is left alone",
              text("#card-heard") == "ನೀವು ಹೇಳಿದ್ದು: ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ" and page.input_value("#heard") == box_before,
              text("#card-heard") + " | " + page.input_value("#heard"))
        page.click("#lang-en")

        page.fill("#heard", "నా పంటకు పురుగు పట్టింది")              # Telugu, which the app does not serve yet
        page.click("#send")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('Kannada, Hindi, Tamil and English') > 0")
        check("a language the app does not serve gets the plain message and the helpline", page.locator("#helpline").is_visible())
        shot("07_other_language.png")

        page.fill("#heard", "<img src=x onerror=window.__hacked=1> rain in Kolar")
        page.press("#heard", "Enter")
        page.wait_for_function("document.getElementById('card-answer').textContent.indexOf('Kolar') === 0")
        check("text is shown as text, never run as code", page.evaluate("window.__hacked") is None
              and "<img" in text("#card-heard"))

        page.click("#lang-kn")
        page.evaluate("window.__voices = [{ lang: 'en-US', name: 'test voice' }]")
        page.click("#replay")
        check("with no Kannada voice the page says so and reads in English", last_spoken()["lang"] == "en-IN"
              and "ಕನ್ನಡ ಧ್ವನಿ ಇಲ್ಲ" in text("#notice"), str(last_spoken()))
        shot("08_no_kannada_voice.png")
        page.click("#lang-hi")
        hidden_after_switch = page.locator("#notice").is_hidden()
        page.evaluate("window.__voices = [{ lang: 'en-US', name: 'test voice' }, { lang: 'hi-IN', name: 'Google हिन्दी' }]")
        page.click("#replay")
        check("with a Hindi voice on the device the reply is read in Hindi, and the notice is gone",
              hidden_after_switch and last_spoken()["lang"] == "hi-IN" and page.locator("#notice").is_hidden(),
              str(last_spoken()))
        page.click("#lang-ta")
        page.click("#replay")
        check("with no Tamil voice the page says so in Tamil and reads in English", last_spoken()["lang"] == "en-IN"
              and "தமிழ்க் குரல் இல்லை" in text("#notice"), str(last_spoken()))
        page.evaluate("window.__voices = []")
        page.click("#lang-kn")

        page.click("#restart")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('ನಮಸ್ಕಾರ') === 0")
        check("start over clears the card, the box and what was remembered", page.locator("#card").is_hidden()
              and page.input_value("#heard") == "" and page.locator("#remembered").is_hidden())

        # ------------------------------------------------------------ a second question in the box
        # Typed with real key presses, as a person or a voice keyboard types. On the real page on
        # 30 November 2026 a second question was added to the first and the two were read as one.
        page.click("#lang-en")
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
        page.click("#lang-kn")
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
            for lang in ("kn", "hi", "ta", "en"):
                page.click("#lang-" + lang)
                if page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"):
                    spilt.append(lang)
            check("no sideways scroll at %d px in any of the four languages, with the large buttons showing" % width,
                  not spilt and page.locator("#buttons button").count() == 4, ", ".join(spilt))
        page.set_viewport_size({"width": 390, "height": 844})
        page.click("#lang-ta")
        shot("08b_buttons_tamil.png")
        page.click("#lang-kn")
        page.click("#restart")
        page.wait_for_function("document.getElementById('message').textContent.indexOf('ನಮಸ್ಕಾರ') === 0")

        # ------------------------------------------------------------ judge mode
        page.click("#lang-en")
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
        page.fill("#heard", "And tomorrow?")
        page.click("#send")
        settle()
        facts = text("#judge-facts")
        check("read on its own, the same follow-up has nothing to lean on, and the app asks for the full question",
              text("#message") == "I do not know what this is about. Please say the full question."
              and "read on its own" in facts and "Not routed: it reads like a follow-up" in facts
              and "Empty after this turn." in facts and page.locator("#judge-facts .evidence").count() == 0, facts)
        page.uncheck("#judge-alone")
        page.fill("#heard", "Will it rain in Tumakuru this week?")
        page.click("#send")
        settle()

        page.fill("#heard", "How to cultivate ragi?")
        page.click("#send")
        settle()
        facts = text("#judge-facts")
        check("a question with no checked source is not answered with the last forecast: the app says it cannot answer",
              text("#message").startswith("I cannot answer this question about ragi. I have no checked source for it")
              and not page.is_visible("#card") and page.is_visible("#helpline")
              and "Not routed: a full question about a crop that none of the six services covers" in facts
              and "says more than a follow-up does (to, cultivate)" in facts, text("#message") + " | " + facts[:300])
        last = page.locator("#judge-history button").last.inner_text()
        check("the list of turns names that routing too", "Routing: no checked source for this crop question." in last, last)
        page.fill("#heard", "Will it rain in Tumakuru this week?")
        page.click("#send")
        settle()

        page.click("#judge-try button >> nth=4")                     # "My crop is damaged"
        settle()
        check("a test sentence from the list is sent and explained", text("#message").startswith("Is this about Pest")
              and "both score 1" in text("#judge-facts"), text("#judge-facts"))
        page.click("#judge-try button >> nth=7")                     # tomato price: asked while a question is open
        settle()
        check("a sentence from the list is read as a new question", "I will not guess a price" in text("#card-answer")
              and "the question the app was waiting on is dropped" in text("#judge-facts"), text("#judge-facts"))

        page.check("input[name='send-as'][value='0.70']")
        page.fill("#heard", "My ragi leaves are turning yellow")
        page.click("#send")
        settle()
        check("a stand-in for the microphone at 0.70 is said back as understood, and is marked as a stand-in",
              text("#message").startswith("I understood this: your ragi crop") and "A stand-in for the microphone" in text("#judge-facts")
              and "confidence 0.70" in text("#judge-facts"), text("#judge-facts"))
        page.check("input[name='send-as'][value='typed']")

        page.check("#judge-down")
        page.click("#judge-try button >> nth=0")
        settle()
        check("the forecast switch shows the network failure case", "I cannot reach the weather forecast" in text("#card-answer")
              and "no source available" in text("#card-source") and "Nothing: no source could be used" in text("#judge-facts"),
              text("#card-answer"))
        page.uncheck("#judge-down")

        page.click("#judge-silence")
        settle()
        check("a silence can be sent from judge mode", text("#message").startswith("I could not hear you")
              and "A silence sent from judge mode" in text("#judge-facts"))

        page.check("#judge-quiet")
        spoken_before = page.evaluate("window.__spoken.length")
        page.click("#judge-try button >> nth=2")                     # ragi leaves
        settle()
        quiet_ok = page.evaluate("window.__spoken.length") == spoken_before and "Do not spray" in text("#card-answer")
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
        check("?lang=ta in the address opens the page in Tamil, and the choice is kept",
              page4.get_attribute("#lang-ta", "aria-pressed") == "true"
              and page4.evaluate("localStorage.getItem('krishi-voice-lang')") == "ta")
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

        check("no errors in the browser console", not errors, "; ".join(errors))
        browser.close()
    server.shutdown()
    print("\n%d of %d checks passed. Screenshots: %s" % (sum(results), len(results), out))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "ui_check_output"))
