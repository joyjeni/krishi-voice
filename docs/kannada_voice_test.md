# Kannada test with real farmer questions, typed and by voice

> This is the record of the test of 4 December 2026, with the rules the app had that day. On 5 December
> the rules changed: a spoken question is now said back as the app understood it and answered only after a
> yes, at any confidence, and the repeat-back at a confidence below 0.72 that this page describes is gone.
> What Chrome heard in this test is kept in `tests/kannada_heard_by_chrome.json` and is part of the
> Karnataka test. Its results under the new rules are in [karnataka_test.md](karnataka_test.md).


Tested on 4 December 2026. This page says what was tested, how, what came out, what was changed because of
it, and what the test cannot show.

## The questions

35 of the 36 questions in `tests/kannada_kcc_questions.json` are written in spoken Kannada from real calls to the
Kisan Call Centre. The last one (N8) was added to test a limit the app was known to have.
The calls are in "Kisan Call Centre (KCC) - Transcripts of farmers queries & answers" on
data.gov.in (Government Open Data License - India). The records give each call's district, date, crop and a
short note of what the farmer asked, in English, for example "Asked about market rate of dry chilli". They do
not hold the farmer's own words. So each Kannada question is a wording of that note, not a transcript.

120 Karnataka calls were read (the first 10 shown for each month from August 2024 to July 2025, 13 districts).
They are listed in `tests/kcc_karnataka_sample.tsv`.
The largest groups among them were government schemes (34), weather (28), nutrients and fertilizer (14),
plant protection (13) and market prices (9). The 36 questions follow that mix:

| Group | Questions | What the app should do |
|---|---|---|
| Weather | 9 | Weather and rain |
| Market price | 6 | Mandi price |
| PM-KISAN | 4 | PM-KISAN payments |
| Crop insurance | 3 | Crop insurance |
| Pest and disease | 6 | Pest and disease advisory |
| Nothing in the app covers it | 8 | Say that it has no checked source, and give the helpline |

## How the voice test was done

- A Kannada voice clip was made of each question with a text-to-speech model (Meta's MMS model for Kannada,
  through a public demo page). The clips are synthetic speech from one voice. They are not kept in this
  repository.
- Each clip was played into Chrome's own Kannada speech recognition (`kn-IN`), the same recognition the round
  button uses, in Chrome 158 on a Mac. The audio went in as an audio track, so no microphone and no
  loudspeaker were used.
- What Chrome wrote down, with its confidence, was then given to the app's conversation code as microphone
  input. Where the app repeats a sentence back, the farmer is taken to say yes.
- The same clips were heard two ways. First the way the page listened as submitted for Round 2: one sentence,
  which Chrome ends at the first pause. At the end of a clip, listening was closed after one second, to
  stand in for the end of speech that Chrome finds for itself with a microphone. Then the changed way: Chrome keeps listening, and
  the page sends the sentence 2.5 seconds after the last thing Chrome wrote down. For this run a low noise
  floor was mixed in, as a live microphone has, so that sound kept flowing after each clip.
- The clips were made twice, and the model does not say a sentence the same way twice. An earlier run on the
  first set of clips gave the same picture: 5 of 36 sentences cut short at a pause with the submitted
  listening. The figures below are from the second set, where both ways of listening heard the same clips.

## Results

| | Right | Asked a question first | Missed | Went to a wrong service | Nothing heard |
|---|---|---|---|---|---|
| Typed, code as submitted for Round 2 | 30 of 36 | 1 | 3 | 2 | - |
| Typed, with the changes | 35 of 36 | 1 | 0 | 0 | - |
| By voice, code and listening as submitted | 23 of 36 | 2 | 9 | 2 | 0 |
| By voice, with the changes | 33 of 36 | 1 | 1 | 1 | 0 |

"Right" means the right service answered or asked for the district, or, for a question nothing covers, that
no service answered. "Missed" means the app said it was not sure, or asked for the question again. It gave no
answer in those cases. "Went to a wrong service" means that a service which does not cover the question
answered it, or asked for a detail in order to answer it.

Other figures from the voice runs:

- Chrome wrote the sentence down letter for letter in 13 of 36 clips with the submitted listening and 15 of 36
  with the changed listening. Most differences are small (a word ending, a space, digits for a number word).
- With the submitted listening, 7 of 36 sentences were cut short at a pause inside the sentence (D3, I3, K3, P1, P2, P4, W2). The
  three such pauses that were measured, in the first set of clips, were 0.5, 0.6 and 0.8 seconds long. With
  the changed listening none was cut.
- With the changed listening the sentence was sent about 3.5 seconds after the clip ended (median 3.5, longest
  3.8). The submitted listening closes a sentence after a pause of about half a second, so it answers sooner.
- The app repeated the sentence back before answering in 6 of 36 turns with the changes (5 of 36 as
  submitted).

## What the test found, and what was changed

1. **A short pause ended listening.** The page asked the browser for one sentence, and Chrome ends such
   listening at the first pause of about half a second. "ಯಾದಗಿರಿ ... ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಬೆಲೆ ಎಷ್ಟು?" arrived as
   "ಯಾದಗಿರಿ". The page now asks the browser to keep listening, and decides itself when the sentence is over:
   2.5 seconds with nothing new, or a second press of the button. All that was heard is sent as one sentence
   (`static/app.js`, checked in `tests/ui_check.py`). This has a cost and a weak spot. The cost: the answer
   comes about 3.5 seconds after the last word, unless the button is pressed again. The weak spot: while it
   keeps listening, Chrome writes words down only when it finds a pause, so "nothing new" is measured from
   the last pause. After a pause, more than 2.5 seconds said in one breath can still be cut. That did not
   lose a word in this test, but it came close once (P3). Measuring the microphone's own sound level would
   close it and shorten the wait. That is not built yet.
2. **Words farmers use that the lists did not have.** ಧಾರಣೆ (market price), ಕೊರಕ (borer), ನಂಜು (virus disease),
   ಸೊರಗು (wilt), and "Fasal Bima" said in Kannada. They were added, with the same words in English, Hindi
   and Tamil where they exist.
3. **How Chrome writes some words down.** "ಪಿಎಂ ಕಿಸಾನ್" came back as "ಪಿಎನ್ ಕಿಸಾನ್", and "ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ" as
   "ಫಸಲ್ ಭೀಮಾ ಯೋಜನೆ". These spellings were added to the lists.
4. **A wrong answer.** "ಬೆಳೆ ಹಾನಿ ಪರಿಹಾರ ಹಣ ಯಾವಾಗ ಬರುತ್ತೆ?" (when will the crop damage compensation come?) asks
   about the state's crop-loss relief, and was answered with the crop insurance line, because "damage" and
   "compensation" each counted towards insurance. Loss, damage and compensation words alone now never get the
   insurance answer: without a word such as insurance or ವಿಮೆ, the app asks first.
5. **"How much rain does ragi need?"** went to the forecast. A sentence that holds only a crop, "how much", a
   weather word and "need" is now read as a question about the crop, and gets "I cannot answer this question
   about ragi". A forecast question that mentions a crop is still a forecast question.
6. **The repeat-back limit.** With listening that waits through pauses, Chrome's confidence came out lower:
   0.66 to 0.79, where it had been 0.84 for most sentences. With the limit at 0.80 every sentence would have
   been repeated back. It is now 0.72. In the two runs with the changed listening, 28 of 35 and 30 of 36
   sentences scored 0.72 or more, and 11 of the 13 below it had a hearing error. This rests on one synthetic
   voice and should be checked again with people.
7. **Case endings written apart.** Chrome sometimes writes "ರಾಗಿ ಗೆ" for ರಾಗಿಗೆ and "ಯಾದಗಿರಿ ಯಲ್ಲಿ" for
   ಯಾದಗಿರಿಯಲ್ಲಿ. Such endings standing alone are now treated as joining words.

Two questions were still not handled in the last voice run, both because of what was heard. "ವಿಮೆ"
(insurance) was written down as "ಬಿಮೆ", and the app said it was not sure; that spelling was added after the
run. "ರಾಗಿಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು?" was written down as "ರಾಜಿಗೆ ...", so no crop was found and the app took it for a
forecast question and asked for the district.

## What this test does not show

- The voice is synthetic, one voice, with no room noise, no dialect and no hesitation beyond short pauses. It
  shows that Chrome's Kannada recognition and the app work together on these sentences. It does not show how
  well a farmer in a field is heard. No farmer has used this app.
- The Kannada wording of the questions has not been checked by a Kannada speaker.
- One browser and one computer (Chrome 158 on a Mac). Nothing was tried on a phone. If Chrome on Android
  does not keep listening through pauses, the first pause still ends the sentence there.
- In a noisy room the browser may keep hearing other voices and not find a pause. The second press of the
  button, and a limit of 20 seconds, end listening in that case. This was not tested with real noise.
- The spellings added to the word lists came from these same clips. A new voice will bring new ones.
- The listening check (`/check`) still listens the submitted way.
- A district said alone was heard wrongly once ("ಕೊಪ್ಪಳ" came back as "ದುಡ್ಡು"). "ಕೊಪ್ಪಳ ಜಿಲ್ಲೆ" was heard
  correctly. The four large buttons remain the way out when a short answer is not heard.
- Price questions reach the price service. On 4 December it had no prices; since 5 December it answers from
  dated AGMARKNET reports (`data/mandi`).

## Every question

"Heard" is what Chrome wrote down. A dash means it wrote the sentence letter for letter.

| # | Question in Kannada | Meaning | From call (date, district, note in the record) | Should | Typed, as submitted | By voice, as submitted | By voice, with the changes |
|---|---|---|---|---|---|---|---|
| W1 | ಯಾದಗಿರಿಯಲ್ಲಿ ಇವತ್ತು ಮಳೆ ಬರುತ್ತಾ? | Will it rain in Yadagiri today? | 2646016 (2024-10-03, Yadagiri: "Farmer asked query on Weather") | Weather and rain | Right | Right, after repeating it back | Right |
| W2 | ಚಿತ್ರದುರ್ಗದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ? ರಾಗಿಗೆ ನೀರು ಹಾಯಿಸಬೇಕು. | Will it rain in Chitradurga this week? I need to water my ragi. | 3415706 (2025-01-10, Chitradurga: "Asked about weather for irrigation") | Weather and rain | Right | Right<br>Heard: ಚಿತ್ರದುರ್ಗದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ | Right<br>Heard: ಚಿತ್ರದುರ್ಗದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತ ರಾಗಿಗೆ ನೀರು ಹಾಯಿಸಬೇಕು |
| W3 | ತುಮಕೂರು ಜಿಲ್ಲೆಯಲ್ಲಿ ನಾಳೆ ಮಳೆ ಆಗುತ್ತಾ? | Will it rain tomorrow in Tumakuru district? | 3156419 (2024-12-03, Tumkur: "Farmer asked query on Weather") | Weather and rain | Right | Right | Right |
| W4 | ಹಾವೇರಿಯಲ್ಲಿ ಮುಂದಿನ ಮೂರು ದಿನ ಮಳೆ ಇದೆಯಾ? | Is there rain in Haveri in the next three days? | 4018650 (2025-04-01, Haveri: "Farmer asked query on Weather") | Weather and rain | Right | Right | Right |
| W5 | ಧಾರವಾಡ ಕಡೆ ಹವಾಮಾನ ಹೇಗಿದೆ? | How is the weather around Dharwad? | 3699155 (2025-02-22, Dharwad: "Farmer asked query on Weather") | Weather and rain | Right | Right | Right |
| W6 | ಬೆಳಗಾವಿಯಲ್ಲಿ ಈ ವಾರ ಎಷ್ಟು ಮಳೆ ಬೀಳುತ್ತೆ? | How much rain will fall in Belagavi this week? | 2377481 (2024-09-05, Belgaum: "Farmer asked query on Weather") | Weather and rain | Right | Right<br>Heard: ಬೆಳಗಾವಿಯಲ್ಲಿ ಈ ವಾರಕ್ಕೆ ಎಷ್ಟು ಮಳೆ ಬೀಳುತ್ತೆ | Right<br>Heard: ಬೆಳಗಾವಿಯಲ್ಲಿ ಈ ವಾರ ಕೆಷ್ಟು ಮಳೆ ಬೀಳುತ್ತೆ |
| W7 | ಚಿಕ್ಕಬಳ್ಳಾಪುರದಲ್ಲಿ ಇವತ್ತು ಮಳೆ ಬರೋ ಚಾನ್ಸ್ ಇದೆಯಾ? | Is there a chance of rain in Chikkaballapur today? | 3976439 (2025-03-24, Chikkaballapur: "Farmer asked query on Weather") | Weather and rain | Right | Right | Right, after repeating it back |
| W8 | ನಾಳೆ ಮಳೆ ಬರುತ್ತಾ?<br>then: ಕೊಪ್ಪಳ ಜಿಲ್ಲೆ | Will it rain tomorrow? (no district; the app should ask which one) | 4302917 (2025-05-15, Koppal: "Farmer asked query on Weather") | Weather and rain | Right | Right | Right |
| W9 | ದಾವಣಗೆರೆಯಲ್ಲಿ ಮೆಕ್ಕೆಜೋಳ ಬಿತ್ತನೆಗೆ ಮಳೆ ಸಾಕಾಗುತ್ತಾ? | Will there be enough rain in Davanagere for sowing maize? | 4742838 (2025-07-01, Davanagere: "Farmer asked query on Weather") | Weather and rain | Right | Right | Right |
| P1 | ಒಣ ಮೆಣಸಿನಕಾಯಿಗೆ ಇವತ್ತು ಮಾರ್ಕೆಟ್ ರೇಟ್ ಎಷ್ಟಿದೆ? | What is today's market rate for dry chilli? | 2656451 (2024-10-04, Yadagiri: "Asked about market rate of dry chilli") | Mandi price | Right | Missed: said it was not sure, or asked again<br>Heard: ಒಣ ಮೆಣಸಿನ ಕಾಯಿಗೆ | Right<br>Heard: ಒಣ ಮೆಣಸಿನಕಾಯಿ ಇವತ್ತು ಮಾರ್ಕೆಟ್ ರೇಟ್ ಎಷ್ಟಿದೆ |
| P2 | ಯಾದಗಿರಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಬೆಲೆ ಎಷ್ಟು? | What is the onion price in the Yadagiri market? | 2700307 (2024-10-07, Yadagiri: "Asked about market rate of onion.") | Mandi price | Right | Missed: said it was not sure, or asked again<br>Heard: ಯಾದಗಿರಿ | Right |
| P3 | ಹತ್ತಿಗೆ ಈಗ ಎಷ್ಟು ರೇಟ್ ನಡೀತಿದೆ? | What rate is cotton getting now? | 2700308 (2024-10-07, Yadagiri: "Asked about market rate of cotton") | Mandi price | Right | Right<br>Heard: ಅತ್ತೆಗೆ ಈಗ ಎಷ್ಟು ರೇಟ್ ನಡಿತಿದೆ | Right, after repeating it back<br>Heard: ಅತ್ತಿಗೆ ಈಗ ಎಷ್ಟು ರೇಟ್ ನಡೆದಿದೆ |
| P4 | ಚಿತ್ರದುರ್ಗದಲ್ಲಿ ಕೊಬ್ಬರಿ ಬೆಲೆ ಎಷ್ಟಿದೆ? | What is the copra price in Chitradurga? | 2932248 (2024-11-02, Chitradurga: "Asked about market rate of copra") | Mandi price | Right | Missed: said it was not sure, or asked again<br>Heard: ಚಿತ್ರದುರ್ಗದಲ್ಲಿ ಕೊಬ್ಬರಿ | Right |
| P5 | ಇವತ್ತು ಕೆಂಪು ಅಡಿಕೆ ಧಾರಣೆ ಎಷ್ಟು? | What is the market price of red arecanut today? | 3429309 (2025-01-12, Chitradurga: "Market Prices For Arecanut / ?????/Red / ?????") | Mandi price | Missed: said it was not sure, or asked again | Missed: said it was not sure, or asked again | Right |
| P6 | ಹೆಸರುಕಾಳಿಗೆ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಎಷ್ಟು ಬೆಲೆ ಸಿಗ್ತಿದೆ? | What price is green gram getting in the market? | 2363720 (2024-09-03, Belgaum: "Asked about market rate of green gram") | Mandi price | Right | Right<br>Heard: ಹೆಸರು ಕಾಳಿಗೆ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಎಷ್ಟು ಬೆಲೆ ಸಿಕ್ಕಿದೆ | Right<br>Heard: ಹೆಸರುಕಾಳಿಗೆ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಎಷ್ಟು ಬೆಲೆ ಸಿಕ್ಕಿದೆ |
| K1 | ನನಗೆ ಪಿಎಂ ಕಿಸಾನ್ ಕಂತಿನ ಹಣ ಬಂದಿಲ್ಲ, ಯಾಕೆ? | My PM-KISAN instalment has not come. Why? | 2013514 (2024-08-01, Belgaum: "Asked about no credit of PM kisan yojana installments") | PM-KISAN payments | Right | Missed: said it was not sure, or asked again<br>Heard: ನನಗೆ ಪಿಎನ್ ಕಿಸಾನ್ ಕಂತಿನ ಹಣ ಬಂದಿಲ್ಲ ಯಾಕೆ | Right<br>Heard: ನನಗೆ ಪಿಎನ್ ಕಿಸಾನ್ ಕಂತಿನ ಹಣ ಬಂದಿಲ್ಲ ಯಾಕೆ |
| K2 | ಪಿಎಂ ಕಿಸಾನ್ ಹದಿನೆಂಟನೇ ಕಂತು ಯಾವಾಗ ಬರುತ್ತೆ? | When will the 18th PM-KISAN instalment come? | 2725788 (2024-10-09, Yadagiri: "Asked about PM kisan samman nidhi yojana 18th installment details?") | PM-KISAN payments | Right | Right<br>Heard: ಪಿಎಂ ಕಿಸಾನ್ 18ನೇ ಕಂತು ಯಾವಾಗ ಬರುತ್ತೆ | Right<br>Heard: ಪಿಎಂ ಕಿಸಾನ್ 18ನೇ ಕಂತು ಯಾವಾಗ ಬರುತ್ತೆ |
| K3 | ಪಿಎಂ ಕಿಸಾನ್ ಫಲಾನುಭವಿ ಸ್ಟೇಟಸ್ ಹೇಗೆ ನೋಡೋದು? | How do I check my PM-KISAN beneficiary status? | 4742668 (2025-07-01, Davanagere: "Asked about PM Kisan Samman yojana Beneficiary status") | PM-KISAN payments | Right | Missed: said it was not sure, or asked again<br>Heard: ಟಿಎನ್ ಕಿಸಾನ್ ಪಲಾನುಭವಿ | Right<br>Heard: ಪಿಎಂ ಕಿಸಾನ್ ಫಲಾನುಭವಿ ಸ್ಟೇಟಸ್ ಹೇಗೆ ನೋಡುವುದು |
| K4 | ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ ದುಡ್ಡು ಯಾವಾಗ ಜಮಾ ಆಗುತ್ತೆ? | When will the Kisan Samman Nidhi money be credited? | 4342838 (2025-05-21, Koppal: "Asked about pm kisan 19th installment date") | PM-KISAN payments | Right | Right | Right<br>Heard: ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ ದುಡ್ಡು ಯಾವಾಗ ಜಮಾ ಆಗುತ್ತದೆ |
| I1 | ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಸ್ಟೇಟಸ್ ಹೇಗೆ ತಿಳ್ಕೊಳ್ಳೋದು? | How do I find out my crop insurance claim status? | 2388588 (2024-09-06, Belgaum: "Asked about PMFBY crop insurance claim status") | Crop insurance | Right | Right<br>Heard: ಬೆಳೆ ವಿಮೆ ಕಾಯಿನ್ ಸ್ಟೇಟಸ್ ಹೇಗೆ ತಿಳಿದುಕೊಳ್ಳುವುದು | Right, after repeating it back<br>Heard: ಬೆಳೆ ವಿಮೆ ಕೈ ಸ್ಟೇಟಸ್ ಹೇಗೆ ತಿಳ್ಕೊಳೋ |
| I2 | ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆಗೆ ಹೆಸರು ನೋಂದಾಯಿಸೋದು ಹೇಗೆ? | How do I enrol in the Fasal Bima scheme? | 2027049 (2024-08-02, Belgaum: "Asked about Fasal Bhima Yojana enrollment") | Crop insurance | Missed: said it was not sure, or asked again | Missed: said it was not sure, or asked again<br>Heard: ಫಸಲ್ ಭೀಮಾ ಯೋಜನೆಗೆ ಹೆಸರು ನೋಂದಾಯಿಸುವುದು ಹೇಗೆ | Right, after repeating it back<br>Heard: ಹಾಸನ್ ಭೀಮ ಯೋಜನೆಗೆ ಹೆಸರು ನೊಂದಾಯಿಸೋದು ಹೇರಿ |
| I3 | ಹೋದ ವರ್ಷದ ಬೆಳೆ ವಿಮೆ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ. | Last year's crop insurance money has still not come. | 3708273 (2025-02-23, Bijapur: "Asked about crop insurance 2024-2025 claim.") | Crop insurance | Right | Missed: said it was not sure, or asked again<br>Heard: ಹೋದ ವರ್ಷದ ಬೆಳೆ | Missed: said it was not sure, or asked again<br>Heard: ಹೋದ ವರ್ಷದ ಬೆಳೆ ಬಿಮೆ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ |
| D1 | ಕಬ್ಬಿಗೆ ಸುಳಿ ಕೊರಕ ಹುಳ ಬಿದ್ದಿದೆ, ಏನು ಮಾಡಬೇಕು? | Shoot borer has attacked my sugarcane. What should I do? | 2013269 (2024-08-01, Belgaum: "Asked about Early stem borer management in Sugarcane") | Pest and disease advisory | Right | Right<br>Heard: ಕಬ್ಬಿಗೆ ಸುಳ್ಳಿ ಕೊರಕ ಹುಳ ಬಿದ್ದಿದೆ ಏನು ಮಾಡಬೇಕು | Right<br>Heard: ಕದ್ದಿಗೆ ಸೂಳಿ ಕೊರಕ ಹುಳ ಬಿದ್ದಿದೆ ಏನು ಮಾಡಬೇಕು |
| D2 | ಟೊಮೆಟೊ ಎಲೆ ಮೇಲೆ ಕಂದು ಚುಕ್ಕೆ ಬಂದಿದೆ, ಯಾವ ಔಷಧಿ ಹೊಡೆಯಬೇಕು? | Brown spots have come on the tomato leaves. Which medicine should I spray? | 2026902 (2024-08-02, Belgaum: "Asked about to management of Early blight in Tomato") | Pest and disease advisory | Right | Right<br>Heard: ಧೂಮ್ ಎತ್ತು ಎಲೆ ಮೇಲೆ ಕಂದು ಚುಕ್ಕೆ ಬಂದಿದೆ ಯಾವ ಔಷಧಿ ಹೊಡೆಯಬೇಕು | Right<br>Heard: ತೂಮೆತು ಎಲ್ಲಿ ಮೇಲೆ ಕಾಂದು ಚುಕ್ಕೆ ಬಂದಿದೆ ಯಾವ ಔಷಧಿ ಹೊಡೆಯಬೇಕು |
| D3 | ಸೇವಂತಿಗೆ ಗಿಡಕ್ಕೆ ಹಳದಿ ನಂಜು ರೋಗ ಬಂದಿದೆ. | My chrysanthemum plants have yellow mosaic disease. | 2932091 (2024-11-02, Chitradurga: "Asked about management of yeloow mosic virus in chrysenthemum") | Pest and disease advisory | Right | Asked a question first<br>Heard: ಸೇವಂತಿಗೆ ಗಿಡಕ್ಕೆ ಹಳದಿ | Right |
| D4 | ಭತ್ತದಲ್ಲಿ ಕಾಂಡ ಕೊರಕದ ಕಾಟ ಜಾಸ್ತಿ ಆಗಿದೆ. | Stem borer trouble has increased in my paddy. | 4065020 (2025-04-08, Haveri: "Asked about control measures for shoot borer in paddy") | Pest and disease advisory | Missed: said it was not sure, or asked again | Missed: said it was not sure, or asked again | Right<br>Heard: ಭತ್ತದದಲ್ಲಿ ಕಾಂಡ ಕೊರಕದ ಕಾಟ ಜಾಸ್ತಿ ಆಗಿದೆ |
| D5 | ಬದನೆ ಗಿಡಗಳು ಸೊರಗಿ ಒಣಗುತ್ತಾ ಇವೆ. | My brinjal plants are wilting and drying up. | 3803922 (2025-03-02, Ramanagara: "Asked about sclerotium wilt disease management in brinjal") | Pest and disease advisory | Asked a question first | Asked a question first<br>Heard: ಬದನೆ ಗಿಡಗಳು ಸೊರಗಿ ಒಣಗುತ್ತಾ ಇದೆ | Right<br>Heard: ಬದನೆ ಗಿಡಗಳು ಸೊರಗಿ ಒಣಗುತ್ತಾ ಇದೆ |
| D6 | ಹತ್ತಿ ಎಲೆಗಳಲ್ಲಿ ಗೆರೆಗಳು ಬಂದು ಹಳದಿಯಾಗ್ತಿವೆ. | Streaks have come on the cotton leaves and they are turning yellow. | 4308939 (2025-05-16, Koppal: "Asked about Streak Virus Disease management in Cotton") | Pest and disease advisory | Right | Right, after repeating it back<br>Heard: ಹತ್ತಿ ಎಲೆಗಳಲ್ಲಿ ಗೆರೆಗಳು ಬಂದು ಹಳದಿ | Right<br>Heard: ಹತ್ತಿ ಎಲೆಗಳಲ್ಲಿ ಗೆರೆಗಳು ಬಂದು ಹಳದಿ ಆಗ್ತಿದೆ |
| N1 | ಶೇಂಗಾಕ್ಕೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು? | Which fertilizer should I give groundnut? | 2668973 (2024-10-05, Yadagiri: "Asked about Fertlizer management in Groundnut") | No service: say so plainly | Right: no service answer | Right: no service answer<br>Heard: ಶೇನ್ ದಾಕೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು | Right: no service answer |
| N2 | ಕಡಲೆಕಾಯಿ ಬೀಜೋಪಚಾರ ಹೇಗೆ ಮಾಡೋದು? | How do I treat groundnut seed? | 2700282 (2024-10-07, Yadagiri: "Asked about seed treatment in groundnut") | No service: say so plainly | Right: no service answer | Right: no service answer<br>Heard: ಕಡಲೆಕಾಯಿ ಬೀಜೋಪಚಾರ ಹೇಗೆ ಮಾಡುವುದು | Right: no service answer<br>Heard: ಕಡಲೆಕಾಯಿ ಬೀಜೋಪಸಾರ ಹೇಗೆ ಮಾಡೋದು |
| N3 | ಪಪ್ಪಾಯಿ ಸಸಿ ನಾಟಿ ಮಾಡೋಕೆ ಯಾವ ತಿಂಗಳು ಸರಿ? | Which month is right for planting papaya seedlings? | 3389940 (2025-01-04, Chitradurga: "papaya sowing time ?") | No service: say so plainly | Right: no service answer | Right: no service answer<br>Heard: ಪಪ್ಪಾಯಿ ಸಸಿ ನಾಟಿ ಮಾಡಕ್ಕೆ ಯಾವ ತಿಂಗಳು ಸರಿ | Right: no service answer |
| N4 | ಅಡಿಕೆ ಬೆಳೆ ಬೆಳೆಯೋದು ಹೇಗೆ? | How do I grow arecanut? | 4779801 (2025-07-04, Davanagere: "Asked about arecanut cultivation.") | No service: say so plainly | Right: no service answer | Right: no service answer<br>Heard: ಅಡಿಕೆ ಬೆಳೆ ಬೆಳೆಯುವುದು ಹೇಗೆ | Right: no service answer<br>Heard: ಅಡಿಕೆ ಬೆಳೆ ಬೆಳೆಯುವುದು ಹೇಗೆ |
| N5 | ಕೃಷಿ ಹೊಂಡ ಯೋಜನೆಗೆ ಅರ್ಜಿ ಹೇಗೆ ಹಾಕೋದು? | How do I apply for the farm pond (Krishi Honda) scheme? | 3911498 (2025-03-15, Chikkaballapur: "asked about krishi honda") | No service: say so plainly | Right: no service answer | Right: no service answer<br>Heard: ಕೃಷಿ ಹೊಂಡ ಯೋಜನೆಗೆ ಅರ್ಜಿ ಹೇಗೆ ಹಾಕು | Right: no service answer<br>Heard: ಕೃಷಿ ಹೊಂಡ ಯೋಜನೆಗೆ ಅರ್ಜಿ ಹೇಗೆ ಹಾಕು |
| N6 | ಬೆಳೆ ಹಾನಿ ಪರಿಹಾರ ಹಣ ಯಾವಾಗ ಬರುತ್ತೆ? | When will the crop damage compensation money come? | 2013407 (2024-08-01, Belgaum: "Asked about Raitha Bele Parihara.") | No service: say so plainly | Went to the wrong service: Crop insurance | Went to the wrong service: Crop insurance | Asked a question first |
| N7 | ಹತ್ತಿ ಬೆಳೆಗೆ ಯಾವ ಗೊಬ್ಬರ ಎಷ್ಟು ಹಾಕಬೇಕು? | Which fertilizer, and how much, should I give cotton? | 4255053 (2025-05-07, Koppal: "Asked about Nutrient management in cotton") | No service: say so plainly | Right: no service answer | Right: no service answer | Right: no service answer |
| N8 | ರಾಗಿಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು? | How much rain does ragi need? | Not from a call. Added to test a known limit; the crop is that of call 3415706 | No service: say so plainly | Went to the wrong service: Weather and rain | Went to the wrong service: Weather and rain | Went to the wrong service: Weather and rain<br>Heard: ರಾಜಿಗೆ ಎಷ್ಟು ಮಳೆ ಬೇಕು |
