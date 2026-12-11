# Krishi Voice (ಕೃಷಿ ವಾಯ್ಸ್, कृषि वॉइस, கிருஷி வாய்ஸ்)

A voice-first front door to farm services for farmers in Karnataka, in **Kannada, Hindi, Tamil, Telugu, Malayalam, Marathi and English**.
The farmer presses one button and says the problem. The app works out which service the problem belongs to,
answers from that service's source, names the source, and reads the answer aloud in the farmer's language.

Built for Round 2 of "India Runs on Voice", the Scaler x Wispr Flow hackathon (its dashboard calls it
Build for Bharat). It extends the Round 1 idea. This is a prototype of one core flow, not a full product.

Krishi Voice is also the first customer of a **voice service router**: the same engine, with the same rules,
serves any company whose callers need to reach the right service, request or answer, set up from a config instead
of code. The page has five made-up demo customers (an agri-input company, a farmer producer organisation, a
microfinance lender, a maker of ABCD powder that buys fresh produce, and a multigrain malt maker) and a setup page for a new one: see [One voice engine, many customers](#one-voice-engine-many-customers).

<p>
  <img src="assets/1_start.png" width="190" alt="The phone page as it opens, in Kannada: the language it is in at the top, the helplines in one row, the question box with a lavender globe key for Wispr Flow and an Ask button, the line that says how to reach the Wispr Flow keyboard, the greeting and the list of services the farmer can ask about">
  <img src="assets/2_answer_hindi.png" width="190" alt="A rain question for Tumakuru dictated with Wispr Flow and answered in Hindi, with the source and the time under the answer">
  <img src="assets/3_said_back_tamil.png" width="190" alt="In Tamil, a question dictated with Wispr Flow is said back as the app understood it, with yes or no, before it is answered">
  <img src="assets/4_buttons.png" width="190" alt="After two misses, in Kannada: four large buttons and the farmer helpline number">
</p>

From left to right: the page as it opens, in Kannada; a rain question dictated with Wispr Flow and answered
in Hindi, with its source and time; a spoken question said back in Tamil as the app understood it, for a yes or
a no, before any answer; and what comes up when voice fails twice. These pictures are made by
`tests/readme_shots.py`. The page, the server and the forecast are real (the forecast is the reply Open-Meteo
gave for Tumakuru on 27 November 2026). Wispr Flow is a stand-in: the words are put into the box in one step,
as the Flow app types them.

## Start it

With Docker (one command):

    docker compose up --build

Without Docker (Python 3.9 or newer, nothing to install):

    python app.py

(`python3 app.py` on a Mac, `py app.py` on Windows.) Then open **http://localhost:8000** in Chrome and allow
the microphone.

No keys, accounts, secrets or `.env` file are needed to start. The app uses only the Python standard library.

Two optional keys switch on two extras. Put them in `.env` (copy `.env.example`; `.env` is never committed) or
in the environment:

| Variable | What it switches on | Without it |
|---|---|---|
| `WISPR_FLOW_API_KEY` | The big Wispr Flow button is on (unless `KRISHI_MIC` says otherwise) and listens through Wispr Flow's Voice Interface API, with the app's district, crop and scheme names handed to Flow; while videos are on the screen, Flow is handed the video commands (play, stop, next video, voice on or off) first | Wispr Flow's keyboard or app types into the box |
| `DATA_GOV_IN_API_KEY` | Mandi prices come only from AGMARKNET's daily reports on data.gov.in, for today and the 29 days before it, newest day first; the dated file is then not used. Open `/api/prices` to see whether the key is set, whether the live service is answering and which days it has; the key is never shown | Prices come from the dated file in `data/mandi` (4 December 2026) |
| `YOUTUBE_API_KEY` | A request for farm videos about a crop with fewer than three of the owner's videos is filled up with videos found on YouTube in the farmer's language, judged by views, likes, AI words and a count of complaint words in the comments (`krishi_voice/youtube.py`); the page marks them "Found on YouTube" | Only the owner's videos in `data/videos.json` |
| `KRISHI_MIC` | `flow`: a big round Wispr Flow button, with the browser's mic small in the box to compare; `both`: the browser's own speech recognition behind the big button when there is no Flow key (the older layout) | `flow` when `WISPR_FLOW_API_KEY` is set, otherwise `keyboard`: the phone page, with no microphone button; Wispr Flow's keyboard (or its app on a computer) types into the box, and a globe key in the box points to it |
| `LOG_PAGE`, `HOST`, `PORT` | Where the test log may look; the address and port | `own`, `127.0.0.1`, `8000` |

All settings are listed in `.env.example`. [docs/run_it.md](docs/run_it.md) has the steps for
each system, a way to run it with nothing installed (GitHub Codespaces), and what to do if something fails.

## Try it

Tap the box (or the 🌐 Wispr Flow key in it) and say one of these with Wispr Flow, or type it and press Ask. The
page follows the language you speak in; the four language buttons at the foot of the page set it by hand.

| Say | What should happen |
|---|---|
| ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?<br>क्या इस हफ़्ते तुमकुरु में बारिश होगी?<br>இந்த வாரம் தும்கூரில் மழை பெய்யுமா?<br>Will it rain in Tumakuru this week? | Live 7-day forecast for Tumakuru, with source and time |
| ನಾಳೆ?<br>और कल?<br>நாளை?<br>And tomorrow? | Tomorrow's rain for the same district (the app remembers it, and shows what it remembers) |
| ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ<br>मेरी रागी के पत्ते पीले पड़ रहे हैं<br>என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன<br>My ragi leaves are turning yellow | Safe first steps. Never a chemical name or a dose |
| ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು?<br>फसल बीमा का क्लेम कब कर सकते हैं?<br>பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்?<br>When can I claim crop insurance? | Who handles it. After a damage question, it is treated as a claim for that damage |
| ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?<br>आज कोलार में टमाटर का भाव क्या है?<br>இன்று கோலாரில் தக்காளி விலை என்ன?<br>What is the tomato price in Kolar today? | "No price file is loaded, so I will not guess a price", and the helpline |
| ರಾಗಿ ಹೇಗೆ ಬೆಳೆಯುವುದು?<br>रागी की खेती कैसे करें?<br>ராகி எப்படி பயிரிடுவது?<br>How to cultivate ragi? | "I share only checked answers. For this question about ragi, please call the farmer helpline", with the number. The app has no crop guide |
| (press the button and stay silent, twice) | Four large buttons and the farmer helpline number |

Asked by voice, each of these is first said back as the app understood it: "I understood this: you want the
rain forecast for Tumakuru district for the coming days. Is that right?" The answer comes after a yes
(ಹೌದು ಸರಿ, हाँ, ஆம், or a tap on Yes). After a no, the app drops what it took from the question and asks again.
Typed into the box, they are answered at once.

Ask for a video the same way ("Show me tomato videos", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ") and the app shows the videos the owner hand-picked for that crop, in YouTube's own player. A price or weather question said in the same sentence ("Show me tomato videos, and what is the price in Kolar?") is kept: once a video has played to the end, the app answers it in the farmer's language, from the mandi price reports of data.gov.in or the forecast, and asks for the district by voice if it was not said. The farmer does not ask again. When a question about a crop has no checked answer (no mandi report on data.gov.in, or a topic such as fertiliser that no service covers), the crop's videos are shown under the helpline line instead. While the translated voice is on, the video plays muted, and the voice is the browser's own speech (Wispr Flow turns the farmer's speech into text; it does not speak). The list is `data/videos.json`; see [docs/farm_videos.md](docs/farm_videos.md).

The walkthrough for judges is in [docs/judges_walkthrough.md](docs/judges_walkthrough.md).

## One voice engine, many customers

The row at the top of the page chooses who is answering. Krishi Voice is first, with its own live sources. The
others are configs read by the same engine (`krishi_voice/platform.py`): each is one JSON file in `customers/`,
with its services and the words that point to each, its knowledge base, the requests it takes by voice, and test
questions. Nothing else changes: the Wispr Flow button, the four languages, the say-back, the route trace on the
card and judge mode work the same for every customer.

<p>
  <img src="assets/15_router_answer.png" width="190" alt="Chiguru Crop Care, a made-up agri-input company, on the same page: the row of customers at the top, a dictated question about curling cotton leaves, the knowledge-base answer with its route trace, and the question Shall I book a field visit by our agronomist?">
  <img src="assets/16_router_request_hindi.png" width="190" alt="Hanate Microfinance, a made-up lender, in Hindi: a loan officer's visit asked for by voice, with the place and the day, booked with a request number">
  <img src="assets/17_setup_page.png" width="380" alt="The setup page on a laptop screen: a dairy cooperative's name, a service with its words and answer, two articles made from pasted questions and answers, a request taken by voice, and the check of where each test question goes">
</p>

| Customer (made up for the demo) | Say | What happens |
|---|---|---|
| Chiguru Crop Care, an agri-input company's helpline | My cotton leaves are curling | Said back. After a yes, the knowledge-base answer on leaf curl in cotton, and "Shall I book a field visit?" A yes asks the village and the crop by voice, says the request back and books it with a number (CCC-1234) |
| Mungaru FPO, a farmer producer organisation's helpdesk | ನನ್ನ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ (My payment has not come yet) | The answer on late payments, in Kannada, then a payment query by voice: the slip number and the day |
| Hanate Microfinance, a loan helpline with no "Press 1, Press 2" | इस महीने किस्त भरना मुश्किल है (I cannot pay my EMI this month) | In Hindi: tell us before the date, do not borrow from a moneylender, no calls about an overdue EMI before 9 or after 6; then a loan officer's visit by voice |
| Tejas Nutrition, a maker of ABCD powder (apple, beetroot, carrot, dates) that buys fresh carrot and beetroot from farmers | ಇವತ್ತು ಕ್ಯಾರೆಟ್ ಮಾರಬೇಕು (I have carrots to sell today) | What it buys and how fresh it must be, then "Shall I book a pickup?" A yes asks the crop and kilos and the village by voice, says them back and books the pickup with a number. A shop can order the powder the same way |
| Shefa Nutrition, a multigrain malt maker that buys ragi and jowar | ಇವತ್ತು ಜೋಳಕ್ಕೆ ಎಷ್ಟು ದರ? (What is today's rate for jowar?) | Said back, then today's buying rates for ragi and jowar; a pickup of grain or a shop's order is taken by voice the same way |
| Chiguru Crop Care again | The leaves are curling | Two answers fit equally: "Is this about leaf curl in cotton or leaf curl in chilli?" |

**Set up your own** (`/setup`) makes a new customer without code: a name, services and the words callers say
about each, a pasted list of questions and answers (it becomes the knowledge base), one request taken by voice, and
test questions. "Check it" shows where each test question goes; "Talk to it by voice" opens the page with the new
customer. It is kept in that browser only and sent with each turn; the server reads it and keeps nothing. "Download
the config" gives the file that, saved in `customers/`, makes it a customer for everyone.

The five companies, their answers, prices, places and request numbers are made up, and the page says so under
the name. A request gets a number but is sent nowhere; a live customer would name where it goes. The rules, the
config format, the limits and the next steps are in [docs/voice_router.md](docs/voice_router.md).

## Four languages

| | Kannada | Hindi | Tamil | English |
|---|---|---|---|---|
| The button at the top | ಕನ್ನಡ | हिंदी | தமிழ் | English |
| The round button listens in | `kn-IN` | `hi-IN` | `ta-IN` | `en-IN` |
| Open the page straight in it | `/?lang=kn` | `/?lang=hi` | `/?lang=ta` | `/?lang=en` |

- The page opens in Kannada, unless the browser itself is set to Hindi or Tamil. A browser set to English
  opens in Kannada too: English is one tap away, or `/?lang=en`. Each language button is named in its own
  script, so it can be found without reading English.
- The page follows the language spoken. A question that arrives in Kannada, Devanagari or Tamil letters turns
  the page, the reading voice and the round button's listening to that language, with no button pressed. A
  farmer can ask in Tamil and the next person in Hindi. In Latin letters, common words tell English from Hindi
  typed in Latin letters (Hinglish): "What is the tomato price in Kolar?" is answered in English and "Kolar mein
  tamatar ka bhav kya hai" in Hindi. A single word, such as a yes or a place name, changes nothing.
- The chosen language decides what the round button listens for, which wording is shown, and which voice
  reads the reply. Every reply is prepared in all four, so switching language repaints the same answer.
- A sentence is understood whatever the page language is, and a sentence that changes language half way is
  read as one question: "Kolar ನಲ್ಲಿ tomato ಬೆಲೆ ಎಷ್ಟು", "कोलार में tomato का rate क्या है",
  "மைசூரில் இந்த வாரம் rain வருமா".
- One conversation, one memory: the district given in Hindi is still remembered if the next question is in Tamil.
- A sentence in a script the app does not serve (Bengali, Urdu and others) gets
  "I work in Kannada, Hindi, Tamil, Telugu, Malayalam, Marathi and English for now", and the helpline.
- All 31 districts of Karnataka are known in every language, under their current names and their older
  ones: Bengaluru South is also understood as Ramanagara, Bengaluru North as Bengaluru Rural, Vijayapura as
  Bijapur. Where a district is not named after its headquarters town, the town is understood too
  (Mangaluru, Karwar, Madikeri).
- Hindi and Tamil are there for farmers in Karnataka who speak them at home. About 2.1 million Tamils
  live in Karnataka, by the 2011 Census as given in Wikipedia's "Karnataka Tamils", which names
  Chamarajanagara, Kolar, Mandya and Mysuru among the places with many. The figure counts everyone, not
  only farmers.

Reading aloud uses the voices the device has. With no voice for the page's language, the answer stays on
screen in that language, is read in English, and the page says so. See [docs/run_it.md](docs/run_it.md).

## On an Android phone, as an app, with everything online

The farmer's page can be put on a phone's home screen from Chrome (**Add to Home screen**, **Install**). It
then has its own icon and opens full screen, like an app. It is the web page installed as an app, not a Play
Store package.

Nothing has to be on a computer. The code is in this repository, the server runs online (a GitHub codespace
is enough), and a browser that opens the page keeps nothing from it: every reply is sent with
`Cache-Control: no-store`, the app sets no cookie, writes nothing to the browser's storage in a tab, and has
no service worker. Only on a phone's home screen does it remember one thing, the language.

[docs/android_demo.md](docs/android_demo.md) has the steps, the sentences for a two-minute demo in Tamil,
Hindi and Kannada, how to set Wispr Flow's languages on Android, and what has and has not been tried on a
real phone.

<img src="assets/9_follows_the_language.png" width="260" alt="At a phone's size: the page was opened in English, a question dictated in Kannada turned it to Kannada, the yes came in Tamil and the page turned to Tamil; the rain answer for Kolar is shown in Tamil with its source and date">

In this picture the forecast is made-up test data and the words were inserted in one step in place of Wispr
Flow (see `assets/README.md`).

## Sold by voice, found by a buyer fifty metres away

Added on 8 December 2026. A small business that sells fresh fruit, vegetables or flowers is often not found by
the people who would buy from it, though they sit fifty metres away. In Krishi Voice the seller can now say one
sentence:

> ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ (I am selling pineapple, 40 rupees each)

The app says it back and asks whether to show it to buyers nearby, with the place where the seller is, for
four hours. Only after a yes, and only with the phone's location, is it listed. A buyer opens **`/near`**,
presses one button, and sees the sellers within 2 km, nearest first, each as the seller said it, with the
distance and a walking link. The seller can send the same listing to a group from the phone's share sheet,
and can stop it at once.

<p>
  <img src="assets/10_seller_listed.png" width="230" alt="The seller's phone, in Tamil: the listing card says buyers within 2 km can now see pineapple at 40 rupees each until 12:00, with a Send to buyers button and a Stop showing me button">
  <img src="assets/11_buyer_sees_seller.png" width="230" alt="The buyer's page: pineapple, 40 rupees each, about 50 m from you, said by the seller at 08:00, here until 12:00, and a Walk there button">
</p>

**The buyer asks, the seller says yes, and a code hands it over. No names, no numbers.** A buyer who wants
the item says how much ("5", "5 kilos") and presses **I am coming** or **Send someone to pick it up**. Nothing
is kept yet. The seller's phone reads the request out: "A buyer asks for tomato, 5 kg. Can you keep it? Say yes
or no." Only when the seller says yes, by voice or by a tap, is a four-digit code given, the same one to both
sides; with a no, nobody gets a code. The seller hands the item to whoever says the code. For someone who is
sent, the buyer's page writes a note to hand them: the item, the place, the code, and that poor produce is to
be refused. Whoever picks it up looks first; the buyer's page records "picked up" or "not taken: the quality
was not good", and the seller is told. Neither side gives a name or a phone number. The app does not book or
pay a rider, and it takes no payment.

A seller may also say how much there is: "I am selling tomato, 20 kilos, 30 rupees a kilo" is said back and
shown as "30 rupees a kilo, 20 kg in all". The app shows that amount as said and does not count it down.

<p>
  <img src="assets/14_seller_is_asked.png" width="230" alt="The seller's phone, in Tamil: under the listing, a box headed Buyers who have asked, with a question mark where the code will be, the request read out with how much the buyer wants, and two buttons, yes and no">
  <img src="assets/12_buyer_code.png" width="230" alt="The buyer's page after the seller has said yes: the item and the amount, a four-digit code in large digits, a note for the rider with the item, a walking link and the code, a Copied button, and three buttons: Picked up, Not taken: the quality was not good, Nobody is coming">
  <img src="assets/13_seller_hears_code.png" width="230" alt="The seller's phone, in Tamil, after the yes: the box Buyers who have asked now shows the same four-digit code, and a line saying to give the item to the person who says it">
</p>

What can be listed is fresh produce grown in Karnataka, in a neighbouring state or elsewhere in India: 78 items
in all, 31 fruits, 36 vegetables and greens, and 11 flowers and leaves. Among them are soursop, star fruit, Indian
plum (ber), jamun, wood apple and ice apple; cucumber, the gourds, field beans (avarekai) and greens; jasmine,
crossandra (kanakambara), tuberose and betel leaves. The other crops of the price service can still be named.
The app names an item and says nothing about what it does for health.

The app does not check the produce or the price, and says so on both pages. A buyer's place is used for the
distance and is not kept. Listings are held in memory and end by themselves. There is no check on who lists.
[docs/sellers_nearby.md](docs/sellers_nearby.md) has the rules, what Wispr Flow does in it, what is tested
and what is not, and who might pay for it.

## See what the backend did, on a page of its own

The farmer's page stays clean. "Backend analysis" at its foot opens a second page for the same conversation,
**http://localhost:8000/analysis?session=...**, meant for a second screen. It fills in by itself, turn by turn:

- at the top, the conversation in numbers: turns handled, said back before answering, asked for a missing
  fact, answered from a named source, understood and refused by rule, not heard or not understood, and how
  each turn came in (Wispr Flow API, Wispr Flow app, the browser's listening, typed, a button);
- the turn being read, in five steps: how it came in, what it was read as (with the score of each service),
  the rule that decided, what the app did, and the source of the answer with the rows it used;
- the rules that fired, in order, in the server's own words;
- every turn in one table, the conversation record, and what is switched on (the two keys as "set" or "not
  set", never their values; the newest price report on file; "language model in the answer path: none").

<img src="assets/8_backend_analysis.png" width="760" alt="The backend-analysis page on a laptop screen: six numbers for the conversation, then turn 2 in five steps (typed; read as mandi price, Kolar, tomato; rule: clear; answered from a source; AGMARKNET report of 4 December 2026 with its row), the rules that fired in order, a table of all eleven turns, the conversation record and what is switched on">

In this picture the price rows are real and the clock is set to 5 December 2026; the rain answers in the table
use the made-up test forecast of `tests/ui_check.py`. The page shows one conversation, the one whose id is in
the link. Started with `LOG_PAGE=all`, plain `/analysis` follows whichever conversation had the newest turn, so
a laptop can follow a phone. The same data is at `/api/analysis?session=...` as JSON.

## See how it decided (judge mode)

Judge mode is the older, in-page view of the same facts, with test tools. It no longer stays on between
visits: the page opens clean every time.

Open **http://localhost:8000/?judge=1**, or press "How it decided" at the foot of the page.

<img src="assets/5_judge_mode.png" width="760" alt="Judge mode on a laptop screen, for the follow-up And tomorrow, dictated with Wispr Flow: the answer card, and under it the panel with the ranking of the six services with Weather and rain carried over by the conversation, the routing rule, the evidence with the service and the district marked as handed on from an earlier turn, and the steps of the decision">

For every turn the panel shows:

- how it arrived (microphone, typed, a tap, or silence) and the browser's confidence, on a scale with
  the limit the rules use (below 0.50: say it again). Whatever the confidence, a spoken question is said
  back before it is answered
- **the ranking**: all six services, best first, each with its points from the words of the sentence and
  its points from the conversation
- **the routing rule** that was used (clear match, carried over, backed by the conversation, safety
  rule, chosen by the farmer), or the reason the sentence was not routed
- **the evidence**: each fact the answer rests on and where it came from, with the number of the turn
  when it was handed on from earlier in the conversation
- each step of the decision in plain English
- where the answer came from: fetched live, a kept copy of a live fetch, the owner's price file, a
  fixed line, or nothing
- the conversation record after the turn (district, crop, last service, each with its turn), and that no
  language model was used

Under the panel, "This conversation, turn by turn" lists every turn with how it was routed and what it
took from earlier turns.

The steps are written at the same lines of code that make the decision (`krishi_voice/dialogue.py`), so the
panel cannot say one thing while the app does another. The test log at the foot of the page keeps the
same steps for the whole conversation.

Judge mode also has test tools, each marked in the steps and in the log when used:

- **Try a sentence**: thirteen sentences, one tap each, in the page's language, covering the core flow and
  the failure cases
- **Stand in for the microphone**: send a sentence as if it had been heard with confidence 0.95, 0.70,
  0.30 or none, or send a silence, to see the "I understood this" check and the "say it again" rule
  without a noisy room
- **Treat the forecast service as unreachable**: shows the network failure answer without pulling a cable
- **Read each sentence on its own**: empties the conversation record before every new question, to show
  what a follow-up such as "And tomorrow?" gets without it

Judge mode is in English whatever the page language is. Farmers never see it unless they ask for it.

### A conversation of several turns

The app keeps a small record of the conversation: the district, the crop and the last service answered,
each with the turn it came from. A follow-up leans on it:

| Turn | The farmer says | Ranking | Routing | Taken from earlier turns |
|---|---|---|---|---|
| 2 | Will it rain in Kolar this week? | Weather and rain: 2 from words | Clear match | nothing |
| 3 | And tomorrow? | Weather and rain: 0 from words, 2 from the conversation | Carried over | the service and the district, both from turn 2 |

(Turn 1 is the app's greeting.)

`python tests/record_check.py` plays 40 short conversations twice, with the record and with every sentence
read on its own. Run on 30 November 2026:

| At the last question of each conversation | Record handed on | Each sentence on its own |
|---|---|---|
| Answered at once | 32 | 8 |
| Answered after the app asked 1 or 2 questions | 8 | 8 |
| Not answered: the farmer has to say the whole question again | 0 | 24 |
| Answered for the wrong service, district or crop | 0 | 0 |

The conversations were written for this check and are typed text, so this measures the rules, not
farmers. What it does and does not show is in [docs/conversation_record.md](docs/conversation_record.md).

## Wispr Flow first

What voice can do for India is the point of this page: a farmer who would never fill in a form or find the right
government site says the problem out loud, in Kannada, Hindi, Tamil or English, and is answered from the
right service.

**The phone page (the default, `KRISHI_MIC=keyboard`).** Made to be shown from a phone: there is no microphone
button. The farmer taps the question box, holds 🌐 on the phone's keyboard, chooses Wispr Flow and taps its mic;
Flow types the words into the box and they are sent on their own. A globe key in the box, in Wispr Flow's
lavender, puts the cursor there and says how to reach the Flow keyboard (on a Mac, hold Fn with the Flow app
open). The language the page is in shows at the top and follows the language of the words Flow writes; the four
language buttons are at the foot, to set it by hand. The speaker under the reply plays it and, while it reads,
turns into Stop.

**With `KRISHI_MIC=flow`**, the page has a big round Wispr Flow button and keeps the browser's own speech
recognition beside it, small, so the difference Wispr Flow makes shows on the same question:

1. **The big button: Wispr Flow, typing into the box.** The big round button is drawn in Wispr Flow's own
   colours (its lavender, `#f0d7ff`, with its near-black ink) and carries a sound-wave mark instead of a
   microphone. Pressed, it puts the cursor in the box and says which key starts Flow on that device: Fn on a
   Mac, Ctrl + Win on Windows, Flow's own button on a phone (its floating button on Android, its keyboard on an
   iPhone). The farmer speaks, Flow types, and the words are sent on their own, with no Ask button to find; the
   cursor stays in the box for the reply. If nothing comes from Flow within 12 seconds of a press, the page
   says what to check. `flow/` holds a dictionary and voice shortcuts (snippets) for Flow to import, written
   from the app's own word lists.
2. **The big button, heard by Wispr Flow's API.** With `WISPR_FLOW_API_KEY` set, the page records the farmer,
   hears from the sound level when the voice has stopped, and the server sends the sound to Flow's Voice
   Interface API. Flow is offered the page's language first, then Hindi and English, so a farmer may change
   language from one sentence to the next and the page follows; Kannada and Tamil are never offered together
   (`WISPR_FLOW_ONE_LANGUAGE=1` holds Flow to the page's language alone). Flow is handed the names the farmer is likely to
   say at that moment: the 31 districts after "Which district?", the 55 crops after "Which crop?", the yes
   and no words after "Is that right?". The question the app has just asked goes along as context. If Flow's
   API cannot be reached, the page says so and goes back to the Flow app and the box.
3. **The small Browser mic in the box**: Chrome's own speech recognition (Web Speech API), in plain colours.
   One press listens; the reply to the app's question is listened for the same way.

The line under the big button says which is which. Wispr Flow's lavender marks wherever Flow is used: the steps
above the box, the line that says who wrote the words down, and the question shown on the answer card. The page
cannot tell the Flow app from another voice keyboard, and says so.

**The route each answer took.** Every answer card shows, under the question, how the app got there:
**Detected** (the district, the crop, and the farmer's own words that chose the service), **Selected** (the
service), **Source** (where the answer comes from), then the **Answer**. A district or service handed on from
an earlier question says "from earlier". Nothing is worked out again for the picture: it is the decision the
app already made, in the page's language.

**Side by side.** Once both have been used, a panel under the box lists each spoken question: who wrote it down
(Wispr Flow or the browser mic), the words, what the app understood, and whether it was understood the first
time, had to ask for more, or was said back and then corrected by the farmer, with a count for each. It is in
English, like "How it decided", because it is for the jury and testers. Same page, same rules: only the ears
differ.

**Wispr Flow's own logo.** The app does not draw it. Put the official logo file at `static/wispr-flow-logo.svg`
(or `.png`) and the page shows it on the round button and beside every Wispr Flow label; without the file it
shows its own sound-wave mark.

**The older layout.** `KRISHI_MIC=both`, or `/?mic=both` in the address, puts the browser's listening behind the
big button when there is no Flow key, with the page falling back to it if Flow's API cannot be reached. The
automated page checks use it for the browser's part.

Whichever way the words come, spoken words are said back before they are answered: "I understood this: you
want the mandi price of tomato in Kolar district. Is that right?" After the app has asked aloud, it listens for
the reply by itself, once, so the farmer does not have to find the button again. Typing works too, and typed
words are answered at once. The reply is read aloud by the browser, at normal speed, in a young Indian woman's
voice where the device has one: Soumya (Kannada), Vani (Tamil), Lekha (Hindi) and Veena (English, India) on a
Mac; the natural voices Sapna, Pallavi, Swara and Neerja in Edge; Heera and Kalpana on Windows. English is read
only by an English voice (an Indian English one first, such as Veena or Rishi): a Hindi voice reading an English
answer says the numbers of a price in Hindi. `window.krishiVoices()` in the browser's console shows which voice
each language gets.

After a question that came through a voice keyboard such as Wispr Flow's, the reply is not read aloud by itself:
the phone's own sound stops Flow recording, and Flow would also write down the app's voice with the farmer's. A
**Play the answer** button reads it on a tap; while it reads, the same button is **Stop**. `?read=always` in the address reads every reply. `?debug=1` shows,
under the box, what the voice keyboard did there and which voices the page would use, for a phone with no
console.

[docs/wispr_flow.md](docs/wispr_flow.md) lists every Wispr Flow feature the app uses, where in the code, and how
far each has been tested.

<img src="assets/7_price_through_flow.png" width="260" alt="In Kannada: the page says the microphone button listens through Wispr Flow; a tomato price question for Kolar is answered with the report of 4 December 2026 from Mulbagal APMC, usual price 800 rupees a quintal, lowest 333, highest 1400, with the row from the source in a small table and the line that this is yesterday's price">

In this picture the price row is real and a stand-in takes Flow's place (see `assets/README.md`).

### What is and is not proven about Flow

- Built and tested here: the recording, the request to Flow (checked field by field against Flow's published
  request schema), what the app does with Flow's reply, the fallback, the dictation path in the page, and the
  dictionary and snippet files.
- Not yet done: a call to Flow itself. That needs a Flow API key, which this project does not have yet. And no
  sentence has yet been dictated into the page with the Flow app. Until then, how well Flow writes Kannada farm
  speech is not known here.
- Flow's language list has Kannada, Hindi, Hinglish and Tamil. Choose the language in Flow yourself: on
  Android Flow has no automatic detection. Flow writes one dictation in one language, and its help pages say
  that if the speaker changes language inside one dictation, the language spoken longest is the one written.
  So the app follows the language from one question to the next, and reads English words inside a Kannada,
  Hindi or Tamil question itself.
- Hinglish, which is Hindi written in Latin letters, is read across all six services and the crops:
  "Tumakuru mein is hafte barish hogi kya", "meri ragi ke patte peele pad rahe hain", "aaj Kolar mein tamatar
  ka bhav kya hai". The safety rules hold there too: "kaun si dawa chhidkun" gets the refusal line.
- A tap into the box selects the last question, so the next one replaces it; a second tap puts the cursor in
  the words. If the browser cannot listen at all, the page says so and points to the box.

## How it decides

With no farm model set up, there is no language model in the answer path (the owner can set one up: see
"The farm model" in [docs/architecture.md](docs/architecture.md); its answers are marked as AI and never give
a price or a forecast). `krishi_voice/router.py` matches the words of the sentence
against fixed word lists in Kannada, Hindi, Tamil and English (and common words of each written in Latin
letters), and `krishi_voice/dialogue.py` applies a short list of rules:

- every sentence is ranked against all six services: points from its words, and, for a follow-up, points
  from the conversation (the question before it)
- a clear match (2 points or more, alone at the top) is answered from its source, and the source and time
  are shown and spoken
- **a question that came by voice is said back first**, as the app understood it: the service, and the
  district, the crop and the day when the answer uses them. It is answered only after a yes. A no drops
  the district and the crop the app took from it. The browser's confidence does not decide this: in the
  voice tests a wrong word came with a confidence as high as 0.79
- **one word is never answered straight away**: "rain" alone gets "Is this about Weather and rain?"
- two services that fit equally well, or two that each have a clear word ("I have to spray; will it rain
  tomorrow?"): the app asks which one. The conversation never breaks a tie
- a weak match: the app asks "Is this about X?"
- **a topic none of the six services covers** (fertilizer, seed and sowing, farm animals, loans and
  subsidies, relief for crop loss, irrigation, machines, soil tests, other schemes): "I share only
  checked answers. For questions about fertilizer and nutrients, please call the farmer helpline", with the
  number. A cow with a disease is not sent to the plant pest line, and the price of urea is not
  sent to the mandi price
- a follow-up holds nothing but a place, a crop, a day or a follow-up phrase, joined by small words ("And
  in Mandya?", "How about tomorrow?"). Only then is the last question carried over, and only to a service
  that can use what the follow-up adds. A forecast has a place and a day. A price has a crop and a place.
  So "What about onion?" after a rain question does not get the forecast again: the app asks for the full
  question
- a sentence that says more than that is a full question, and nothing is carried over to it. A full
  question about a crop that none of the six services covers, such as "How to cultivate ragi?", gets "I
  share only checked answers. For this question about ragi, please call the farmer helpline", with the
  number. The app has no crop guide, and it says so
- "How much is tomato in Kolar?" has no price word. A crop with "how much" and nothing else is a weak hint
  of a price, so the app asks "Is this about Mandi price?"
- no match: "For the right answer to this, please call the farmer helpline", with the number

So the same sentence always gets the same answer, and the app cannot make one up.

Each language is matched the way it builds words:

| Language | How a listed word is matched | Example |
|---|---|---|
| Kannada | The word, or the start of a longer form, because endings are added to words | ತುಮಕೂರ in ತುಮಕೂರಿನಲ್ಲಿ |
| Tamil | The same. A few short words also count at the end of a compound | கரும்ப in கரும்பில்; மழை in கனமழை |
| Hindi | Whole words, with the plural and oblique forms of a noun, after ironing out spelling differences that do not change the word | कीड़ा also matches कीड़े, कीड़ों; प्याज and प्याज़ are one word |
| English and Latin letters | Whole words and phrases | "pm kisan", "barish", "mazhai" |

Words that only look like a listed word are set aside first (Kannada ಹತ್ತಿರ "near" is not ಹತ್ತಿ "cotton";
Tamil புழுதி "dust" is not புழு "worm").

| Service | Where the answer comes from |
|---|---|
| Weather and rain | Live forecast from Open-Meteo (free, no key) |
| Pest and disease advisory | One fixed safety line in `krishi_voice/strings.py`. Not a diagnosis |
| Mandi price | Dated AGMARKNET reports from data.gov.in: the file in `data/mandi` (293 rows for 4 December 2026), or the live service with `DATA_GOV_IN_API_KEY`. The answer is a report read back: market, usual, lowest and highest price, the date, and how many days old it is. The owner's `data/prices.csv` is used when the reports have nothing |
| Crop insurance, PM-KISAN | A fixed "who handles it and where to go" line. Not live data |
| Farmer helpline | Kisan Call Centre toll-free number 1800-180-1551 |

More detail: [docs/architecture.md](docs/architecture.md).

## The wording, and who has checked it

- Every spoken line and label is in `krishi_voice/strings.py`, in all seven languages. The Telugu, Malayalam and Marathi lines were added on 11 December 2026 and have not yet been checked by a speaker.
- Marathi and Hindi share the Devanagari script, so a Devanagari sentence is taken as Marathi when it holds more of Marathi's own small words (आहे, नाही, काय, मध्ये, ...) than of Hindi's (है, नहीं, क्या, में, ...), and as Hindi otherwise (`languages.devanagari_language`; `static/app.js` keeps the same lists). Marathi writes "in", "of" and "for" onto a word (कोलारमध्ये, टोमॅटोचा, कांद्याला), so every Devanagari name is also looked for with those endings. Crop and district names have Marathi forms, such as बेळगाव for Belagavi and विजापूर for Vijayapura.
- Kannada, Hindi and Tamil each have a review sheet, for a speaker of that language:
  [Kannada](docs/kannada_review.md), [Hindi](docs/hindi_review.md), [Tamil](docs/tamil_review.md).
  Each lists every line beside its English, the words the app listens for, and a column for the reviewer.
  English has no sheet of its own: it is the wording the other three are read against.
- The Hindi lines are written so that they do not fix the gender of the voice ("I will not guess" is
  one word for a man and another for a woman in Hindi, and the device may have either kind of voice).
- **http://localhost:8000/check** is the listening check. Pick a language and read the five test sentences
  aloud; it shows what the browser wrote down, how sure it was, and which service the app would choose,
  and it writes a dated record you can keep. It is the way to find out how well a real browser hears each language.

## What is checked and what is not

Each line carries one of three labels: **Actual result**, **Prototype assumption**, **Future pilot target**.

| Statement | Label |
|---|---|
| 2,535 automated tests pass (`python -m pytest -q`), run on 10 December 2026 with Python 3.13. 1,423 of them are the spoken questions of the Karnataka set, one test each | Actual result |
| The voice service router: each of the 29 test questions of the five demo customers reaches its service or article in all four languages (116 checks); every line of every demo customer is in each language's own script, with the same blanks and no gendered Hindi first-person verb; a spoken question is said back and answered only after a yes; two that fit equally are asked about; a request is taken by voice, said back and numbered only after a yes, and can be stopped; a conversation state the page did not get from the app is dropped; a config that cannot be used says what is wrong (`tests/test_platform.py`, 141 tests; 18 page checks) | Actual result, tested as text and in headless Chromium. The companies are made up; the Kannada, Hindi and Tamil of their lines have not been checked by speakers |
| A Karnataka-wide set of 1,423 spoken questions in Kannada: all 31 districts, all 55 crops, every service, topics the app does not cover, single words, everyday and north Karnataka speech, and 172 sentences and names as Chrome's speech recognition wrote them. No question was answered before the app had said it back, and the app never said back a different question from the one asked. Where a service covers the question and the words are in the lists, it said back the right question (service, district, crop, day) every time. See [docs/karnataka_test.md](docs/karnataka_test.md) (`tests/karnataka_set.py`, `tests/test_karnataka.py`) | Actual result, with the sentences sent as microphone input, not spoken. The sentences and the word lists were written by the same hand, so the set shows that the rules hold, not how well a farmer is understood. The Kannada has not been checked by a Kannada speaker |
| What the voice test of 5 December 2026 changed. A district's name said alone was heard right 13 times in 31, and with ಜಿಲ್ಲೆ ("district") after it 30 times in 31: the app now asks for "Kolar district". ಹೌದು and ಇಲ್ಲ said alone were heard right 2 times in 4, while the two-word replies (ಹೌದು ಸರಿ, ಇಲ್ಲ ತಪ್ಪು and four others) were read correctly as a yes or a no 12 times in 12: the Kannada prompts now ask for the two words. A district cut short in hearing (ಕೋಲಾ for ಕೋಲಾರ) is taken as the nearest name and said back (`docs/karnataka_test.md`) | Actual result, with synthetic speech from one voice, one clip of each, in Chrome on a Mac |
| 36 Kannada questions, 35 of them written from real Kisan Call Centre calls (data.gov.in). Typed, all 36 get the right result: 28 are answered by the right service, and 8 that nothing covers get a plain "I cannot answer". As submitted for Round 2 it was 30 right, with 2 that went to a wrong service (`tests/test_kannada_kcc.py`, `docs/kannada_voice_test.md`) | Actual result, tested as text. The Kannada wording has not been checked by a Kannada speaker |
| The same 36 questions as Kannada voice clips, as Chrome's Kannada speech recognition wrote them on 4 December 2026, read with today's rules. Of the 28 a service covers: 24 are said back correctly and answered after a yes, 3 price questions that name no district get "Which district are you in?", and 1 gets "Which crop?" because the crop was misheard. The 8 that nothing covers are not answered. None is said back wrongly. With the code and the listening as submitted for Round 2: 23 right, 2 asked first, 9 not understood and 2 that went to a wrong service; 7 of the 36 sentences were cut short at a pause (`docs/kannada_voice_test.md`, `tests/test_karnataka.py`) | Actual result. The hearing is that of 4 December 2026, with synthetic speech from one voice; the rules applied to it are today's |
| A pause in the middle of a sentence does not end listening. The page waits 2.5 seconds with nothing new, or for a second press of the button, and sends all it heard as one sentence (`tests/ui_check.py`) | Actual result with the stand-in microphone, and in the voice test above, where no sentence was cut and the answer came about 3.5 seconds after the last word. After a pause, more than 2.5 seconds said in one breath can still be cut. Not tried on a phone |
| 30 questions the app has no checked source for (how to grow, sow, water or store a crop, a loan, a soil test), in four languages, each asked in 6 situations: none of the 180 turns gets a service answer. "How to cultivate ragi?" used to be answered with the last forecast (`tests/test_no_source.py`) | Actual result, tested as text |
| A follow-up is carried over only to a service that can use it. A crop after a rain question, or "tomorrow" after a price question, gets "Please tell me the full question" and not the last answer again. Follow-ups joined in other common ways ("How about Mandya?", ಮಂಡ್ಯದಲ್ಲಿ ಹೇಗಿದೆ?, कल कैसा रहेगा?, நாளை எப்படி?) are still carried over (`tests/test_no_source.py`) | Actual result, tested as text |
| Every name of all 31 districts, in Kannada, Hindi, Tamil and Latin letters, is read as that district and no other (`tests/test_router.py`) | Actual result, tested as text |
| The backend-analysis page reports each turn as the server handled it: how it came in, what it was read as, the rule, what the app did, the source and its rows. Its numbers at the top are counted from the turns and add up. It shows one conversation, the one named in the link, and never a key. Words a visitor typed are shown as text, not run as markup (`tests/test_analysis.py`, `tests/ui_check.py`) | Actual result |
| The ranking, the routing rule, the evidence and the conversation record that judge mode shows are what the app did (`tests/test_conversation.py`) | Actual result |
| With the conversation record handed on, 32 of 40 scripted follow-up conversations are answered at once, against 8 of 40 with each sentence read on its own; no wrong answer either way (`tests/record_check.py`) | Actual result, on conversations written for the check and typed. Not a measure of real use |
| Hindi written in Latin letters, as a voice keyboard set to Hinglish types it, reaches the right service, district and crop, and keeps the safety rules (`tests/test_router.py`, `tests/test_dialogue.py`) | Actual result, tested as text |
| A price answer is a dated AGMARKNET report read back. For all 212 district and crop pairs in the file of 4 December 2026, the answer holds no number that is not in its reports, names the date, and says how old the price is. Dry chilli is never given as "chilli": a form of a crop is named as the source names it (`tests/test_mandi.py`, 34 tests) | Actual result. The 293 rows are real: read from data.gov.in on 5 December 2026 and checked with a checksum. The live reader was run only against a stand-in: the same request was made by hand in a browser and answered, but the reader itself has not been run with a key |
| The round button through Wispr Flow's Voice Interface API: one press records, the page hears the voice stop, 16 kHz sound goes to Flow with the page's language first and then Hindi and English, the app's names as dictionary and the app's question as context; what Flow writes is said back; if Flow cannot be reached the page goes back to the browser's listening (`tests/test_flow.py`, `tests/ui_check.py`) | Actual result against a stand-in for Flow that checks each request against Flow's published schema. No call has been made to Flow itself: that needs a key |
| Words that arrive in the box in one step, as from the Wispr Flow app, are sent on their own and said back; a short dictated reply too; words typed key by key wait for Ask (`tests/ui_check.py`) | Actual result in headless Chromium with text inserted in one step. Not yet tried with the Flow app |
| After the app asks a question aloud, it listens for the reply by itself, once, and for a short reply only until the first pause (`tests/ui_check.py`) | Actual result with the stand-in microphone and loudspeaker |
| 39 sentences of the Karnataka set as Chrome wrote them from Kannada voice clips on 5 December 2026: 26 are said back as the question meant, 4 get a question first, 9 are not answered (5 of them are topics the app does not cover). None is said back as a different question (`docs/karnataka_test.md`) | Actual result, with synthetic speech from one voice, one clip of each |
| Dictating into the text box with Wispr Flow works in Kannada, Hindi, Hinglish and Tamil | Prototype assumption. Flow lists these languages; no sentence has been dictated into this prototype with Flow yet |
| The app also starts and answers on Python 3.11 and 3.12 (a start-and-answer check, not the full tests) | Actual result |
| On Python 3.14, in a GitHub codespace on 30 November 2026, the app started and answered, and `tests/record_check.py` gave the same numbers | Actual result. The pytest tests were not run there: pytest is not installed in that codespace |
| The app runs on Python 3.9 and 3.10 | Prototype assumption. The code keeps to the grammar of 3.9 (checked), but was not run on 3.9 or 3.10 |
| 197 of 197 page checks pass in headless Chromium (`python tests/ui_check.py`), in all four languages, at a phone's size (390 by 844), with a stand-in microphone and loudspeaker | Actual result |
| A seller's offer in any of the four languages is read for its item, price and unit, said back, and listed only after a yes and only with the phone's place. A question is never taken for an offer, and none of the 1,423 spoken questions is. A buyer fifty metres away sees the listing with its distance; the buyer's place is not kept. The seller can stop it at once, and it ends after four hours. A buyer who asks, with how much, is given no code until the seller says yes, by voice or by a tap; a no gives nobody a code. Nothing about the buyer reaches the seller but the request, the code and a rough distance; whoever picks the item up may refuse it, and the seller is told (`tests/test_nearby.py`, 243 tests; 22 page checks). Each of the 78 fresh items is read from a seller's sentence in all four languages, and a name inside a longer name is one item, not two: capsicum is not also chilli | Actual result as text, with a made-up place for each phone. Not yet tried with real phones' locations, a seller's voice, or Wispr Flow |
| The page follows the language of the words: Kannada dictated on the English page is said back in Kannada, a yes in Tamil is taken as a yes and the answer is given in Tamil; a question that changes language half way is read as one question (`tests/ui_check.py`, `tests/test_install.py`) | Actual result with text inserted in one step. Not yet tried with the Flow app |
| A browser that opens the app keeps nothing from it: every reply carries `Cache-Control: no-store`, no cookie is set, and after a whole conversation in a tab there is no storage, no kept copy and no service worker. The one exception is a customer made on the setup page, kept in that browser until "Remove it from this browser". The manifest and icons a phone needs to put the page on its home screen are served (`tests/test_install.py`, `tests/ui_check.py`) | Actual result in headless Chromium. Putting the page on the home screen of a real Android phone has not been tried yet |
| The judge-mode list of thirteen sentences does what it says in each of the four languages (`tests/test_examples.py`) | Actual result |
| A real Open-Meteo reply for Tumakuru, recorded on 27 November 2026, is read correctly | Actual result |
| The live forecast is fetched and read on a machine that can reach Open-Meteo | Actual result. In a GitHub codespace on the morning of 30 November 2026, rain questions were answered from live forecasts for Kolar (on the page in Chrome, with the follow-up "And tomorrow?"), Udupi and Bengaluru North. The weather code has not changed since; the conversation rules and the page's listening have. If the fetch fails, the app says so, and judge mode gives the reason |
| Just after midnight in India the forecast service's list still starts with yesterday, so "tomorrow" was a day early. The days are now read by their dates (`tests/test_weather.py`) | Actual result. Seen on the live page at 00:05 on 30 November 2026, then fixed |
| A second question typed or dictated into the box replaces the first instead of being added to it (`tests/ui_check.py`) | Actual result. Seen on the live page on 30 November 2026, then fixed. Not yet tried with a voice keyboard |
| `docker compose up --build` built the image on the real `python:3.12-slim` base and started the app, in a GitHub codespace on the morning of 30 November 2026: the main screen answered on port 8000 and a rain question for Bengaluru North was answered from a live forecast | Actual result for the code of that morning. The Docker files have not changed since, but the build has not been run again with the later changes to the conversation rules and the page |
| The browser hears Hindi, Tamil and English well enough for these sentences, and hears Kannada spoken by a person through a microphone | Prototype assumption. Only Kannada has been tested, and only with synthetic speech (the two lines on the Kannada voice test above). `/check` is the test with a person |
| The device has a voice for the language, to read answers aloud | Prototype assumption. If not, the app shows the text in the language and reads in English. On the Mac used for the voice test, Chrome lists a voice for each of the four languages; the spoken answers were not listened to in that test |
| The Kannada wording is natural and correct | Prototype assumption. Read again line by line on 29 November 2026; not yet checked by a Kannada speaker |
| The Hindi and Tamil wording, and the Hindi and Tamil word lists, are natural and complete | Prototype assumption. Written on 29 November 2026; not yet checked by a speaker of either language |
| Farmers reach the right service on the first try | Future pilot target. No farmer has used this |

There are no user studies, survey results, pilot outcomes or accuracy figures for this prototype.

## Tests

    python -m pytest -q            # needs only pytest
    python tests/ui_check.py       # needs Playwright; saves screenshots
    python tests/readme_shots.py   # needs Playwright; remakes the pictures in assets/
    python tests/record_check.py   # 40 conversations, with and without the conversation record

The forecast used in most tests is made-up test data, there to check the arithmetic. One test uses a
real recorded reply. The mandi tests use the real rows of 4 December 2026. No test calls Wispr Flow or
data.gov.in: stand-ins take their place and check what the app sends.

## What is where

    app.py                        starts the server
    krishi_voice/languages.py     the four languages and the tags the browser's speech tools use
    krishi_voice/catalogue.py     services, districts, crops and the words that point to them
    krishi_voice/strings.py       every line the app speaks or shows, in all four languages
    krishi_voice/router.py        reads one sentence: service, district, crop, yes or no
    krishi_voice/dialogue.py      the conversation rules, turn by turn: ranking, routing, evidence, steps
    krishi_voice/examples.py      the test sentences of judge mode and of the listening check
    krishi_voice/weather.py       live forecast and its summary
    krishi_voice/prices.py        reads data/prices.csv
    krishi_voice/mandi.py         mandi price reports: the dated files and the live data.gov.in reader
    krishi_voice/flow.py          Wispr Flow: the Voice Interface API client, the names handed to Flow, the kit
    krishi_voice/nearby.py        sellers nearby: reading an offer, the listings, the distance to a buyer
    krishi_voice/server.py        the web server, the test log and the listening check
    krishi_voice/platform.py      the voice service router: a customer's config, the ranking, one turn
    customers/                    the demo customers of the router, one JSON file each (all made up)
    static/                       the pages (HTML, CSS, JavaScript; no libraries): the farmer's page,
                                  the backend-analysis page, the listening check, the setup page of the
                                  router; the manifest and icons that let a phone put the page on its home screen
    data/prices.csv               the owner's price file (header only)
    data/mandi/                   dated AGMARKNET price reports, in the source's own columns
    flow/                         dictionary and snippet files for the Wispr Flow app to import
    tests/                        automated tests, the page check, the record check and the screenshot script
    docs/                         run it, architecture, the conversation record, demo script, judges'
                                  walkthrough, three review sheets, the Kannada voice test, the Karnataka
                                  test, open data sources, Wispr Flow, the Android phone demo
    prompts/                      the Round 1 build prompt this prototype follows
    Dockerfile, docker-compose.yml, .env.example

## Limits you should know

- Karnataka only: its 31 districts, and 55 crops. Towns and taluks are not recognised yet: the app asks
  for the district. A forecast is for the district's headquarters town.
- A spoken question takes one more turn than before: the app says it back and waits for a yes. This is
  slower, and it is the price of not answering a misheard question. If the yes itself is not heard, the
  app asks again; the Yes and No buttons on the screen always work.
- A mandi price is a report for a past day. Without `DATA_GOV_IN_API_KEY` the newest the app has is 4 December
  2026, and every answer says how many days old it is. With the key the newest day the service has is used,
  which on a Sunday or early in the day is still a past day. Markets report their own varieties and grades, so
  one crop can have many prices in one district: the answer gives the range and the screen lists every row.
  Three districts (Hassan, Tumakuru, Yadgir) had no report on 4 December.
- Listening through Wispr Flow has been tested only against a stand-in, not with a real key, and the Flow app
  has not yet been used to dictate into the page. A public link with a Flow key would let any visitor use the
  owner's key; the app caps this at 40 sentences a minute.
- Schemes other than PM-KISAN and crop insurance have no open source the app can read today.
  [docs/data_sources.md](docs/data_sources.md) lists what was checked and what each would need.
- There is no crop guide. The app cannot say how to grow, sow, feed, water or store a crop. It says that it
  cannot answer, and gives the helpline.
- A sentence is routed by its words. A question that uses a service's word for something else can still be
  taken for that service. One form is caught: "How much rain does ragi need?" (a crop, "how much", a weather
  word, "need" and nothing else) is read as a question about the crop. The card names the service, the
  source and the time, so the farmer can see what was answered.
- The round button keeps listening through pauses, so that a pause does not cut the farmer off. It sends the
  sentence 2.5 seconds after the browser last wrote something down, which in the voice test was about 3.5
  seconds after the last word. A second press sends at once. The browser writes words down only at a pause,
  so after a pause, more than 2.5 seconds said in one breath can still be cut. In a noisy room the browser
  may keep hearing other voices; then the second press, or a limit of 20 seconds, ends listening. Not tested
  with real noise.
- The listening check (`/check`) still listens the old way, one sentence up to the first pause, so the
  confidence it shows is somewhat higher than the main page gets.
- A follow-up is recognised by a short list of joining words. One that is worded with a word outside the
  list gets "Please tell me the full question" or the helpline. It does not get the last answer again.
- The conversation record holds a district, a crop and the last service. It is not a memory of the farmer:
  it is emptied by "Start over" and lost when the server restarts.
- Kannada, Hindi, Tamil and English only. A sentence in another script gets "I work in Kannada, Hindi, Tamil
  and English for now".
- The Hindi and Tamil are standard written forms with some loan words and spoken forms. Regional words are
  mostly not in the lists yet, and a misheard district name is corrected only when it is in Latin letters.
- The round button needs Chrome or another browser with speech recognition, and the internet.
  The browser sends the audio to its own speech service; this app's server only ever receives text.
- The server keeps the conversation text in memory for the test log and forgets it on restart. The
  test log shows one conversation at a time, the one whose id is in the link (`LOG_PAGE` in `.env.example`).
- Insurance and PM-KISAN answers say where to go. They cannot see a policy or a payment.

## Credits

Weather data by [Open-Meteo.com](https://open-meteo.com/). The app names it in every weather answer.
Open-Meteo's free service is for non-commercial use.

The colours are the navy and the blue of the Abigail Creations mark.

Built during the hackathon by Jenisha T.
