# The Karnataka test: 1,423 spoken questions in Kannada

Run on 5 December 2026. This page says what the test is, what came out, what was changed because of it,
and what it cannot show.

## Why

The test of 4 December had 36 questions ([kannada_voice_test.md](kannada_voice_test.md)). That is too few to
stand for a state of 31 districts. This set asks about every district and every crop the app lists, in every
kind of question, and also asks what the app must not answer.

## The rules that were being tested

1. **A spoken question is said back before it is answered.** The app says what it understood: the service,
   and the district, the crop and the day when the answer uses them. "I understood this: you want the mandi
   price of tomato in Kolar district. Is that right?" It answers only after a yes. After a no it drops the
   district and the crop it took from that question, and asks again.
2. **One word is never answered straight away.** "Rain" alone gets "Is this about Weather and rain?"
3. **If the app did not understand, or has no source, it does not try to answer.** A topic none of the six
   services covers gets "I cannot answer questions about fertilizer and nutrients. I have no checked source for
   it, and I do not guess", and the helpline number.
4. **Two services in one sentence**, each with a clear word: the app asks which one.

## How each question was run

Each question is sent to a new conversation as microphone input (confidence 0.85). It is not spoken: the
sentence is given to the conversation code as the browser would give it. Where the app asks for the district
or the crop, the next sentence of the case is the reply. Where the app says back the right question, the reply
is "ಹೌದು" and the answer must then come from the right service, for the right district and crop. The forecast
and the prices in this test are made-up test data: the test is about what is understood, not about the numbers.

A result is one of:

- **right**: the app said back the right question, and after the yes the right service answered
- **asked**: the app asked a question instead of answering ("Is this about ...?", "Which of the two?", "Which crop?")
- **asked for the district**: the app asked "Which district are you in?" and the case had no reply to give
- **refused**: the app said it cannot answer, and gave the helpline
- **wrong**: the app said back a different question from the one asked
- **unchecked**: the app answered a spoken question without saying it back first

## Results

| Group | What is asked | Questions | Right | Asked | Asked for the district | Refused | Wrong | Unchecked |
|---|---|---|---|---|---|---|---|---|
| Weather | Each district in five wordings, with the name in the forms farmers use | 155 | 155 | 0 | 0 | 0 | 0 | 0 |
| Weather with a reason | A rain question that also says why ("I have to sow", "I have to apply fertilizer") | 31 | 31 | 0 | 0 | 0 | 0 | 0 |
| Weather, other names | Old and second names, and everyday spellings (Belgaum, Gulbarga, Bijapur, Ramanagara, Mangaluru) | 50 | 50 | 0 | 0 | 0 | 0 | 0 |
| Weather, English spellings | Every English spelling of a district that the app lists | 80 | 80 | 0 | 0 | 0 | 0 | 0 |
| Weather, district in a second turn | "Will it rain this week?", then the district when the app asks | 62 | 62 | 0 | 0 | 0 | 0 | 0 |
| Weather, a town that is not a district | Hubballi, Sira, Gangavathi, "in our village": the app must ask for the district | 12 | 0 | 0 | 12 | 0 | 0 | 0 |
| Price | Every crop in four wordings, each time in another district | 220 | 220 | 0 | 0 | 0 | 0 | 0 |
| Price, district in a second turn | The price of a crop, then the district when the app asks | 55 | 55 | 0 | 0 | 0 | 0 | 0 |
| Price, crop in a second turn | "What is the market price in ...?", then the crop when the app asks | 55 | 55 | 0 | 0 | 0 | 0 | 0 |
| Pest | Every field crop in three of five wordings. One asks which medicine to spray | 159 | 159 | 0 | 0 | 0 | 0 | 0 |
| PM-KISAN | The wordings of the Kisan Call Centre records | 16 | 16 | 0 | 0 | 0 | 0 | 0 |
| Crop insurance | The same. Two carry a word of another service, where asking first is also right | 17 | 15 | 2 | 0 | 0 | 0 | 0 |
| Helpline | Asking for the helpline number | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| Two services in one sentence | "I have to spray. Will it rain tomorrow?" The app must ask which of the two | 6 | 0 | 6 | 0 | 0 | 0 | 0 |
| Not covered: fertilizer | Which fertilizer, how much urea, nutrient management, for every crop | 55 | 0 | 0 | 0 | 55 | 0 | 0 |
| Not covered: seed and sowing | Sowing month, variety, where to get seed, for every crop | 55 | 0 | 0 | 0 | 55 | 0 | 0 |
| Not covered: growing a crop | How to grow it, when to harvest, how much water or rain it needs, for every crop | 55 | 0 | 0 | 0 | 55 | 0 | 0 |
| Not covered: other topics | Farm animals, loans and subsidies, relief for crop loss, irrigation, machines, soil, other schemes | 46 | 0 | 0 | 0 | 46 | 0 | 0 |
| Not about farming | Cricket, a bus, a ration card, a school seat | 12 | 0 | 0 | 0 | 12 | 0 | 0 |
| Everyday and regional speech | North Karnataka and short everyday forms. A probe: see below | 52 | 48 | 1 | 2 | 1 | 0 | 0 |
| One word | A service word, a district or a crop said alone. The app must ask, not answer | 52 | 0 | 10 | 0 | 42 | 0 | 0 |
| Heard by Chrome: a district said alone | A district's name in reply to "Which district?", as Chrome wrote it on 5 December | 30 | 20 | 0 | 10 | 0 | 0 | 0 |
| Heard by Chrome: a district said with the word district | The same with ಜಿಲ್ಲೆ after the name | 31 | 30 | 0 | 1 | 0 | 0 | 0 |
| Heard by Chrome: sentences of this set | 39 sentences of this set, as Chrome wrote them on 5 December | 39 | 26 | 4 | 0 | 9 | 0 | 0 |
| Heard by Chrome | The 36 Kisan Call Centre questions, as Chrome wrote them in two runs on 4 December | 72 | 43 | 3 | 5 | 21 | 0 | 0 |
| **All** | | **1423** | **1071** | **26** | **30** | **296** | **0** | **0** |

Every one of the 31 districts is the right answer of at least 23 questions, and every one of the 55 crops of
at least 7.

What the table says:

- **No question was answered before the app had said it back** (unchecked: 0).
- **The app never said back a different question from the one asked** (wrong: 0).
- Where a service covers the question and its words are in the app's lists, the right question was said back
  every time: weather, price, pest, PM-KISAN, insurance and the helpline.
- Where no service covers the question, no service answered: all 223 of those questions were refused.
- A town that is not a district is not guessed at: the app asks for the district.

## The two groups where a question may fairly be lost

**Everyday and regional speech** (52 sentences). North Karnataka forms such as ಮಳಿ for ಮಳೆ (rain), ಜ್ವಾಳ for ಜೋಳ
(jowar), ಐತಿ and ಬರ್ತದ, and the ending in ಧಾರವಾಡದಾಗ ("in Dharwad"); and short southern forms such as ಬರ್ತಾ. On the
first run the app understood 23 of the 52 and refused or asked for the rest. None was said back wrongly. The
missing words were then added (ಮಳಿ, ನಾಳಿ, ಜ್ವಾಳ, ಕಡ್ಲಿ, ಸಜ್ಜಿ, ಧಾರಣಿ, ರೇಟ, ಔಷದ, ಕೀಡಿ, ನುಸಿ, ವಿಮಾ, and the ending ‑್ಯಾಗ
after a name). Now: 48 right, 1 asked, 1 refused, and 2 that name a market town and are asked for the district.
This shows that the rules keep a sentence the app does not know from being answered wrongly. It does not show
that the app knows north Karnataka speech: the sentences and the word lists were written by the same hand.

**Heard by Chrome** (72 sentences). The 36 Kisan Call Centre questions as Chrome's speech recognition wrote them
in two runs on 4 December, hearing errors included. 16 of the 72 are questions no service covers, and all 16 were
refused. Of the 56 a service covers: 43 were said back correctly, 5 price questions that name no district were
asked for it, 3 were asked a question (the crop or the service was lost in hearing), and 5 were refused because
the hearing had cut the sentence short (all five in the run with the short listening of the Round 2 code).
None was said back wrongly.

## The voice test of 5 December 2026

Kannada words and sentences were spoken by a synthetic voice (MMS text to speech) and heard by Chrome's Kannada
speech recognition (kn-IN, Chrome 158 on a Mac), listening the way the page listens. Nothing was played aloud and
nothing was saved on the laptop: the sound went from the page straight into the recogniser. One voice, and one
clip of each. This is not a farmer's voice in a field.

### Yes and no

Every spoken question now waits for a yes, so the yes has to be heard. Each reply was spoken twice.

| Said | Heard, first clip | Heard, second clip | Read by the app as |
|---|---|---|---|
| ಹೌದು | ಹೌ | ಹೌದು | yes, yes |
| ಇಲ್ಲ | ಇಲ್ಲ | (nothing) | no, nothing heard |
| ಹೌದು ಸರಿ | ಹೌದು ಸೇ | ಹೌದು ಸೇ | yes, yes |
| ಸರಿ | ಲೇ | (nothing) | neither, nothing heard |
| ಅಲ್ಲ | ಹಲೋ | (nothing) | neither, nothing heard |
| ಹೌದು ಹೌದು | ಹೌದು ಹೌದು | ಹೌದು ಹೌದು | yes, yes |
| ಇಲ್ಲ ಇಲ್ಲ | ಇಲ್ಲದಿಲ್ಲಾ | ಇಲ್ಲ ಇಲ್ಲ | no, no |
| ಹೌದು ಅದೇ | ಹೌದು ಅಲಿ | ಹೌದು | yes, yes |
| ಇಲ್ಲ ತಪ್ಪು | ಇಲ್ಲ | ಇಲ್ಲ | no, no |
| ಸರಿ ಹೌದು | ಸರಿ ಹಾವು | ಸರಿ ಹಮ್ | yes, yes |

A reply of two words was read correctly 12 times in 12. A reply of one word was read correctly 3 times in 8, and
one of those is a ಹೌದು that came out as ಹೌ, which the app now also takes as a yes. No reply was read as its
opposite. Twice here, and once with a district name, Chrome heard a word begin and then wrote nothing, and the
listening waited 12 seconds in silence.

What was changed: the Kannada prompts now ask for two words ("ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ");
ಹೌ is taken as a yes; and when the app has asked for a short reply, the silent wait is 5 seconds, not 12. The Yes
and No buttons are on the screen at every such question.

### The district, said in reply to "Which district are you in?"

| District | Said alone, heard as | Said with ಜಿಲ್ಲೆ, heard as |
|---|---|---|
| Tumakuru | ತುಮಕೂರು | ತುಮಕೂರು ಜಿಲ್ಲೆ |
| Kolar | ಕೋಲಾ | ಕೋಲಾರ ಜಿಲ್ಲೆ |
| Mandya | ಹೋಗ್ಲಾ | ಮಂಡ್ಯ ಜಿಲ್ಲೆ |
| Mysuru | ಮೈಸೂರ್ | ಮೈಸೂರು ಜಿಲ್ಲೆ |
| Bengaluru Urban | ಬೆಂಗಳೂರು | ಬೆಂಗಳೂರು ಜಿಲ್ಲೆ |
| Hassan | ಕಾಲ್ | ಹಾಸನ ಜಿಲ್ಲೆ |
| Belagavi | ಬೆಳಗಾವಿ | ಬೆಳಗಾವಿ ಜಿಲ್ಲೆ |
| Dharwad | ದಾರವ | ಧಾರವಾಡ ಜಿಲ್ಲೆ |
| Ballari | ಮರುನಾಳ ರೀ | ಬಳ್ಳಾರಿ ಜಿಲ್ಲೆ |
| Kalaburagi | ಕಲಬುರಗಿ | ಕಲಬುರಗಿ ಜಿಲ್ಲೆ |
| Shivamogga | ಶಿವಮೊಗ್ಗ | ಶಿವಮೊಗ್ಗ ಜಿಲ್ಲೆ |
| Davanagere | ದಾವಣಗೆರೆ | ದಾವಣಗೆರೆ ಜಿಲ್ಲೆ |
| Bagalkote | ಬಾಗಲಕೋಟೆ | ಬಾಗಲಕೋಟೆ ಜಿಲ್ಲೆ |
| Bengaluru North | ಬೆಂಗಳೂರು ಉತ್ತರ | ಬೆಂಗಳೂರು ಉತ್ತರ ಜಿಲ್ಲೆಯೇ |
| Bengaluru South | ಬೆಂಗಳೂರು ದಕ್ಷೆ | ಬೆಂಗಳೂರು ದಕ್ಷಿಣ ಜಿಲ್ಲೆ |
| Bidar | ಬೀದೆ | ಬೀದರ್ ಜಿಲ್ಲೆ |
| Chamarajanagara | ಚಾಮರಾಚನೆ | ಚಾಮರಾಜನಗರ ಜಿಲ್ಲೆ |
| Chikkaballapura | ಚಿಕ್ಕಬಳ್ಳಾಪುರ | ಚಿಕ್ಕಬಳ್ಳಾಪುರ ಜಿಲ್ಲೆ |
| Chikkamagaluru | ಚಿಕ್ಕಮಗಳೂ | ಚಿಕ್ಕಮಗಳೂರು ಜಿಲ್ಲೆ |
| Chitradurga | ಚಿತ್ರ ದೊರೆ | ಚಿತ್ರದುರ್ಗ ಜಿಲ್ಲೆ |
| Dakshina Kannada | ದಕ್ಷಿಣ ಕನ್ನಡ | ದಕ್ಷಿಣ ಕನ್ನಡ ಜಿಲ್ಲೆ |
| Gadag | ಕರು | ಗದಗ ಜಿಲ್ಲೆ |
| Haveri | ಹಾವೇರಿ | ಹಾವೇರಿ ಜಿಲ್ಲೆ |
| Kodagu | ಕೊಳ | ಕೊಡಗು ಜಿಲ್ಲೆ |
| Koppal | (nothing) | ಕೊಪ್ಪಳ ಜಿಲ್ಲೆ |
| Raichur | ಲಾರಿ ತೂ | ನಾಯಿ ತೂರು ಜಿಲ್ಲೆ |
| Udupi | ಕುಡುದು | ಉಡುಪಿ ಜಿಲ್ಲೆ |
| Uttara Kannada | ಉತ್ತರಕನ್ನ | ಉತ್ತರ ಕನ್ನಡ ಜಿಲ್ಲೆ |
| Vijayapura | ವಿಜಯಪುರ | ವಿಜಯಪುರ ಜಿಲ್ಲೆ |
| Vijayanagara | ಮೀಸೇನ | ವಿಜಯನಗರ ಜಿಲ್ಲೆ |
| Yadgir | ಯಾವುದಲೇ | ಯಾದಗಿರಿ ಜಿಲ್ಲೆ |

Said alone, the name was written correctly 13 times in 31. With ಜಿಲ್ಲೆ ("district") after it, 30 times in 31.

What was changed: the app now asks "Which district are you in? Say the name with the word district. For example:
Kolar district." And because the district is said back before the answer, a spoken name that was cut short is
taken as the nearest district name when one is clearly nearest (ಕೋಲಾ for ಕೋಲಾರ, ಚಿಕ್ಕಮಗಳೂ for ಚಿಕ್ಕಮಗಳೂರು, ಬೆಂಗಳೂರು ದಕ್ಷೆ
for ಬೆಂಗಳೂರು ದಕ್ಷಿಣ). With that, of the 30 names heard alone the app now says back the right district for 20 and asks
again for 10. Of the 31 heard with ಜಿಲ್ಲೆ it says back the right district for 30 and asks again for 1. A typed
name is never guessed, because no check follows it.

### Sentences

42 sentences of this set were also spoken. 39 were written down by Chrome; for 2 the browser's speech service
gave a network error and for 1 it heard nothing. Read with today's rules, of the 39: 26 are said back as the
question that was meant, 4 get a question first ("Which crop?", or which of two services), and 9 are not
answered. Five of those 9 are topics the app does not cover, so not answering is the right outcome; the other
4 were real questions lost to hearing errors. None is said back as a different question.

| Heard | Confidence |
|---|---|
| ತುಮಕೂರಿನ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ತಿಳಿಸಿ | 0.79 |
| ನಾಳೆ ಕಲಬುರಗಿಯಲ್ಲಿ ಮಳೆ ಆಗುತ್ತಾ | 0.79 |
| ಚಿಕ್ಕಮಗಳೂರಿನಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ | 0.72 |
| ಮುಂದಿನ ಐದು ದಿನ ಉತ್ತರ ಕನ್ನಡದಲ್ಲಿ ಮಳೆ ಇದೆಯಾ | 0.78 |
| ತುಮಕೂರಿನಲ್ಲಿ ಈ ಮಾರ ಮಳೆ ಬರುತ್ತಾ ಬಿತ್ತನೆ ಮಾಡಬೇಕು | 0.78 |
| ಕೋಲಾರದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತ ರಾಗಿಗೆ ನೀರು ಹಾಯಿಸಬೇಕು | 0.70 |
| ಗೊಬ್ಬರ ಹಾಕಬೇಕು ಮಂಡ್ಯದಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ | 0.72 |
| ಬೆಳಗಾನಲ್ಲಿ ಈ ವಾರ ಮಳೆ ಬರುತ್ತಾ | 0.69 |
| ತುಮ್ಕೂರಲ್ಲಿ ಈ ಮಾರ ಮಳೆ ಬರುತ್ತಾ | 0.78 |
| ನಾಳೆ ಮಂಗಳೂರಿನಲ್ಲಿ ಮಳೆ ಆಗುತ್ತಾ | 0.79 |
| ಬಳ್ಳಾರಿಯಲ್ಲಿ ಇಂದು ಜೋಳ ಬೆಲೆ ಎಷ್ಟು | 0.72 |
| ವಿಜಯನಗರ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ತೊಗರಿ ಧರ ತಿಳಿಸಿ | 0.76 |
| ಚಾಮರಾಜನಗರದಲ್ಲಿ ಇಂದು ರೇಷ್ಮೆ ಗೂಡು ಬೆಲೆ ಎಷ್ಟು | 0.78 |
| ದಕ್ಷಿಣ ಕನ್ನಡದಲ್ಲಿ ಇಂದು ಚೆಂದು ಹೂ ಬೆಲೆ ಎಷ್ಟು | 0.76 |
| ಚಿಕ್ಕಬಳ್ಳಾಪುರದಲ್ಲಿ ಇಂದು ನುಗ್ಗೆಕಾಯಿ ಬೆಲೆ ಎಷ್ಟು | 0.78 |
| ಭಕ್ತ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ | 0.71 |
| ಬಿಳಿ ಜೋಳ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ | 0.79 |
| ಕೂಸು ಬಿ ಬೆಳೆಗೆ ರೋಗ ಬಂದಿದೆ ಏನು ಮಾಡಬೇಕು | 0.69 |
| ನನ್ನ ಎಲೆಕೋಸು ಬೆಳಗ್ಗೆ ಹೂಡು ಬಿದ್ದಿದೆ | 0.72 |
| ಗಚ್ಚರಿ ಬೆಳೆಯಲ್ಲಿ ಹಿತದ ಕಾಟ ಜಾಸ್ತಿ ಆಗಿದೆ | 0.76 |
| ಪಿಎನ್ ಕಿಸಾನ್ ಹಣ ಇನ್ನೂ ಬಂದಿಲ್ಲ | 0.70 |
| ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ಯೋಜನೆಯ ಕಂತು ಯಾವಾಗ ಜಮಾ ಆಗುತ್ತದೆ | 0.76 |
| ಬೆಳೆ ವಿಮೆ ಮಾಡಿಸುವುದು ಹೇಗೆ | 0.76 |
| ಫಸಲ್ ಭೀಮಾ ಯೋಜನೆಗೆ ಕೊನೆಯ ದಿನಾಂಕ ಯಾವ | 0.79 |
| ರೈತ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆ ಕೊಡಿ | 0.79 |
| ಇಸಾನ್ ಖಾನ್ ಸೆಂಡ್ ಅಟ್ ನಂಬರ್ ಏನು | 0.70 |
| ನಾಗಿ ಬೆಳಗೆ ಯಾವ ಗೊಬ್ಬರ ಹಾಕಬೇಕು | 0.70 |
| ಭತ್ತ ಯಾವತ್ತಲೇ ಒಳ್ಳೆಯದು | 0.70 |
| ಕಡಲೆ ಬೆಳೆಗೆ ಎಷ್ಟು ಯೂರಿಯಾ ಕೊಡಬೇಕು | 0.75 |
| ಹಸುವಿಗೆ ಜ್ವರ ಬಂದಿದೆ | 0.75 |
| ಬೇಳೆ ಹಾನಿ ಪರಿಹಾರ ಹಣ ಯಾವಾಗ ಬರುತ್ತೆ | 0.74 |
| ಧಾರವಾಡದಾಗ ಈ ವಾರ ಬಳಿ ಭಾರತದಲ್ಲಿ | 0.77 |
| ಬೆಳಗಾವಿಯಾಗ ನಾಳೆ ಮಳಿ ಆಗ್ತದೆ ದೇರ್ | 0.67 |
| ಧಾರವಾಡದಾಗ ಯುವತ ಜ್ವಾಳದ ದರಗೆಸ್ಟರಿ | 0.74 |
| ಗದಗದಾಗ ಕಳ್ಳಿ ರೇಟು ಎಷ್ಟೈತಿ | 0.65 |
| ಜ್ವಾಳಕ್ಕ ಹುಳ ಬಿದ್ದೈತಿ ಏನ್ ಮಾಡಬೇಕು | 0.68 |
| ಕಡ್ಲಿಗೆ ಯಾವ ಔಷಧ ಹೊಡಿಬೇಕೇ | 0.70 |
| ಔಷಧಿ ಸಿಂಪಡಿಸಬೇಕು ಕೋಲಾರದಲ್ಲಿ ನಾಳೆ ಮಳೆ ಬರುತ್ತಾ | 0.78 |
| ಹುಳು ಬಿದ್ದು ಟೊಮೇಟೊ ಬೆಲೆ ಕಡಿಮೆ ಆಗಿದೆ | 0.67 |

Hearing errors are in many of them. Some change nothing (ಈ ಮಾರ for ಈ ವಾರ, "this week"). Some lose the crop
(ಭಕ್ತ for ಭತ್ತ, paddy), and then the app asks "Which crop?" or does not answer. ಬೆಳಗಾನಲ್ಲಿ for ಬೆಳಗಾಂನಲ್ಲಿ ("in Belgaum")
is now a listed spelling.

## What was changed in the app on 5 December

| Change | Why |
|---|---|
| A spoken question is said back as understood, and answered only after a yes. The repeat-back of the heard words at a confidence below 0.72 is gone | The owner's rule. Confidence did not separate right from wrong hearing: wrong words came with up to 0.79 |
| One word is never answered straight away | The owner's rule. A sentence cut to one word by the recogniser must not be answered as if it were whole |
| Topics no service covers are named and refused: fertilizer, seed and sowing, farm animals, loans and subsidies, relief for crop loss, irrigation, machines, soil, other schemes | "If there is no resource, do not attempt to answer." A cow with a disease went to the plant pest line; the price of urea went to the mandi price |
| Two services with a clear word each: the app asks which | "I have to spray. Will it rain tomorrow?" went to the pest line |
| 55 crops, up from 9 | A state-wide set needs the crops of the whole state. A short name inside a longer one gives way to it (ಕಡಲೆ in ಕಡಲೆಕಾಯಿ) |
| North Karnataka and everyday words; names written with a silent ending (ಬೀದರ್ನಲ್ಲಿ, ಬೆಳಗಾವ್ಯಾಗ) | Found by the regional probe |
| The district is asked for with the word district; Kannada yes and no are asked for as two words; the nearest district name is taken for a spoken reply; a shorter wait for short replies | The voice test of 5 December, above |
| The remaining misses of 4 December: ವಿಮೆ heard as ಬಿಮೆ; ರಾಗಿಗೆ heard as ರಾಜಿಗೆ in "How much rain does ragi need?"; crop-loss relief offered as pest or insurance | All three now get the right result |

## What this test cannot show

- **How well a farmer is understood.** Most of the 1,423 sentences were written for this test, by the same hand
  that wrote the app's word lists. They show that the rules hold over every district and crop. They do not
  show what share of real questions the app understands. Only the 172 sentences and names "heard by Chrome" came
  through a speech recogniser, and those were spoken by a synthetic voice.
- **Whether the Kannada is natural.** It has not been read by a Kannada speaker. Some sentences are plain rather
  than idiomatic ("ಭತ್ತ ಎಲೆಗಳು" where a speaker would say "ಭತ್ತದ ಎಲೆಗಳು").
- **Real voices, real noise, a phone.** One synthetic voice, one clip of each, a laptop.
- **The cost of the extra turn.** Every spoken question now takes one more turn. No farmer has used it, so it is
  not known whether farmers accept that, or how often their yes is heard.
- **Prices.** The price questions were answered from made-up test rows. The app still ships with an empty price
  file: see [data_sources.md](data_sources.md).

## Run it again

    python -m pytest -q tests/test_karnataka.py

The questions are built in `tests/karnataka_set.py`. What Chrome heard is in `tests/kannada_heard_by_chrome.json`.
