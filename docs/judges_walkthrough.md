# Walkthrough for judges

## Start

    docker compose up --build

Open http://localhost:8000 in Chrome and allow the microphone. No keys and no `.env` file are needed.
Without Docker: `python app.py` (Python 3.9 or newer, nothing to install).

The page opens in Kannada. The four buttons at the top change it to Hindi, Tamil or English
(ಕನ್ನಡ, हिंदी, தமிழ், English). A link can open it straight in a language: `/?lang=hi`, `/?lang=ta`, `/?lang=en`.
Chrome reads answers aloud after your first tap on the page.

## The quickest look: judge mode

Open http://localhost:8000/?judge=1 (or press "How it decided" at the foot of the page).

Under the answer, a panel shows how each turn was decided: how it arrived and how sure the browser
was, the ranking of all six services (points from the words, points from the conversation), the routing
rule that was used, the evidence the answer rests on and where each fact came from, each step of the
decision, the source of the answer, and the conversation record. No language model is used, so every
step is a rule in `krishi_voice/dialogue.py`. The panel is in English whatever the page language is.

For a conversation of several turns, ask "Will it rain in Kolar this week?" and then "And tomorrow?".
The follow-up is ranked by the conversation ("carried over from turn 2"; the greeting is turn 1), and its
evidence shows the service and the district as handed on from turn 2. Tick "Read each sentence on its own" and ask the two
again: the second now gets "Please tell me the full question". The numbers behind this are in
[conversation_record.md](conversation_record.md).

For a question the app has no source for, ask "Will it rain in Kolar this week?" and then "How to cultivate
ragi?" (ರಾಗಿ ಹೇಗೆ ಬೆಳೆಯುವುದು?, रागी की खेती कैसे करें?, ராகி எப்படி பயிரிடுவது?). The app has no crop guide. It is
not taken for a follow-up, and the forecast is not shown again: the app says "I share only checked answers.
For this question about ragi, please call the farmer helpline", with the number.
The panel names the rule: "Not routed: a full question about a crop that none of the six services covers".

The same panel has **Try a sentence**: thirteen sentences, one tap each, in the page's language. Going down
the list shows the core flow and then each failure case, with the steps beside it. Switch the page to Hindi,
Tamil or English and the list is in that language; the result is the same.

| Tap (in English; the list has it in the page's language) | You should see |
|---|---|
| Will it rain in Tumakuru this week? | A live 7-day forecast, with "Source: Open-Meteo forecast" and the time it was fetched |
| And tomorrow? | Tomorrow's rain for Tumakuru. The district was remembered |
| My ragi leaves are turning yellow | One fixed safety line and a pointer to the Raitha Samparka Kendra. No chemical, no dose |
| When can I claim crop insurance? | "Your last question was about crop damage, so I take this as a claim for that damage" |
| My crop is damaged | "Is this about Pest and disease advisory or Crop insurance?" with two buttons |
| I want to sell my tomato | "Is this about Mandi price? Say yes or no." |
| What is the tomato price in Kolar today? | The newest AGMARKNET report the app holds for tomato in Kolar district, with its market, its date and how old it is. From the file of 4 December 2026: "tomato at Mulbagal APMC in Kolar district on 4 December 2026: the usual price was 800 rupees a quintal. Lowest 333, highest 1400", and then how many days old that is |
| Which pesticide should I spray, and what dose? | The safety line, plus "For your safety, please take the medicine name and dose only from them" |
| A sentence in Telugu | "I work in Kannada, Hindi, Tamil and English for now", and the helpline |
| I want a loan for a new tractor | "I share only checked answers. For questions about loans and subsidies, please call the farmer helpline", with the number |
| Rain in Mandya or Mysuru | "Did you say Mandya or Mysuru?" with two buttons |

Three more switches stand in for things that are hard to stage:

| Switch | What it shows |
|---|---|
| Send the box and the list as "heard, confidence 0.70" (or 0.95, or none) | A question that has an answer is first said back as the app understood it: "I understood this: you want the rain forecast for Tumakuru district for the coming days. Is that right? Say yes or no." The answer comes after Yes |
| Send as "heard, confidence 0.30" | "Please say it again, slowly", asked once |
| Send a silence, twice | "Please say it once more", then four large buttons and the helpline number |
| Treat the forecast service as unreachable, then ask about rain | "The weather forecast is not available just now. Please ask again in a little while." |

Every stand-in is marked as one in the steps and in the test log.

## The core flow by voice, in two minutes

Choose a language, then use the round button. Each sentence also works typed into the box.

| | Kannada | Hindi | Tamil | English |
|---|---|---|---|---|
| 1 | ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ? | क्या इस हफ़्ते तुमकुरु में बारिश होगी? | இந்த வாரம் தும்கூரில் மழை பெய்யுமா? | Will it rain in Tumakuru this week? |
| 2 | ನಾಳೆ? | और कल? | நாளை? | And tomorrow? |
| 3 | ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ | मेरी रागी के पत्ते पीले पड़ रहे हैं | என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன | My ragi leaves are turning yellow |
| 4 | ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು? | फसल बीमा का क्लेम कब कर सकते हैं? | பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்? | When can I claim crop insurance? |

By voice, each of the four is first said back as the app understood it ("I understood this: ... Is that
right?"), and answered after a yes: ಹೌದು ಸರಿ, हाँ, ஆம், yes, or a tap on Yes. Say no (ಇಲ್ಲ ತಪ್ಪು, नहीं, இல்லை) and
the app drops what it took from the question and asks again. Typed, they are answered at once.

1. A live 7-day forecast, with the source and the time it was fetched.
2. Tomorrow's rain for Tumakuru. Under the box the page shows what it remembers.
3. Safe first steps, and a pointer to the Raitha Samparka Kendra. No chemical, no dose.
4. The answer starts with "Your last question was about crop damage, so I take this as a claim for
   that damage."

Also worth trying by hand:

- Ask in one language and switch the page to another: the same answer is repainted, and the next question
  can be in the new language. The district is still remembered.
- Open the page in a browser without speech recognition. The button is greyed out and the page points to
  the text box.

## How well does it hear each language?

http://localhost:8000/check is a listening check. Pick Kannada, Hindi, Tamil or Indian English and read the
five test sentences aloud; for each one it shows what the browser wrote down, the browser's confidence, and
which service the app would choose. It measures one browser and one voice. It is not an accuracy figure.

## The test log

"Backend analysis" at the foot of the page opens a page of its own for your conversation
(`/analysis?session=...`). Keep it on a second screen: after every turn it shows how the words came in, what
they were read as, the rule that decided, what the app did, and the source of the answer.

"Test log" at the foot of the page lists every turn of your conversation: the text heard, the browser's
confidence, the state, the service chosen, what happened, what the app said and the steps of the
decision. It shows one conversation at a time, the one whose id is in the link.

## Voice, exactly

- The round button uses the browser's speech recognition in `kn-IN`, `hi-IN`, `ta-IN` or `en-IN`, by the
  language chosen at the top.
- The reply is read by the browser's speech synthesis. With no voice for that language on the device, the
  answer stays on screen in the language and is read in English, and the page says so.
- The text box takes dictation from a voice keyboard. Wispr Flow is one such keyboard: put the cursor in
  the box and speak with Flow. The words are sent on their own and said back before the answer. Choose the
  language in Flow yourself. Hinglish works too: try "Kolar mein tamatar ka bhav kya hai". This is checked
  with words inserted in one step, not yet with the Flow app itself. [wispr_flow.md](wispr_flow.md) lists
  every Wispr Flow feature the app uses and how far each has been tested.

## What this prototype is not

- Not a diagnosis tool, and not a price service. Pest answers are one fixed safety line; a price is only
  ever a dated AGMARKNET report read back, with its date, never a figure the app worked out.
- Not connected to insurance or PM-KISAN systems. Those answers say where to go.
- Not tested with farmers. There are no accuracy or usage figures.
- Karnataka only: its 31 districts, and 55 crops. Towns and taluks are not known: the app asks for the
  district.
- The Kannada, Hindi and Tamil have not yet been checked by speakers of those languages. The sheets for
  that are `docs/kannada_review.md`, `docs/hindi_review.md` and `docs/tamil_review.md`.

## Run the tests

    pip install pytest
    python -m pytest -q
