# Krishi Voice and Wispr Flow

Krishi Voice is for a farmer in Karnataka who asks a question aloud, in Kannada first. Wispr Flow is how that
voice becomes words. This page lists every Wispr Flow feature the app uses, where in the code, and how far each
has been tested. Written 5 December 2026.

## Three ways a farmer's voice gets in

| Way in | Who it suits | What Wispr Flow does | What Krishi Voice does |
|---|---|---|---|
| 1. The round button, heard by Flow's API | A farmer on any phone or computer, with nothing installed | Writes down the recorded sentence, in the language chosen on the page, with the app's own names as a dictionary | Records until the voice stops, sends the sound, says the question back, answers after a yes |
| 2. The Wispr Flow app typing into the box | A farmer with Flow on an Android phone or iPhone; a help-desk worker at a Raitha Samparka Kendra or an FPO with Flow on a computer | Types what was said into the box, with the user's own Flow dictionary and snippets | Sees that the words arrived in one step, sends them with no button press, says the question back, answers after a yes |
| 3. The round button, heard by the browser | Anyone, when there is no Flow key and no Flow app | Nothing | As before: the browser's own speech recognition (Chrome) |

Way 1 is on when the server has `WISPR_FLOW_API_KEY`. Way 2 needs no key at all. Way 3 is the fallback, and
the page drops to it by itself if Flow cannot be reached.

## The Flow features used

| Wispr Flow feature | How Krishi Voice uses it | Where | Tested |
|---|---|---|---|
| Voice Interface API, REST: `POST /api/v1/dash/api` with 16 kHz WAV as base64 ([docs](https://api-docs.wisprflow.ai/rest_api_transcribe)) | The page records with the microphone, hears from the sound level when the farmer has stopped (1.2 seconds of quiet, 0.8 for a short reply), writes a 16 kHz WAV and sends it through the app's server | `static/app.js` (`listenWithFlow`), `krishi_voice/flow.py` (`Ears`), `POST /api/listen` | Against a stand-in for Flow that checks every request against the published schema: 26 tests and 8 page checks. **Not yet called with a real key** |
| `language`: a list of one code | The language picked on the page (Kannada by default) is sent as the only language, so Flow writes in it and does not guess. Flow's documentation says leaving it out "is less accurate" | `build_request` | As above |
| `context.dictionary_context`: names the user may say | The app's own word lists, in that language. For a new question: the six services, 31 districts, 55 crops. After "Which district?": only the districts. After "Which crop?": only the crops. After "Is that right?": the yes and no words first | `dictionary_context` | As above. This is aimed at the weakest point of the browser's hearing: a district said alone was heard right 13 times in 31 (`docs/karnataka_test.md`). Whether Flow does better with the dictionary is the first thing to measure with a key |
| `context.conversation` and `context.content_text` | The question the app has just asked aloud is sent along, so a one-word reply is heard as a reply to it | `build_request` | As above |
| `context.app` | `{"name": "Krishi Voice", "type": "ai"}` | `flow.APP` | As above |
| Dictation into any text box (Mac, Windows, iPhone, Android) | The box is the place for it. Words that arrive in one step (a paste, or a keyboard committing a phrase) are sent on their own after 1.3 seconds, and go as spoken words, so they are said back. The cursor returns to the box with the old words selected, so the next dictation replaces them: a whole conversation needs no mouse and no Ask button | `static/app.js` (the `input` handler on the box) | 6 page checks, with text inserted in one step. **Not yet tried with the Flow app itself** |
| Flow's languages: Kannada, Hindi, Hinglish and Tamil are in its list ([docs](https://docs.wisprflow.ai/articles/5949239711-speak-in-100-languages)) | All four page languages can be dictated. Hinglish (Hindi in Latin letters) is read across all six services | `krishi_voice/catalogue.py` | Hinglish and the three scripts are tested as text. Flow's page says other languages are "not yet as reliable" as English, and recommends choosing the languages by hand in Settings, General, Languages |
| Dictionary, with bulk import on desktop ([docs](https://docs.wisprflow.ai/articles/8955301725-how-do-i-bulk-import-for-dictionary-and-snippets)) | `flow/dictionary_kn.csv` and its Hindi, Tamil and English sisters: the services, districts and crops, one to a line, in the layout Flow imports. They are written from the app's own lists, and a test fails if they fall out of step | `python -m krishi_voice.flow`, `flow/` | The files match the lists and the layout rules (4 tests). Not yet imported into Flow |
| Snippets, with bulk import ([docs](https://docs.wisprflow.ai/articles/5784437944-create-and-use-snippets)) | `flow/snippets_kolar_kn.json`: say "ನನ್ನ ಜಿಲ್ಲೆ" (my district) and Flow types "ಕೋಲಾರ ಜಿಲ್ಲೆ"; say "ಟೊಮೆಟೊ ದರ" and Flow types the full price question for Kolar. The district name, the word the browser hears worst, is never spoken: it is stored. `python -m krishi_voice.flow mandya` writes the set for another district | `flow.snippets` | Every expansion is read by the app as the question meant (4 tests, 44 snippets). Not yet imported into Flow. A snippet fires only if Flow writes the cue exactly, so the cues need a trial with a real voice |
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

1. In Flow, open Settings, General, Languages and choose Kannada (and any of Hindi, Hinglish, Tamil, English).
2. On a Mac or Windows computer: Dictionary, Import, and choose `flow/dictionary_kn.csv`. Then Snippets,
   Import, and choose the snippets file for your district. Flow syncs both to the phone.
3. Open Krishi Voice, put the cursor in the box, and speak with Flow (hold Fn on a Mac, Ctrl and the Windows
   key on Windows, or use the Flow keyboard on a phone). Do not press Ask.

## What is sent where

- Way 1: the sound goes from the page to this app's server and on to Wispr Flow. The app does not keep the
  sound. The words Flow returns are kept in memory for the test log, like any other turn.
- Way 2: Flow hears the user on their own device, under their own Flow account. The app receives only text.
- Way 3: the browser sends the sound to its own speech service. The app receives only text.

## What is not known yet

- How well Flow writes Kannada farm speech, with or without the dictionary. No Kannada sentence has gone
  through Flow in this project.
- Whether a Kannada snippet cue fires reliably.
- How the Flow keyboards on Android and iPhone hand text to a web page. The page treats a paste, a drop, and any
  step of 8 or more characters as dictation, and after a dictated question any step of 2 or more. If a Flow
  keyboard hands over text letter by letter, the words still land in the box and Ask still sends them, but
  they would be answered as typed, without being said back.
- In a noisy place the sound-level check may not hear the voice stop. Then the second press, or the 20 second
  limit, ends the recording.
