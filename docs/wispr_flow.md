# Krishi Voice and Wispr Flow

Krishi Voice is for a farmer in Karnataka who asks a question aloud, in Kannada first. Wispr Flow is how that
voice becomes words. This page lists every Wispr Flow feature the app uses, where in the code, and how far each
has been tested. Written 5 December 2026, languages section revised 7 December 2026.

## Three ways a farmer's voice gets in

| Way in | Who it suits | What Wispr Flow does | What Krishi Voice does |
|---|---|---|---|
| 1. The round button, heard by Flow's API | A farmer on any phone or computer, with nothing installed | Writes down the recorded sentence, in the page's language or in Hindi or English, with the app's own names as a dictionary | Records until the voice stops, sends the sound, says the question back, answers after a yes |
| 2. The Wispr Flow app typing into the box | A farmer with Flow on an Android phone or iPhone; a help-desk worker at a Raitha Samparka Kendra or an FPO with Flow on a computer | Types what was said into the box, with the user's own Flow dictionary and snippets | Sees that the words arrived in one step, sends them with no button press, says the question back, answers after a yes |
| 3. The browser's own mic | On the demo page, the small "Browser mic" in the box, to compare with Flow; with `KRISHI_MIC=both`, the big button when there is no Flow key | Nothing | The browser's own speech recognition (Chrome) |

Way 1 is on when the server has `WISPR_FLOW_API_KEY`. Way 2 needs no key at all. Way 3 is the fallback, and
the page drops to it by itself if Flow cannot be reached.

## The Flow features used

| Wispr Flow feature | How Krishi Voice uses it | Where | Tested |
|---|---|---|---|
| Voice Interface API, REST: `POST /api/v1/dash/api` with 16 kHz WAV as base64 ([docs](https://api-docs.wisprflow.ai/rest_api_transcribe)) | The page records with the microphone, hears from the sound level when the farmer has stopped (1.2 seconds of quiet, 0.8 for a short reply), writes a 16 kHz WAV and sends it through the app's server | `static/app.js` (`listenWithFlow`), `krishi_voice/flow.py` (`Ears`), `POST /api/listen` | Against a stand-in for Flow that checks every request against the published schema: 26 tests and 8 page checks. **Not yet called with a real key** |
| `language`: a short list of codes | The language picked on the page (Kannada by default) goes first, then Hindi and English, so Flow picks among two or three languages and not among a hundred. Flow's documentation says leaving the list out "is less accurate". Kannada and Tamil are never sent together: Flow's help pages list Hindi and English among the languages it can tell from speech, not Kannada or Tamil, and say to choose only one such language at a time. `WISPR_FLOW_ONE_LANGUAGE=1` sends the page's language alone | `languages_for`, `build_request` | As above. Whether Flow keeps to Kannada when Hindi and English are also offered is the second thing to measure with a key |
| `detected_language` in Flow's reply, and the script of the words | The page follows the language spoken: words in Kannada, Devanagari or Tamil letters turn the page, the reading voice and the listening to that language, with no button pressed | `static/app.js` (`followLanguage`) | 5 page checks and 12 tests, as text and with a stand-in for Flow. Not yet with Flow's own words |
| `context.dictionary_context`: names the user may say | The app's own word lists, in that language. For a new question: the six services, 31 districts, 55 crops. After "Which district?": only the districts. After "Which crop?": only the crops. After "Is that right?": the yes and no words first | `dictionary_context` | As above. This is aimed at the weakest point of the browser's hearing: a district said alone was heard right 13 times in 31 (`docs/karnataka_test.md`). Whether Flow does better with the dictionary is the first thing to measure with a key |
| `context.conversation` and `context.content_text` | The question the app has just asked aloud is sent along, so a one-word reply is heard as a reply to it | `build_request` | As above |
| `context.app` | `{"name": "Krishi Voice", "type": "ai"}` | `flow.APP` | As above |
| Dictation into any text box (Mac, Windows, iPhone, Android) | The box is the place for it. Words that arrive in one step (a paste, or a keyboard committing a phrase) are sent on their own after 1.3 seconds, and go as spoken words, so they are said back. The cursor returns to the box with the old words selected, so the next dictation replaces them: a whole conversation needs no mouse and no Ask button | `static/app.js` (the `input` handler on the box) | 6 page checks, with text inserted in one step. **Not yet tried with the Flow app itself** |
| Flow's languages: Kannada, Hindi, Hinglish and Tamil are in its list ([docs](https://docs.wisprflow.ai/articles/5949239711-speak-in-100-languages)) | All four page languages can be dictated. Hinglish (Hindi in Latin letters) is read across all six services | `krishi_voice/catalogue.py` | Hinglish and the three scripts are tested as text. Flow's page says other languages are "not yet as reliable" as English, and recommends choosing the languages by hand in Settings, General, Languages |
| Dictionary, with bulk import on desktop ([docs](https://docs.wisprflow.ai/articles/8955301725-how-do-i-bulk-import-for-dictionary-and-snippets)) | `flow/dictionary_kn.csv` and its Hindi, Tamil and English sisters: the services, districts and crops, one to a line, in the layout Flow imports. They are written from the app's own lists, and a test fails if they fall out of step | `python -m krishi_voice.flow`, `flow/` | The files match the lists and the layout rules (4 tests). Not yet imported into Flow |
| Snippets, with bulk import ([docs](https://docs.wisprflow.ai/articles/5784437944-create-and-use-snippets)) | `flow/snippets_kolar_kn.json`: say "ನನ್ನ ಜಿಲ್ಲೆ" (my district) and Flow types "ಕೋಲಾರ ಜಿಲ್ಲೆ"; say "ಟೊಮೆಟೊ ದರ" and Flow types the full price question for Kolar. The district name, the word the browser hears worst, is never spoken: it is stored. `python -m krishi_voice.flow mandya` writes the set for another district | `flow.snippets` | Every expansion is read by the app as the question meant (4 tests per language, 20 snippets each). Video cues too: say "ಟೊಮೆಟೊ ವಿಡಿಯೋ" and Flow types the full ask for tomato farm videos. Not yet imported into Flow. A snippet fires only if Flow writes the cue exactly, so the cues need a trial with a real voice |
| The phone page (the demo) | `KRISHI_MIC=keyboard`, the default. No microphone button: Wispr Flow's keyboard on a phone (or its app on a computer) types into the box. A globe key in the box, in Flow's lavender, puts the cursor there and says how to reach the Flow keyboard (hold 🌐, choose Wispr Flow, tap its mic; on a Mac, hold Fn). The language the page is in shows at the top and follows the words Flow writes; the four language buttons are at the foot. The speaker plays the reply and is Stop while it reads | `static/app.js` (`app.keyboard`, the globe key, `paintReplay`), `static/style.css` (the phone page), `App(mic=)` in `krishi_voice/server.py` | 11 page checks: no microphone button, the greeting, the language at the top and the foot, nothing wider than the phone, the globe key and the line under the box, a dictated question said back without being read, Play and Stop, Yes read at once, the page following Kannada |
| Wispr Flow first, the browser's mic beside it | `KRISHI_MIC=flow`. The big round button is Wispr Flow's, in Flow's lavender (`#f0d7ff`) and near-black ink; pressed, it puts the cursor in the box and says which key starts Flow on that device (Fn, Ctrl + Win, or Flow's button on a phone), and after 12 seconds with nothing from Flow it says what to check. With a Flow key it records for Flow's API instead. The browser's own speech recognition is a small "Browser mic" inside the box, to compare | `static/app.js` (`useFlowApp`, `listenWithBrowser`, `paintMic`, `flowGo`), `App(mic=)` in `krishi_voice/server.py` | 10 page checks: the mark and the colours, the cursor, no browser listening from the big button, a dictated question and yes, the small mic listening with the browser and the reply heard the same way, `?mic=both` |
| Wispr Flow and the browser, side by side | Once both have been used, a panel under the box lists each spoken question: who wrote it down, the words, what the app understood, and whether it was understood the first time, had to ask for more, or was said back and then corrected; with a count for each. In English, for the jury | `static/app.js` (`noteTrial`, `paintCompare`) | 1 page check, with stand-ins for Flow and the browser |
| Showing where Flow is used | Flow's lavender on the steps above the box, on "Written into the box by a voice keyboard, such as the Wispr Flow app" and on the question on the answer card. Wispr's own logo takes the place of the sound-wave mark once the official file is put at `static/wispr-flow-logo.svg` or `.png`; the app does not draw the logo | `static/style.css` (`--flow`, `.flow-mark`, `.has-flow-logo`), `flow_logo` in `krishi_voice/server.py` | 156 page checks pass; the logo slot seen with a stand-in file on 9 December 2026 |
| Auto-edits: punctuation, capitals, tidied speech | The app reads "Kolar.", "ಹೌದು, ಸರಿ." and "What's the price of tomato in Kolar?" the same as the bare words | `krishi_voice/router.py` | Checked as text on 5 December |

Not used, on purpose: Command Mode rewrites text, and the app must act on the farmer's own words. Styles and the
Notetaker are for writing and meetings.

Next, with a key: Flow's WebSocket API with short-lived client tokens, so the words appear while the farmer is
still speaking ([docs](https://api-docs.wisprflow.ai/introduction)).

## Switching it on

**The API (way 1).** Put the key in the environment of the server, never in the repository:

    WISPR_FLOW_API_KEY=...        # in .env for docker compose, or exported before  python app.py

The key is sent only to Flow, in the Authorization header. It is never sent to the page, logged or printed.
The app caps its use at 40 sentences a minute across all visitors, because a public link would let anyone
spend the owner's key.

**The Flow app (way 2).**

1. In Flow, open Settings, General, Languages and choose Kannada, with Hindi, Hinglish or English if wanted.
   On Android: Settings, Languages, Add more, choose, Done, then Save; there is no automatic detection there.
   Do not choose Kannada and Tamil together
   ([Flow's help page](https://docs.wisprflow.ai/articles/3191899797-use-flow-with-multiple-languages)).
2. On a Mac or Windows computer: Dictionary, Import, and choose `flow/dictionary_kn.csv`. Then Snippets,
   Import, and choose the snippets file for your district. Flow syncs both to the phone.
3. Open Krishi Voice, put the cursor in the box, and speak with Flow (hold Fn on a Mac, Ctrl and the Windows
   key on Windows, Flow's floating button on Android, or the Flow keyboard on an iPhone). Do not press Ask.
4. After a question through Flow, the page does not read the reply aloud by itself: Flow's phone keyboard stops
   recording when other sound plays ("Calls and other audio interruptions stop recording, and it does not
   resume automatically",
   [Flow's help page](https://docs.wisprflow.ai/articles/7453988911-set-up-the-flow-keyboard-on-iphone)), and
   the microphone would also hear the app's own voice. Tap **Play the answer** to hear it (it turns into **Stop** while it reads), and let it finish
   before the next dictation. `?read=always` reads every reply; `?debug=1` shows on the page what Flow did in
   the box, for a phone with no console.

[android_demo.md](android_demo.md) has the phone steps and the sentences for a demo.

## What is sent where

- Way 1: the sound goes from the page to this app's server and on to Wispr Flow. The app does not keep the
  sound. The words Flow returns are kept in memory for the test log, like any other turn.
- Way 2: Flow hears the user on their own device, under their own Flow account. The app receives only text.
- Way 3: the browser sends the sound to its own speech service. The app receives only text.

## What is not known yet

- How well Flow writes Kannada farm speech, with or without the dictionary. No Kannada sentence has gone
  through Flow in this project.
- Whether a Kannada snippet cue fires reliably.
- Flow writes one dictation in one language, and if the speaker changes language inside it, the language
  spoken longest is written
  ([Flow's help page](https://docs.wisprflow.ai/articles/4048537120-what-to-expect-from-flow-accuracy-and-known-limitations)).
  The app therefore follows the language from one question to the next. A question that is half Kannada and
  half English is read by the app's own word lists, whichever letters Flow writes the English words in; that
  has been tested as text only.
- How Flow on Android (a floating button) and on an iPhone (a keyboard) hand text to a web page. The page treats a paste, a drop, and any
  step of 8 or more characters as dictation, and after a dictated question any step of 2 or more. If a Flow
  keyboard hands over text letter by letter, the words still land in the box and Ask still sends them, but
  they would be answered as typed, without being said back.
- In a noisy place the sound-level check may not hear the voice stop. Then the second press, or the 20 second
  limit, ends the recording.

## Wispr Flow and the farm videos

- **Commands while videos show.** The page sends `showing: "videos"` with each recording; the server then hands Flow
  the word for video and the commands (play, stop, next video, voice on, voice off) in the page's language and in
  English, then the crop names (`flow.VIDEO_COMMANDS`, `dictionary_context(lang, "videos")`). When the words that
  come back are one of those commands, the page acts on the YouTube player itself (`videoCommand` in
  `static/app.js`) and sends nothing to the dialogue. This works the same for words typed by Flow's keyboard or app.
- **Dictionary and Snippets.** The video word and commands are in each `flow/dictionary_*.csv`; each
  `flow/snippets_kolar_*.json` has a "<crop> video" cue for the nine common crops.
- **What Flow does not do.** Flow writes speech down and tidies it; it does not translate and gives no timings
  ([request schema](https://api-docs.wisprflow.ai/request_schema)). The English lines read over a Tamil video are
  still written by hand. The app does not take a video's sound from YouTube, which YouTube's terms do not allow
  without the owner's permission.
