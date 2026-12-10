# Demo video: script and recording guide

The rule: a YouTube video, public or unlisted, 3 minutes or less, showing the product working. A
private video, a longer video, or a Vimeo or Google Drive link is rejected. Aim for 2 minutes 45 seconds.

Everything below is a draft for the owner to change. Say only what the screen shows. Do not state
user numbers, accuracy or pilot results: there are none yet. Gouramma, in the opening line and on the
deck's second slide, is an invented example, not a real user; "Picture" says so.

## Choose the languages first

The app works in Kannada, Hindi, Tamil and English. A demo is clearest with **one main language** for the
core flow and **one switch** to a second language near the end.

If you speak three of them, and each passes the check below, switch twice instead: sentences [1] and [2] in
the first language, [3] and [4] in the second, [5] in the third. The app keeps the district and the last
question across a switch, so the story still holds. Each switch is one tap on a button at the top.

Pick the main language by what your device does best, not by the script:

1. Start the app and open http://localhost:8000/check. For each language you might use, read the five
   sentences aloud and press "Copy the record".
   - 4 or 5 read as they should be: that language is safe to record in.
   - 3 or fewer: use another language for the voice part, and say so plainly in the video.
2. On the main page, ask one question in that language and listen.
   - Read aloud in the language: good.
   - The page says the device has no voice for the language: the answer is read in English while the text
     stays in the language. That is honest to show, but a language with a voice makes a better demo.
   - English is normally read by a voice the device already has. On a laptop, Chrome usually has a Hindi
     voice of its own. Tamil and Kannada need a system voice ([docs/run_it.md](run_it.md) says where). An
     Android phone usually has all four.

## Before recording (about 20 minutes)

1. Start the app ([docs/run_it.md](run_it.md)) and open it in Chrome. Allow the microphone.
2. Make the Chrome window about 1280 pixels wide, so the microphone sits on the left and the answer on
   the right, and nothing scrolls. Close other tabs. Turn notifications off.
3. Use the laptop's own speakers and microphone, not headphones: the recording has to pick up the
   app's voice too. Quiet room, internet on.
4. Choose your main language with the buttons at the top.
5. Press "Start over" so the app has forgotten the practice questions.

## How to record

**Mac (nothing to install).** Press Shift, Command and 5. Choose "Record Selected Portion" and drag
the frame over the Chrome window. Under Options choose the built-in microphone; if Options also offers
"Include System Audio" (newer versions of macOS), turn that on too. Press Record. To stop, press the
stop button in the menu bar (or Command, Control and Esc). The file is saved to the Desktop unless
you chose another place. The first time, macOS may ask you to allow screen recording.

**Windows 11 (nothing to install).** With the Chrome window in front, press Windows and G to open
Game Bar, switch the microphone on in the Capture box, and press Windows, Alt and R to start and to
stop. (Snipping Tool, Windows, Shift and R, also records the screen, but whether it records sound
depends on its version.)

**Phone.** Open the app's HTTPS address in Chrome on the phone ([docs/run_it.md](run_it.md), "On a phone")
and use the phone's own screen recorder with the microphone on. The recording can go to YouTube from the
phone, so nothing has to be saved on a computer.

Record the whole run in one take. If a part goes wrong, pause for two seconds and do that part again;
cut the bad part afterwards (QuickTime Player: Edit, Trim; the Photos app on Windows; the gallery's
editor on a phone).

## The script

This script is the one the Round 2 video was recorded from. Since 5 December 2026 every spoken question is
first said back by the app ("I understood this: ... Is that right?") and answered after a yes. For a new
recording, add "press and say yes [Y]" after each spoken sentence, and allow about ten seconds more for
each. In Kannada, say ಹೌದು ಸರಿ: in the voice test the two words were heard more reliably than ಹೌದು alone.

"Do" is what you do on screen. A number in brackets is a sentence from the cue card below, spoken to
the app after pressing the round button. "Say" is the commentary, spoken between turns, never while
the round button is listening. The app stops reading as soon as the round button is pressed, so a
long answer can be cut short.

| Time | Do | Say |
|---|---|---|
| 0:00 to 0:12 | The start page, in your main language | "Picture Gouramma, a ragi farmer in Tumakuru, with three questions: will it rain, why are her ragi leaves turning yellow, and can she claim insurance. Three different doors. Krishi Voice is one door, opened by voice, in her own language." |
| 0:12 to 0:32 | Press. Sentence [1]. Let the whole answer play | (after it) "A live forecast, read aloud. The card names the source and the time it was fetched." |
| 0:32 to 0:42 | Press. Sentence [2] | "One word is enough. It remembered the district; you can see it under the box." |
| 0:42 to 1:06 | Press. Sentence [3]. The app says back what it understood: press and say yes [Y] | "Before it answers a spoken question, the app says back what it understood and waits for yes or no. The advice is one fixed safety line. It never names a chemical or a dose." |
| 1:06 to 1:20 | Press. Sentence [4] | "It knows the last question was crop damage, so it treats this as a claim for that damage." |
| 1:20 to 1:40 | Tap a second language at the top. Then press and say sentence [5] in that language | "Four languages: Kannada, Hindi, Tamil, English. The same answer is repainted, and the next question can be in the new language. There is no price data in this prototype, so it says so and does not guess a price." |
| 1:40 to 2:00 | Tap English. Click "How it decided" at the foot of the page. Tick "Do not read replies aloud". Point at the panel | "This is judge mode. For every turn: the ranking of all six services, with points from the words and points from the conversation; the routing rule that was used; and the evidence, each fact of the answer with the turn it came from. No language model writes the answer, so every step is a rule in the code." |
| 2:00 to 2:25 | In "Try a sentence", tap "My crop is damaged". Tick "Treat the forecast service as unreachable" and tap the first sentence. Untick it. Press "Send a silence" twice | "When two services fit, it asks which. When the forecast cannot be reached, it says that and gives no numbers. And when voice fails twice, four large buttons and the helpline number come up. These last ones are sent from judge mode's stand-ins, and the log marks them as stand-ins." |
| 2:25 to 2:42 | Scroll back to the top | "What is not done yet: speakers of Kannada, Hindi and Tamil have not reviewed the wording, and no farmer has used this. The next step is a pilot with farmers in two districts. This is a prototype of one flow, and it starts with one command and no keys." |
| 2:42 to 2:46 | The start page | "Krishi Voice. It names its source, and it never guesses." |

### With Wispr Flow, the sponsor's voice keyboard

Worth showing if Flow is on the device you record on. The phone app is enough: Flow types into the text
box, so this part does not need the browser's microphone at all.

1. Before recording, choose the language in Flow yourself: Kannada, Hindi, Tamil, or Hinglish. Flow does
   not pick Tamil or Hinglish on its own. Try one sentence first: the page has been checked with words
   inserted in one step, not yet with the Flow app itself.
2. After the 1:20 part, tap in the text box and dictate sentence [1] for another district (Kolar). Do not
   press Ask: the words are sent on their own, and the app says the question back. Dictate "Yes".
   In Hinglish that is: "Kolar mein is hafte barish hogi kya".
3. Say: "Here I am dictating with Wispr Flow. Flow turns my speech into text, and Krishi Voice turns that
   text into an answer that names its source."

That line is the point of the deck's eleventh slide, "Why Wispr Flow matters". Do not say that without Flow a
farmer has to type: in Chrome the round button listens with no Flow at all, and the video has just shown it.
Typing is the fallback only in a browser that cannot listen. Take the time from the 2:00 part. The build requirements on the dashboard (read on 29 November) do not ask
for Wispr Flow in the build, and nothing of Flow is in the repository: it is the speaker's own app.

## Cue card (print it, or keep it on the phone beside the screen)

| | Kannada | Hindi | Tamil | English |
|---|---|---|---|---|
| [1] | ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ? | क्या इस हफ़्ते तुमकुरु में बारिश होगी? | இந்த வாரம் தும்கூரில் மழை பெய்யுமா? | Will it rain in Tumakuru this week? |
| [2] | ನಾಳೆ? | और कल? | நாளை? | And tomorrow? |
| [3] | ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ | मेरी रागी के पत्ते पीले पड़ रहे हैं | என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன | My ragi leaves are turning yellow |
| [Y] yes | ಹೌದು | हाँ | ஆம் | Yes |
| [4] | ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು? | फसल बीमा का क्लेम कब कर सकते हैं? | பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்? | When can I claim crop insurance? |
| [5] | ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು? | आज कोलार में टमाटर का भाव क्या है? | இன்று கோலாரில் தக்காளி விலை என்ன? | What is the tomato price in Kolar today? |

The order on screen:

1. Sentences [1], [2], [3] (then [Y] if it asks), [4], in your main language
2. Tap the second language, then sentence [5] in it
   (with Wispr Flow: tap the box, dictate sentence [1] for Kolar; it is sent on its own)
3. Tap English, "How it decided", tick "Do not read replies aloud"
4. Tap: My crop is damaged
5. Tick forecast unreachable, tap the rain sentence, untick
6. Send a silence, twice

## After recording

1. Trim the start and the end. Check the length: it must be 3:00 or less.
2. Watch it once with sound. Can you hear both your voice and the app's voice?
3. Upload to YouTube. Visibility: Unlisted or Public (not Private). Title, for example: "Krishi Voice:
   ask a farm question by voice, in Kannada, Hindi, Tamil or English (prototype demo)". YouTube allows
   100 characters in a title; this one has 96.
4. Open the link in a private browser window to make sure it plays without signing in.

## If something goes wrong while recording

- The answer is not read aloud: press "Play again". Chrome needs one tap on the page before it will speak.
- The app says back the wrong question: say no (ಇಲ್ಲ ತಪ್ಪು, नहीं, இல்லை), then ask again. That is the
  correction step working, and it is fine to keep in the video.
- The app asks "Which district are you in?": the district was not heard. Say the district with the word
  district after it (ಕೋಲಾರ ಜಿಲ್ಲೆ), or tap it.
- The forecast is not reachable: that is the network failure case. Keep it in the video, or see
  [docs/run_it.md](run_it.md), "If the rain answer says the forecast cannot be reached", and record again.
- The round button is greyed out: the browser has no speech recognition. Use Chrome.
- "The microphone is blocked": click the icon at the left of the address bar and allow the microphone.
  On a Mac, also check System Settings, Privacy and Security, Microphone, Google Chrome.

## The finale, 13 December 2026: one voice engine, many customers (about 2 minutes, live)

The point for the jury: Krishi Voice is the first customer of a platform, not a one-off project. Show one engine
serving four customers by voice, and a fifth made in front of them, with no code. A draft for the owner to change.

Before going on stage:

1. Open https://krishi-voice-lovat.vercel.app/?lang=en in Chrome, with the Wispr Flow app running and its key
   working (try one sentence). Allow the microphone.
2. Open https://krishi-voice-lovat.vercel.app/setup in a second tab and press "Remove it from this browser", so
   the new customer is made from nothing on stage.
3. Keep the questions and answers below on the phone, ready to copy, or in the clipboard.

| Time | Do | Say |
|---|---|---|
| 0:00 | Krishi Voice. Dictate a rain question with Flow ("Will it rain in Tumakuru this week?"), then "Yes" | "Krishi Voice: a farmer speaks, it routes the question to the right service, and names its source." |
| 0:20 | Tap Chiguru Crop Care in the row at the top. Dictate "My cotton leaves are curling", then "Yes" | "Same engine, another customer: an agri-input company's helpline. It found the answer in their knowledge base, and the card shows the route: what it detected, which service, which source." |
| 0:45 | Dictate "Yes" to the field visit, then the village, then the crop, then "Yes" | "And it takes the request by voice: each detail, said back, booked with a number. No form, no Press 1." |
| 1:10 | Tap Hanate Microfinance, then हिंदी. Dictate "इस महीने किस्त भरना मुश्किल है" | "A microfinance lender, in Hindi. The caller speaks in her own words instead of pressing 1, 2, 3." |
| 1:25 | Second tab. A blank customer: type a name ("Sahakari Dairy"), paste the questions and answers below, press "Add these to the knowledge base", then "Talk to it by voice". Dictate "When is the milk payment made?", then "Yes" | "A new customer in a minute: their questions and answers, pasted. It answers by voice at once. No code: one deployment serves every customer." |
| 1:55 | Back to the row at the top | "Voice-first service routing for Bharat, powered by Wispr Flow. Krishi Voice is the first vertical." |

Questions and answers to paste:

    Q: When is the milk payment made?
    A: Every 10 days, to the bank account on your member card.

    Q: Where is the collection centre?
    A: Next to the bus stand, open 6 to 9 in the morning and 5 to 7 in the evening.

Say plainly, if asked: the three companies are made up for the demo, and the page says so under their names; a
request gets a number but is sent nowhere yet; no company has been approached. The rules and the config are in
[voice_router.md](voice_router.md).
