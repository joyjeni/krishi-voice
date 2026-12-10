# Krishi Voice on an Android phone

How to show, on a phone, how a farmer would use Krishi Voice. Everything in this page runs online. Nothing is
downloaded to or installed on a computer. Written 7 December 2026.

## What "app" means here

The farmer's page can be put on the phone's home screen from Chrome. It then has its own icon, opens full
screen with no address bar, and is listed among the phone's apps. This is the web page installed as an app
(a web app manifest), not a package from the Play Store. A Play Store package has not been built.

## What stays where

| Place | What is there |
|---|---|
| Online | The code (the public GitHub repository). The running server (a GitHub codespace, or any host that can run `python app.py` behind HTTPS). The conversation, in the server's memory until the server stops |
| A computer that opens the page in a browser tab | Nothing from the app. Every reply is sent with `Cache-Control: no-store`, the app sets no cookie, the page writes nothing to the browser's storage, and there is no service worker. The browser's own history still lists the address, like any page visited; a private (Incognito) window avoids that too |
| The phone | The home-screen icon. The language last chosen, and nothing else, once the page has been put on the home screen. The Wispr Flow app, if you use it |

`tests/test_install.py` and `tests/ui_check.py` check the middle row: after a whole conversation in a browser
tab the browser holds no storage, no cookie, no copy of the page and no background worker.

## Before the day

All of this is done in a browser. Steps 1 and 2 can be done from the phone itself.

1. **Start the server online.** On github.com open the repository, press **Code**, the **Codespaces** tab,
   and open the codespace (or create one on `main`). In its terminal:

       git pull
       python app.py

   For live mandi prices and for listening through Wispr Flow's API, the two keys go in as Codespaces
   secrets (GitHub, Settings, Codespaces, Secrets), named `DATA_GOV_IN_API_KEY` and `WISPR_FLOW_API_KEY`.
   Never type a key into a file in the repository.
2. **Find the address.** In the codespace open the **Ports** tab. Port 8000 has an address ending in
   `app.github.dev`. It is HTTPS, which the microphone needs.
   - Private (the default): it opens only in a browser signed in to GitHub as the owner. Sign in to GitHub in
     Chrome on the phone and it should open there. This has not been tried on a phone yet.
   - Public: right-click the port, **Port Visibility**, **Public**. Anyone with the address can open the app
     until you set it back. Choose this only if the private address does not open on the phone.
3. **Put it on the home screen.** In Chrome on the phone open the address, then the three-dot menu, then
   **Add to Home screen** and **Install** (some Chrome versions say **Install app**). The Krishi Voice icon
   appears on the home screen. Open it from there.
4. **Wispr Flow on the phone.** Install Wispr Flow from the Play Store and sign in with your own account.
   On Android, Flow is a floating button that sits over any app, next to the keyboard you already use.
   In Flow open **Settings**, **Languages**, **Add more**, choose the languages, **Done**, then **Save**.
   - Flow on Android has no automatic detection: it writes in the languages you chose.
   - Choose the language you will speak, plus English and Hindi. Do not choose Kannada and Tamil together:
     Flow's help pages say to pick only one such language at a time, because two together may come out in the
     wrong one ([Use Flow with multiple languages](https://docs.wisprflow.ai/articles/3191899797-use-flow-with-multiple-languages)).
   - Flow writes one dictation in one language. If you change language inside one dictation, the language
     you spoke longest is the one written
     ([accuracy and known limitations](https://docs.wisprflow.ai/articles/4048537120-what-to-expect-from-flow-accuracy-and-known-limitations)).
     So change language between one question and the next, not inside a question. English words inside a
     Kannada, Hindi or Tamil question are fine: the app reads them.
5. **Try it once, end to end,** with the sentences below, and keep a note of what Flow wrote.
6. **On the day,** start the codespace again (step 1) before your slot. A codespace stops by itself after
   30 minutes with no activity in its own tab, and using the app does not count. Raise **Default idle
   timeout** (GitHub, Settings, Codespaces) to its longest, 240 minutes, and keep the codespace tab open.

## The demo, turn by turn

Tap the box under the round button so the cursor is in it, then press Flow's floating button and speak. Do not
press Ask: the words are sent by themselves, and the cursor stays in the box for the reply.

The sentences are given in Tamil and Hindi, with Kannada beside them for a Kannada speaker. Every line below
was put through the app as text on 7 December 2026 and gave the reply shown. The price is the real report
of 4 December 2026 for Kolar; with a data.gov.in key the newest report is used.

| Step | Say | The app does |
|---|---|---|
| 1. A price, in Tamil | கோலாரில் தக்காளி விலை என்ன? (What is the tomato price in Kolar?) | The page, which opened in Kannada, turns to Tamil by itself. It says back: "I understood this: you want the mandi price of tomato in Kolar district. Is that right? Say yes or no." Nothing is answered yet |
| 2. The yes | ஆம் சரி (Yes, right) | Reads the report: 4 December 2026, Mulbagal APMC market, usual price 800 rupees a quintal, lowest 333, highest 1400, and that this is a past day's price, not today's. The row from the source is on the screen |
| 3. Another language, no button | कोलार में टमाटर का भाव क्या है? (the same question in Hindi) | The page turns to Hindi and says the question back in Hindi. Reply हाँ सही है (yes, that is right) |
| 4. Two languages in one question | Mandya ನಲ್ಲಿ ಈ ವಾರ rain ಬರುತ್ತಾ? or, in Tamil, மைசூரில் இந்த வாரம் rain வருமா? | Read as one question, a rain forecast for that district, and said back |
| 5. A topic it does not cover | எனக்கு டிராக்டர் கடன் வேண்டும் (I need a tractor loan) | Refuses: it has no checked source for loans, does not guess, and gives the farmer helpline 1800-180-1551 |
| 6. One word | தக்காளி (tomato) | Does not answer. Asks for the whole question |
| 7. What happened behind it | Tap **Backend analysis** at the foot of the page | A second page lists every turn: how the words came in, what they were read as, the rule that decided, and the source of the answer |

The same in Kannada: ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು? then ಹೌದು ಸರಿ. A question in English is answered in
English, and Hindi typed in Latin letters (Hinglish) in Hindi; a single word, such as a yes or a place name, does
not change the page's language.

If Flow is not on the phone, press the round button instead. Chrome listens in the page's language, and the
same rules apply.

## The second demo: a seller and a buyer, two phones

Added on 8 December 2026. [sellers_nearby.md](sellers_nearby.md) explains it. Both phones must allow
location for the page when Chrome asks.

| Step | Who | Does | The app does |
|---|---|---|---|
| 1 | Seller's phone, the app | Says: நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய் (I am selling pineapple, 40 rupees each). In Kannada: ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ. In Hindi: हम अनानास बेच रहे हैं, एक का 40 रुपये | Says it back, with "the place where you are now" and the time it will end, and asks yes or no. Chrome asks to allow location: allow it. Nothing is listed yet |
| 2 | Seller | ஆம் சரி (yes) | "Done. Buyers within 2 km can now see this: pineapple, 40 rupees each, at the place where you are, until ..." |
| 3 | Buyer's phone, the address ending in `/near` | Presses **Show sellers near me** and allows location | The seller is listed: pineapple, 40 rupees each, about so many metres from you, the time it was said, **Walk there** |
| 4 | Buyer | Types or dictates "mango" in the box | "No seller within 2 km of you has listed mango." |
| 5 | Buyer | Types or dictates how much ("3"), then presses **Send someone to pick it up** | "Asked: pineapple, 3. Waiting for the seller to say yes." No code yet. No name or number is asked for |
| 6 | Seller | Waits a few seconds | The phone reads out: a buyer asks for pineapple, 3; can you keep it? A yes and a no are on the screen |
| 6a | Seller | ஆம் சரி (yes), spoken, dictated or tapped | "Kept: pineapple, 3. The code is ..." read digit by digit. Within a few seconds the buyer's page shows the same code, and a note for the rider with the place and the code |
| 7 | Buyer | Presses **Not taken: the quality was not good** (or **Picked up**) | The seller's phone says the item was not taken, and why |
| 8 | Seller | Presses **Send to buyers** | The phone's share sheet opens with a ready message and a walking link, for a group of flats or an office |
| 9 | Seller | Presses **Stop showing me** | Within 15 seconds the buyer's list is empty again |

Inside a building two phones can each be tens of metres off, so the distance may read 30 m for phones that
are side by side. It is always said as "about". This demo has not been tried on real phones yet.

## How the page follows the language

The page looks at the letters of what was said. Kannada, Devanagari or Tamil letters switch the page, the
voice that reads the reply and the round button's listening to that language. The server prepares every reply
in all four languages, so nothing is fetched again.

With a Flow API key, the round button sends the sound to Flow with the page's language first, then Hindi and
English, and the page follows what Flow writes. Set `WISPR_FLOW_ONE_LANGUAGE=1` to hold Flow to the page's
language alone.

## What has been tried and what has not

| | |
|---|---|
| The manifest, the icons and their sizes, and that no reply may be kept by a browser | Tested (`tests/test_install.py`) |
| The page at a phone's size (390 by 844), following the language, a mixed question, a yes in another language | Tested in headless Chromium (`tests/ui_check.py`), with text inserted in one step in place of Flow |
| Remembering the language only on the home screen | Tested with a stand-in for the home-screen mode |
| Putting the page on the home screen of a real Android phone | Not tried yet |
| Wispr Flow's floating button writing into the box on Android | Not tried yet. If Flow hands the words over letter by letter, they still land in the box and Ask sends them, but they are answered as typed, without being said back |
| How well Flow writes Kannada or Tamil farm speech | Not known here. No sentence has gone through Flow in this project |
| A private codespace address opened on a phone | Not tried yet |
