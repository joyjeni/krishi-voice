# Architecture

## One picture

    Farmer speaks                                   Farmer dictates or types
         |                                                   |
    Round button                                        Text box
    browser speech recognition                          (Wispr Flow or any voice keyboard)
    kn-IN, hi-IN, ta-IN or en-IN: text + confidence          |
         |                                                   |
         +----------------------+----------------------------+
                                |
                    POST /api/turn  (text only, never audio)
                                |
                      krishi_voice/dialogue.py   the rules for one turn
                         |          |
             krishi_voice/router.py     session memory: district, crop,
             word lists in       last question, last service
             four languages
                         |
        +--------+-------+--------+-----------+-----------+
        |        |                |           |           |
     Weather   Pest advice     Mandi price  Insurance,   Helpline
     live      fixed line      owner's      PM-KISAN     fixed number
     Open-     strings.py      CSV file     fixed line
     Meteo
                                |
                 reply: what to say, what to show, which buttons, each in
                 all four languages, and "explain": how this turn was decided
                                |
             Page shows the answer card with "Source: ..., time" in the language
             chosen at the top, and the browser reads it aloud in that language
             (if the device has a voice for it; otherwise in English, and it says so)
                                |
             Judge mode, when asked for, shows "explain" under the answer

## The pieces

| File | Job |
|---|---|
| `static/app.js` | Listens, sends text to the server, shows the reply, reads it aloud, draws judge mode. Holds no answers |
| `static/check.js` | The listening check at `/check`: what the browser heard for five test sentences |
| `krishi_voice/server.py` | Serves the pages, `/api/turn`, `/api/read`, `/api/ui`, `/api/health` and the test log `/log` |
| `krishi_voice/dialogue.py` | The conversation: the check of what was understood, questions, misses, buttons, answers. For each turn: the ranking of the six services, the routing rule, the evidence, the conversation record and the steps of the decision |
| `krishi_voice/router.py` | Reads one sentence against the word lists |
| `krishi_voice/languages.py` | The four languages: code, own name, and the tag the browser's speech tools use |
| `krishi_voice/catalogue.py` | The lists: 6 services, the 31 districts of Karnataka, 55 crops, the topics no service covers, yes and no words, look-alike words, each with its names and words in all four languages |
| `krishi_voice/examples.py` | The test sentences of judge mode and the listening check, in all four languages, with what each must do |
| `krishi_voice/strings.py` | Every spoken or shown line, in all four languages |
| `krishi_voice/weather.py` | Fetches the Open-Meteo forecast, keeps it 30 minutes, summarises it |
| `krishi_voice/prices.py` | Reads `data/prices.csv` |
| `krishi_voice/farm.py` | The owner's farm model, when one is set up: answers, and the district of a place |

Python standard library only. No framework, no database, no build step.

## One turn, step by step

1. The page sends `{kind, text, confidence, source, session_id}`. `kind` is `utterance`, `silence`,
   `button` or `start`. `source` is `mic` or `typed`.
2. Nothing heard: "Please say it once more." Two misses in a row bring up four large buttons and the helpline.
3. A sentence in a script the app does not serve (Telugu, Malayalam, Urdu and others): "I work in Kannada,
   Hindi, Tamil and English for now", and the helpline.
4. From the microphone only: confidence below 0.5 gets "Please say it again, slowly" once.
   The page keeps listening through pauses and sends the whole sentence 2.5 seconds after the last word, or
   on a second press of the button. A sentence heard in several parts carries the lowest confidence of its
   parts.
5. The router scores each service by the words it finds, in any of the four languages. Strong words
   count 2, weak words count 1.
6. The rules in `dialogue.py` then pick one of: answer, ask which of two, ask "Is this about X?",
   ask for the district or crop, ask for the full question, say "I share only checked answers. For questions about X, please call the farmer helpline" for a
   topic no service covers, or say "I am not sure" with the helpline. One word is never answered straight
   away: the app asks "Is this about X?" first.
   **A question that came by microphone is never answered before the farmer has said yes to it.** When the
   service, and the district and the crop it needs, are known, the app says back what it understood: "I
   understood this: you want the mandi price of tomato in Kolar district. Is that right?" Yes: it answers.
   No: it drops the district and the crop it took from that question, and asks again. The browser's
   confidence does not decide this. In the voice tests, sentences with a wrong word came with a confidence
   of up to 0.79 (`docs/kannada_voice_test.md`, `docs/karnataka_test.md`).
   Typed text is not said back, because the farmer has already seen it in the box. Words that a voice
   keyboard such as Wispr Flow put in the box, and words Wispr Flow's API wrote down, are spoken words:
   they are said back like the microphone's (`docs/wispr_flow.md`). A reply
   that gives no answer ("There is no price report for this crop and market yet", "For questions about fertilizer, please call the farmer helpline") is not
   held back by the check.
   Because the district is said back, a spoken district that was cut short in hearing (ಕೋಲಾ for ಕೋಲಾರ) is
   taken as the nearest name, when one name is clearly nearest (`router.guess_district`). A typed one is
   never guessed.
7. The reply carries the spoken text, the answer card with its source line, and any buttons, each in all
   four languages. The page shows and speaks the one chosen at the top. Every turn is added to the test log.
8. The reply also carries `explain`: how the turn arrived, the reading of the sentence (each service's
   score and the words behind it), the steps taken, the kind of source, and what is remembered now.

States the page can be in: `GREET`, `LISTEN`, `CONFIRM`, `ASK`, `ANSWER`, `BUTTONS`.
These match the Round 1 prompt's GREET, LISTEN, CONFIRM, ROUTE, ANSWER and FOLLOW-UP. Routing happens
inside one turn, so it is not a state the page waits in. A follow-up is a normal question that
arrives when the last service is still remembered.

## Judge mode: how each answer was chosen

Each step shown in judge mode is written by a call to `_note()` at the line of `krishi_voice/dialogue.py` where
that decision is made. There is no second description of the rules that could fall out of step with
the code: if a rule changes, its sentence sits beside it. `tests/test_explain.py` checks the steps for
the main paths, and `tests/test_examples.py` checks that the thirteen sentences judge mode offers do
what the list says, in each of the four languages.

The ranking, the routing rule and the evidence follow the same principle. `_rank()` scores all six
services for the sentence, and `_route()` decides from that table and from nothing else, so the table on
the panel is the one the decision was read from. Each fact an answer uses is noted, with its origin, at
the line that uses it (`_fact()`, `_known()`). `tests/test_conversation.py` checks them, and
[conversation_record.md](conversation_record.md) explains the three and gives the measured numbers.

A question with no checked source is never answered from the nearest service. "How to cultivate ragi?"
names a crop and has no service word. It is not a follow-up, because it says more than a place, a crop, a
day and joining words (`spare_words()` in `krishi_voice/router.py`), so the last question is not carried
over to it. The app has no crop guide, so it says "I share only checked answers. For this question
about ragi, please call the farmer helpline", with the number. `tests/test_no_source.py` asks 30 such questions in 6
situations each. A real follow-up is carried over only to a service that can use it (`_misfit()` in
`krishi_voice/dialogue.py`): a crop is never carried to a forecast, and "tomorrow" never to a price.

Four switches exist for testing, and each one writes itself into the steps and the log:

| Sent with the turn | Effect |
|---|---|
| `simulated: true` | The turn is recorded as a stand-in for the microphone ("mic (simulated)") |
| `forecast_down: true` | The forecast is treated as unreachable for this one turn |
| `new_question: true` | A question the app was waiting on is dropped, so the sentence is read as a new question |
| `alone: true` | The conversation record is emptied before a new question, so the sentence is read on its own. A reply to a question the app has just asked still counts |

None of them changes a rule. They only choose which rule is exercised.

## Four languages

The language is the page's choice, made with the four buttons at the top (or `?lang=` in the address, or
the browser's own language on a first visit, when that is Hindi, Tamil or Kannada; any other browser,
one set to English included, starts in Kannada). It decides three things in the browser: the language the
round button listens in, the wording shown, and the voice that reads the reply. The server does not need to
be told: every reply carries every line in all four languages, and the router tries every word list on
every sentence. So a farmer can switch language in the middle of a conversation, mix languages in one
sentence, and keep the same memory.

Each script is matched the way its language builds words (`krishi_voice/router.py`):

| Script | Rule | Why |
|---|---|---|
| Latin letters | Whole words and phrases. A misheard district name is matched to the nearest known one | English, and Kannada, Hindi or Tamil typed in Latin letters |
| Kannada | A listed word may be the start of a longer form. Names must start a word. A word followed by the joining sign belongs to another word | Kannada adds endings: ತುಮಕೂರು, ತುಮಕೂರಿನಲ್ಲಿ |
| Tamil | A listed word may be the start of a longer form. Names and short words must start a word, except a few short words that also end compounds | Tamil adds endings and joins words: கரும்பு, கரும்பில்; கனமழை |
| Devanagari (Hindi) | Whole words, with the plural and oblique forms of a noun. Before matching, the nukta dot, the two nasal marks, a nasal letter written out before a consonant and the loan-word vowel are made the same on both sides | Hindi keeps words apart and changes endings in few, regular ways: कीड़ा, कीड़े, कीड़ों. The same word is spelt प्याज or प्याज़, हाँ or हां |

Look-alike words (`LOOKALIKES` in the catalogue) are set aside before a Kannada or Tamil word is looked
for. Hindi words are matched whole, so they need none.

Hindi has one more rule, in the wording itself: a first-person verb such as "I will not guess" differs for
a man and a woman, and the device may read it in either kind of voice. The Hindi lines are written without
such forms, and a test (`tests/test_strings.py`) keeps them so.

To add a language: add it to `languages.py`, give every line in `strings.py` its wording, give every
service, district and crop in `catalogue.py` its name and its words, add its sentences to `examples.py`,
and add a matching rule to `router.py` if its script needs one. The tests then name what is missing.

## The farm model: off unless the owner sets one up

With no `FARM_MODEL_URL`, no language model is in the answer path:

- The hackathon rule: the app must start and show its main screen with no secret keys.
- A farmer may act on the answer. A fixed, reviewed line or a number read from a named source can be
  checked. A generated sentence cannot.
- The same sentence always gives the same result, and judge mode and the test log show why.

On 9 December 2026 the owner decided to add one, because too many real questions got only the helpline.
`krishi_voice/farm.py` asks the model the owner chooses (an OpenAI-compatible endpoint, or a Gradio Space
such as one running KissanAI's Dhenu2) in three places, and nowhere else:

| Where | What the model does |
|---|---|
| A farm question no service covers ("How to grow peanut?"), a sentence with no service word, and a follow-up to such an answer | Writes the answer, in the language of the question |
| A pest or disease question | Writes the answer, chemicals and doses included (the owner's choice). If the model cannot be reached, the fixed safety line answers as before |
| The app asked for the district and heard a place instead ("I live in Vidyaranyapura") | Names the district, from the list of 31 only. A spoken one is said back before the answer |

Prices and the rain forecast never come from the model: its instructions forbid them, and those two
services are routed before the model is ever asked. Every model answer is marked "AI answer" on the card,
names the model in its source line ("an AI model; written for this question and not checked by a person"),
ends with "This answer is from an AI and can be wrong" and the helpline, and its source kind in judge mode
and the analysis page is `model`. A spoken question is still said back before the model is asked. If the
model cannot be reached, the app says so and gives the helpline; it does not guess.

## The eight failure cases

| Case | What the app does |
|---|---|
| Speech unclear | Asks once to say it again slowly. Any spoken question is said back as the app understood it, and answered only after a yes |
| Wrong language | "I work in Kannada, Hindi, Tamil and English for now", and the helpline |
| No data available | "data.gov.in has no tomato price for Kolar district, or any other Karnataka district, in the last 30 days", then the APMC market and the helpline. With no key: "There is no price report for this crop and market yet" |
| Network failure | "The weather forecast is not available just now. Please ask again in a little while." For prices: "data.gov.in is not answering just now", with the helpline, and no price from any file. Judge mode adds the reason, and the terminal prints the full error |
| Ambiguous request | "Is this about Pest and disease advisory or Crop insurance?" with two buttons. The same when two services each have a clear word. One word alone: "Is this about Weather and rain?" |
| Follow-up lacks context | "Please tell me the full question, and I will find the right service for you." |
| Hallucination risk | With no farm model, nothing is generated, and a request for a chemical or a dose gets "For your safety, please take the medicine name and dose only from them". With one, its answers are marked as AI, carry "can be wrong" and the helpline, and never give a price or a forecast |
| Source unavailable | The card says "Source: no checked source for this yet" |

Each one has a test in `tests/test_dialogue.py`, and the judge-mode list shows each one in every language.

## What the app depends on, and what happens if it goes away

| Dependency | Used for | If it becomes costly or stops |
|---|---|---|
| Browser speech recognition (Web Speech API) | The round button | The text box still works with any voice keyboard or typing; the page says so |
| Browser speech synthesis | Reading answers aloud | The answer is always on screen in large text; without a voice for the page's language it is read in English, and the page says so |
| Wispr Flow | Dictating into the text box. It is the speaker's own app; its speech API for apps is given by exclusive access, so this app does not call it | Any other voice keyboard, or the round button |
| Open-Meteo forecast | Weather answers | The app says the forecast is not reachable. The fetch is one function in `weather.py`, so another provider can replace it. The free service is for non-commercial use; a commercial launch needs a paid plan or another source |
| `data/prices.csv` | Mandi prices | With no rows, the app says it has no price and gives the helpline |

## Privacy

- The browser's speech recogniser sends audio to the browser vendor's speech service. This app's
  server never receives audio.
- The server receives the text of each sentence and keeps it in memory for the test log, up to 200
  turns per session and 200 sessions. Nothing is written to disk. Restarting clears it.
- The test log shows one conversation at a time: the one whose id is in the link the page gives. The
  id is a random 12-character value made by the server. `/log` with no id shows no turns. The owner can
  list every conversation on their own machine by starting the app with `LOG_PAGE=all`.
- `/api/read` (used by the listening check) reads one sentence and keeps nothing.
- No names, phone numbers or locations are asked for. The district is kept for the session only.
- The page stores two things in the browser: the chosen language, and whether judge mode is open.

## One voice engine, many customers

Krishi Voice is the first customer of a voice service router (`krishi_voice/platform.py`). Every other customer is
a config: a JSON file in `customers/` (five made-up demo customers), or the one made on the setup page (`/setup`),
which the page keeps in that browser and sends with each turn.

    Caller speaks or types                 the same page, the same Wispr Flow button and box
              |
    POST /api/route  {customer, keep, kind, text, ...}     (Krishi Voice stays on /api/turn)
              |
    platform.Router.turn
      reads the sentence against the customer's services and knowledge base, with router.py's matching rules
      decides: clear, two that fit equally, a weak hint, or nothing
      by voice: says it back and waits for a yes; typed: answers
      after an answer: offers the customer's request; asks each detail by voice; says the request back;
      numbers it after a yes
              |
    reply in the shape of /api/turn's, plus "keep": the conversation state, sent back with the next turn

The router keeps no conversation on the server: `keep` travels with the page and is checked against the customer
on every turn, so any copy of the server can take any turn. Its turns go to the same test log and analysis page.
Nothing is generated: every answer is the customer's own text, and the card names it. The config format, the
rules and the limits are in [voice_router.md](voice_router.md).

## Hosting a live link

The server listens on `HOST` and `PORT`. A hosted copy must be served over HTTPS, because browsers
allow the microphone only on HTTPS or on localhost. Any host that can run the `Dockerfile` and put
HTTPS in front of port 8000 will do. Leave `LOG_PAGE` at its default (`own`) on a public link.
[run_it.md](run_it.md) has the ways to run it, including one with nothing installed.
