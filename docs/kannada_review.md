# Kannada review sheet

Every Kannada line the app speaks or shows, with its meaning in English, for a Kannada speaker to check.
Generated from `krishi_voice/strings.py`, `krishi_voice/catalogue.py` and `krishi_voice/examples.py` on
30 November 2026. If this sheet and those files ever differ, the files are what the app uses.

## Where the Kannada stands

| Statement | Label |
|---|---|
| The Kannada was written during the hackathon | Actual result |
| Every line was read again on 29 November 2026 and five lines were changed; three new lines were added, and two more changed when Hindi and Tamil were added (all marked below) | Actual result |
| The word lists were widened on 29 November for spoken forms, loan words in Kannada script and older place names, each with a test in `tests/test_router.py` | Actual result |
| On 30 November 2026 the other 19 districts of Karnataka were added, and the line for a district that was not heard was reworded | Actual result |
| A Kannada speaker has read and corrected every line | Not done yet. This sheet is for that |
| The browser hears these sentences correctly from a real voice | Not tested here. Use the listening check at `/check?lang=kn` |

Wording that no Kannada speaker has reviewed can sound stiff, bookish or wrong for
a district. Until a speaker has signed this sheet, the page keeps its note that the Kannada is unchecked.

## How to do the review (about 20 minutes)

1. Read each Kannada line aloud. It will be spoken to a farmer, so judge it by ear.
2. In the last column write OK, or the line as you would say it.
3. Put each correction into `krishi_voice/strings.py` (the one place every line lives), keeping the `{...}` blanks.
4. Run `python -m pytest -q`. One test checks that every language still has the same blanks.
5. When every line is OK, shorten `prototype_note` in `krishi_voice/strings.py` and fill in the box at the foot of this sheet.

## Lines the app speaks

Blanks such as `{district}` are filled in when the line is used. These lines are also shown on screen.

| # | Key | English | Kannada | Note | Reviewer: OK, or the correction |
|---|---|---|---|---|---|
| 1 | `ask_problem` | Tell me your problem. Press the button and speak. | ನಿಮ್ಮ ಸಮಸ್ಯೆ ಹೇಳಿ. ಬಟನ್ ಒತ್ತಿ ಮಾತನಾಡಿ. |  | |
| 2 | `another_question` | Do you have another question? | ಇನ್ನೊಂದು ಪ್ರಶ್ನೆ ಇದೆಯೇ? |  | |
| 3 | `confirm` | You said: {text}. Is that right? Say yes or no. | ನೀವು ಹೇಳಿದ್ದು: {text}. ಸರಿಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |  | |
| 4 | `greeting` | Namaskara. | ನಮಸ್ಕಾರ. |  | |
| 5 | `is_it_service` | Is this about {a}? Say yes or no. | ಇದು {a} ಬಗ್ಗೆಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. | Look closely. A service name is dropped in as it is. Read it with each of the six names, for example “ಇದು ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಬಗ್ಗೆಯೇ?”. | |
| 6 | `ask_crop` | Which crop? | ಯಾವ ಬೆಳೆ? |  | |
| 7 | `ask_district` | Which district are you in? | ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿ ಇದ್ದೀರಿ? |  | |
| 8 | `which_district` | Did you say {a} or {b}? | ನೀವು ಹೇಳಿದ್ದು {a} ಅಥವಾ {b}? | Look closely. Is this how a person would ask “Did you say Mandya or Mysuru?” | |
| 9 | `which_service` | Is this about {a} or {b}? | ಇದು {a} ಬಗ್ಗೆಯೇ ಅಥವಾ {b} ಬಗ್ಗೆಯೇ? | Look closely, for the same reason: two service names are dropped in. | |
| 10 | `not_heard` | I could not hear you. Please speak again from a quieter place. | ನನಗೆ ಕೇಳಿಸಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಶಾಂತವಾದ ಜಾಗದಿಂದ ಮತ್ತೆ ಹೇಳಿ. |  | |
| 11 | `say_again_slowly` | Please say it again, slowly. | ದಯವಿಟ್ಟು ನಿಧಾನವಾಗಿ ಮತ್ತೆ ಹೇಳಿ. |  | |
| 12 | `sorry_again` | Sorry. Please say it again. | ಕ್ಷಮಿಸಿ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಹೇಳಿ. |  | |
| 13 | `use_buttons` | I am still not getting it. Please tap one of the buttons, or call the farmer helpline on {number}. | ನನಗೆ ಇನ್ನೂ ಅರ್ಥವಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಒಂದು ಬಟನ್ ಒತ್ತಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. |  | |
| 14 | `other_language` | I work in Kannada, Hindi, Tamil and English for now. Please ask in one of them, or call the farmer helpline on {number}. | ಸದ್ಯಕ್ಕೆ ನಾನು ಕನ್ನಡ, ಹಿಂದಿ, ತಮಿಳು ಮತ್ತು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಮಾತ್ರ ಕೆಲಸ ಮಾಡುತ್ತೇನೆ. ದಯವಿಟ್ಟು ಅವುಗಳಲ್ಲಿ ಒಂದರಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. | Changed on 29 Nov: Hindi and Tamil were added to the languages it names. | |
| 15 | `not_sure` | I am not sure who handles this, so I will not guess. Please call the farmer helpline on {number}. | ಇದನ್ನು ಯಾರು ನೋಡಿಕೊಳ್ಳುತ್ತಾರೆ ಎಂದು ನನಗೆ ಖಚಿತವಿಲ್ಲ, ಹಾಗಾಗಿ ನಾನು ಊಹೆ ಮಾಡುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. |  | |
| 16 | `cannot_answer_crop` | I cannot answer this question about {crop}. I have no checked source for it, and I do not guess farming advice. Please call the farmer helpline on {number}. | {crop} ಬಗ್ಗೆ ಇರುವ ಈ ಪ್ರಶ್ನೆಗೆ ನಾನು ಉತ್ತರ ಹೇಳಲಾರೆ. ಇದಕ್ಕೆ ಪರಿಶೀಲಿಸಿದ ಮಾಹಿತಿ ನನ್ನ ಬಳಿ ಇಲ್ಲ, ಮತ್ತು ಕೃಷಿ ಸಲಹೆಯನ್ನು ನಾನು ಊಹೆ ಮಾಡಿ ಹೇಳುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. | New on 30 Nov. Said when a full question about a crop has no service that covers it, for example how to grow ragi. Look closely: it should say plainly that the app cannot answer, give the reason (no checked information), and not sound like a refusal to help. | |
| 17 | `need_full_question` | I do not know what this is about. Please say the full question. | ಇದು ಯಾವುದರ ಬಗ್ಗೆ ಎಂದು ನನಗೆ ತಿಳಿಯಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಪೂರ್ತಿ ಪ್ರಶ್ನೆಯನ್ನು ಹೇಳಿ. |  | |
| 18 | `crop_not_known` | I did not catch the crop. I know these for now: {names}. | ಬೆಳೆಯ ಹೆಸರು ನನಗೆ ಗೊತ್ತಾಗಲಿಲ್ಲ. ಸದ್ಯಕ್ಕೆ ನನಗೆ ಗೊತ್ತಿರುವ ಬೆಳೆಗಳು: {names}. | Changed on 29 Nov. Was “ಬೆಳೆಯ ಹೆಸರು ನನಗೆ ಸಿಗಲಿಲ್ಲ”. ಸಿಗಲಿಲ್ಲ reads as “I did not get it”; ಗೊತ್ತಾಗಲಿಲ್ಲ is “I could not make it out”. | |
| 19 | `district_not_known` | I did not catch the district. Please say it again, or tap it in the list. | ಜಿಲ್ಲೆಯ ಹೆಸರು ನನಗೆ ಗೊತ್ತಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಅಥವಾ ಪಟ್ಟಿಯಲ್ಲಿ ಅದನ್ನು ಒತ್ತಿ. | Changed on 30 Nov. The app used to read out the districts it knows. With 31 districts that is too long to say, so it now asks again and offers them as buttons. ಗೊತ್ತಾಗಲಿಲ್ಲ as in the line above. | |
| 20 | `weather_week` | {district}, next {days} days: rain is forecast on {rain_days} of them, about {mm} millimetres in total. The wettest day is {wet_day}. | {district}: ಮುಂದಿನ {days} ದಿನಗಳಲ್ಲಿ {rain_days} ದಿನ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ, ಒಟ್ಟು ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್. ಹೆಚ್ಚು ಮಳೆ {wet_day} ರಂದು. | Look closely. The longest spoken line. Read it aloud with numbers in it. | |
| 21 | `weather_dry` | {district}: no rain is forecast in the next {days} days. | {district}: ಮುಂದಿನ {days} ದಿನಗಳಲ್ಲಿ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇಲ್ಲ. |  | |
| 22 | `weather_tomorrow` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. Chance of rain: {chance} percent. | {district}, ನಾಳೆ, {date}: ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ. ಮಳೆಯ ಸಾಧ್ಯತೆ: ಶೇಕಡಾ {chance}. |  | |
| 23 | `weather_unavailable` | I cannot reach the weather forecast right now, so I will not guess. Please ask again in a little while. | ಈಗ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಸಿಗುತ್ತಿಲ್ಲ, ಹಾಗಾಗಿ ನಾನು ಊಹೆ ಮಾಡುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಕೇಳಿ. |  | |
| 24 | `weather_tomorrow_no_chance` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. | {district}, ನಾಳೆ, {date}: ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ. |  | |
| 25 | `weather_source` | Open-Meteo forecast | ಓಪನ್-ಮೀಟಿಯೊ ಮುನ್ಸೂಚನೆ | Look closely. Is this how Open-Meteo should be written in Kannada? | |
| 26 | `pest_advice` | This is a pest or disease question. Do not spray anything yet. Show a plant to your Raitha Samparka Kendra or agriculture office today. They will tell you the right medicine and dose. | ಇದು ಕೀಟ ಅಥವಾ ರೋಗದ ಪ್ರಶ್ನೆ. ಈಗ ಏನನ್ನೂ ಸಿಂಪಡಿಸಬೇಡಿ. ಇಂದೇ ಒಂದು ಗಿಡವನ್ನು ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ ಅಥವಾ ಕೃಷಿ ಕಚೇರಿಯಲ್ಲಿ ತೋರಿಸಿ. ಸರಿಯಾದ ಔಷಧಿ ಮತ್ತು ಪ್ರಮಾಣವನ್ನು ಅವರು ಹೇಳುತ್ತಾರೆ. | Changed on 29 Nov. Was “…ಕೃಷಿ ಕಚೇರಿಗೆ ತೋರಿಸಿ”; now “…ಕೃಷಿ ಕಚೇರಿಯಲ್ಲಿ ತೋರಿಸಿ” (show it at the office). | |
| 27 | `pest_no_dose` | I never give a pesticide name or a dose. | ನಾನು ಯಾವುದೇ ಕೀಟನಾಶಕದ ಹೆಸರು ಅಥವಾ ಪ್ರಮಾಣವನ್ನು ಹೇಳುವುದಿಲ್ಲ. |  | |
| 28 | `pest_source` | fixed safety advice in this app, not a diagnosis | ಈ ಆ್ಯಪ್‌ನಲ್ಲಿರುವ ಸ್ಥಿರ ಸುರಕ್ಷತಾ ಸಲಹೆ, ಇದು ರೋಗನಿರ್ಣಯ ಅಲ್ಲ | Look closely. Would a farmer understand ಸ್ಥಿರ ಸುರಕ್ಷತಾ ಸಲಹೆ and ರೋಗನಿರ್ಣಯ? | |
| 29 | `insurance_context` | Your last question was about crop damage, so I take this as a claim for that damage. | ನಿಮ್ಮ ಹಿಂದಿನ ಪ್ರಶ್ನೆ ಬೆಳೆ ಹಾನಿಯ ಬಗ್ಗೆ ಇತ್ತು, ಹಾಗಾಗಿ ಇದನ್ನು ಆ ಹಾನಿಯ ಕ್ಲೈಮ್ ಎಂದು ತೆಗೆದುಕೊಳ್ಳುತ್ತೇನೆ. |  | |
| 30 | `insurance_advice` | Crop insurance claims go through your bank or agriculture office. I cannot see your policy. Report the loss to them as soon as you can. | ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಥವಾ ಕೃಷಿ ಕಚೇರಿಯ ಮೂಲಕ ಆಗುತ್ತದೆ. ನಿಮ್ಮ ಪಾಲಿಸಿ ನನಗೆ ಕಾಣುವುದಿಲ್ಲ. ನಷ್ಟವನ್ನು ಆದಷ್ಟು ಬೇಗ ಅವರಿಗೆ ತಿಳಿಸಿ. |  | |
| 31 | `pmkisan_advice` | PM-KISAN payment status needs a login that I do not have. Ask at your Raitha Samparka Kendra, or check the PM-KISAN portal with your registered mobile number. | ಪಿಎಂ ಕಿಸಾನ್ ಹಣದ ಸ್ಥಿತಿ ನೋಡಲು ಲಾಗಿನ್ ಬೇಕು, ಅದು ನನ್ನ ಬಳಿ ಇಲ್ಲ. ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರದಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯಿಂದ ಪಿಎಂ ಕಿಸಾನ್ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನೋಡಿ. |  | |
| 32 | `directory_source` | service directory in this app, not live data | ಈ ಆ್ಯಪ್‌ನಲ್ಲಿರುವ ಸೇವಾ ಪಟ್ಟಿ, ಇದು ಲೈವ್ ಮಾಹಿತಿ ಅಲ್ಲ | Look closely. Would a farmer understand ಸೇವಾ ಪಟ್ಟಿ and ಲೈವ್ ಮಾಹಿತಿ? | |
| 33 | `helpline_advice` | The Kisan Call Centre is a free helpline for farmers. The number is {number}. | ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ ರೈತರಿಗಾಗಿ ಇರುವ ಉಚಿತ ಸಹಾಯವಾಣಿ. ಸಂಖ್ಯೆ {number}. |  | |
| 34 | `price_found` | {crop} in {market} market: {price} rupees per quintal, reported on {date}. | {market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop}: ಕ್ವಿಂಟಾಲ್‌ಗೆ {price} ರೂಪಾಯಿ, ವರದಿಯಾದ ದಿನಾಂಕ {date}. | Look closely. ಕ್ವಿಂಟಾಲ್‌ಗೆ: is this the word used at the mandi? | |
| 35 | `price_old` | No price was reported today. The latest I have for {crop} in {market} market is {price} rupees per quintal, from {date}. | ಇಂದು ಬೆಲೆ ವರದಿಯಾಗಿಲ್ಲ. {market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop} ಗೆ ನನ್ನ ಬಳಿ ಇರುವ ಇತ್ತೀಚಿನ ಬೆಲೆ ಕ್ವಿಂಟಾಲ್‌ಗೆ {price} ರೂಪಾಯಿ, ದಿನಾಂಕ {date}. |  | |
| 36 | `price_none` | I have no price for that crop and market, so I will not guess. Ask at your APMC market, or call the farmer helpline on {number}. | ಆ ಬೆಳೆ ಮತ್ತು ಮಾರುಕಟ್ಟೆಗೆ ನನ್ನ ಬಳಿ ಬೆಲೆ ಇಲ್ಲ, ಹಾಗಾಗಿ ನಾನು ಊಹೆ ಮಾಡುವುದಿಲ್ಲ. ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. |  | |
| 37 | `price_no_file` | No price file is loaded in this prototype, so I will not guess a price. Ask at your APMC market, or call the farmer helpline on {number}. | ಈ ಮಾದರಿಯಲ್ಲಿ ಬೆಲೆ ಕಡತ ಇಲ್ಲ, ಹಾಗಾಗಿ ನಾನು ಬೆಲೆಯನ್ನು ಊಹಿಸುವುದಿಲ್ಲ. ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. | Look closely. ಮಾದರಿ for “prototype” and ಕಡತ for “file”. | |
| 38 | `price_source` | price file supplied by the app owner, row dated {date} | ಆ್ಯಪ್ ಮಾಲೀಕರು ನೀಡಿದ ಬೆಲೆ ಕಡತ, ದಿನಾಂಕ {date} |  | |
| 39 | `source_line` | Source: {source}, {time} | ಮೂಲ: {source}, {time} |  | |
| 40 | `source_spoken` | Source: {source}. | ಮೂಲ: {source}. |  | |
| 41 | `no_source` | no source available, so no answer is given | ಮೂಲ ಲಭ್ಯವಿಲ್ಲ, ಹಾಗಾಗಿ ಉತ್ತರ ನೀಡಿಲ್ಲ |  | |
| 42 | `yes` | Yes | ಹೌದು |  | |
| 43 | `no` | No | ಇಲ್ಲ |  | |

## Labels on the page

Shown, not spoken.

| # | Key | English | Kannada | Note | Reviewer: OK, or the correction |
|---|---|---|---|---|---|
| 1 | `title` | Krishi Voice | ಕೃಷಿ ವಾಯ್ಸ್ | Changed on 29 Nov: the app's name, Krishi Voice, in Kannada letters. | |
| 2 | `tagline` | Ask about your farm by speaking. I take you to the right service. | ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ಮಾತಿನಲ್ಲಿ ಕೇಳಿ. ಸರಿಯಾದ ಸೇವೆಗೆ ನಾನು ಕರೆದೊಯ್ಯುತ್ತೇನೆ. |  | |
| 3 | `mic_idle` | Press and speak | ಒತ್ತಿ ಮಾತನಾಡಿ |  | |
| 4 | `mic_listening` | Listening. Press to stop | ಕೇಳುತ್ತಿದ್ದೇನೆ. ನಿಲ್ಲಿಸಲು ಒತ್ತಿ | Look closely. It is on screen while the farmer speaks. | |
| 5 | `mic_thinking` | One moment | ಒಂದು ಕ್ಷಣ |  | |
| 6 | `mic_missing` | This browser cannot listen. Use the box below with a voice keyboard such as Wispr Flow, or open this page in Chrome. | ಈ ಬ್ರೌಸರ್‌ಗೆ ಕೇಳಲು ಆಗುವುದಿಲ್ಲ. ಕೆಳಗಿನ ಬಾಕ್ಸ್‌ನಲ್ಲಿ ವಿಸ್ಪರ್ ಫ್ಲೋ ತರಹದ ಧ್ವನಿ ಕೀಬೋರ್ಡ್ ಬಳಸಿ, ಅಥವಾ ಈ ಪುಟವನ್ನು ಕ್ರೋಮ್‌ನಲ್ಲಿ ತೆರೆಯಿರಿ. |  | |
| 7 | `mic_blocked` | The microphone is blocked. Allow it in the browser, or use the box below. | ಮೈಕ್ರೊಫೋನ್ ತಡೆಯಲಾಗಿದೆ. ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಅನುಮತಿ ನೀಡಿ, ಅಥವಾ ಕೆಳಗಿನ ಬಾಕ್ಸ್ ಬಳಸಿ. |  | |
| 8 | `mic_network` | Listening needs the internet and I cannot reach it. Use the box below. | ಕೇಳಲು ಇಂಟರ್ನೆಟ್ ಬೇಕು, ಅದು ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ಕೆಳಗಿನ ಬಾಕ್ಸ್ ಬಳಸಿ. |  | |
| 9 | `box_label` | What I heard. You can also type or dictate here. | ನನಗೆ ಕೇಳಿಸಿದ್ದು. ಇಲ್ಲಿ ಟೈಪ್ ಮಾಡಬಹುದು ಅಥವಾ ಧ್ವನಿಯಿಂದ ಬರೆಯಬಹುದು. | Changed on 29 Nov. Was “ನಾನು ಕೇಳಿದ್ದು”, which can also mean “what I asked”. ನನಗೆ ಕೇಳಿಸಿದ್ದು is “what I heard”, and matches ನನಗೆ ಕೇಳಿಸಲಿಲ್ಲ in the line for silence. | |
| 10 | `send` | Ask | ಕೇಳಿ |  | |
| 11 | `you_said` | You said | ನೀವು ಹೇಳಿದ್ದು |  | |
| 12 | `play_again` | Play again | ಮತ್ತೆ ಕೇಳಿಸಿ | Changed on 29 Nov. Was “ಮತ್ತೆ ಕೇಳಿ”, which can also mean “ask again”, and the Ask button beside the box is ಕೇಳಿ. ಕೇಳಿಸಿ is “let me hear it”. | |
| 13 | `start_over` | Start over | ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ |  | |
| 14 | `call_helpline` | Call the farmer helpline | ರೈತ ಸಹಾಯವಾಣಿಗೆ ಕರೆ ಮಾಡಿ |  | |
| 15 | `no_own_voice` | This device has no voice for this language, so the answer is read in English. | ಈ ಸಾಧನದಲ್ಲಿ ಕನ್ನಡ ಧ್ವನಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಉತ್ತರವನ್ನು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಓದಲಾಗುತ್ತದೆ. | Shown when the device has no Kannada voice. | |
| 16 | `no_voice` | This device cannot read answers aloud. Please read the answer on the screen. | ಈ ಸಾಧನಕ್ಕೆ ಉತ್ತರವನ್ನು ಗಟ್ಟಿಯಾಗಿ ಓದಲು ಆಗುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಪರದೆಯ ಮೇಲಿನ ಉತ್ತರ ಓದಿ. |  | |
| 17 | `server_down` | I cannot reach the app right now. Please try again. | ಈಗ ಆ್ಯಪ್ ಸಿಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. |  | |
| 18 | `test_log` | Test log | ಪರೀಕ್ಷಾ ದಾಖಲೆ |  | |
| 19 | `how_decided` | How it decided | ಹೇಗೆ ನಿರ್ಧರಿಸಿತು? | New on 29 Nov. The label of the link that opens judge mode. | |
| 20 | `remembered` | I remember | ನನಗೆ ನೆನಪಿದೆ | New on 29 Nov. Shown as, for example, “ನನಗೆ ನೆನಪಿದೆ: ತುಮಕೂರು, ರಾಗಿ”. | |
| 21 | `can_ask` | You can ask about | ಇವುಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು | New on 29 Nov. Shown on the greeting, followed by the six service names. | |
| 22 | `prototype_note` | Prototype. The Kannada, Hindi and Tamil text has not yet been checked by speakers of those languages. | ಇದು ಮಾದರಿ. ಕನ್ನಡ ಪಠ್ಯವನ್ನು ಕನ್ನಡ ಬಲ್ಲವರು ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ. | Shorten to “ಇದು ಮಾದರಿ.” once this review is done. | |

## Names

| Kind | English | Kannada | Other forms the app also accepts | Reviewer: OK, or the correction |
|---|---|---|---|---|
| Service | Weather and rain | ಹವಾಮಾನ ಮತ್ತು ಮಳೆ | | |
| Service | Pest and disease advisory | ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ | | |
| Service | Mandi price | ಮಾರುಕಟ್ಟೆ ಬೆಲೆ | | |
| Service | Crop insurance | ಬೆಳೆ ವಿಮೆ | | |
| Service | PM-KISAN payments | ಪಿಎಂ ಕಿಸಾನ್ ಹಣ | | |
| Service | Farmer helpline | ರೈತ ಸಹಾಯವಾಣಿ | | |
| District | Tumakuru | ತುಮಕೂರು | ತುಮ್ಕೂರ, tumkur, tumakuru | |
| District | Kolar | ಕೋಲಾರ | kolar, kolara | |
| District | Mandya | ಮಂಡ್ಯ | mandya | |
| District | Mysuru | ಮೈಸೂರು | mysore, mysuru | |
| District | Bengaluru Urban | ಬೆಂಗಳೂರು ನಗರ | ಬೆಂಗ್ಳೂರ, bangalore, bengaluru | |
| District | Hassan | ಹಾಸನ | hassan | |
| District | Belagavi | ಬೆಳಗಾವಿ | ಬೆಳಗಾಂ, ಬೆಳಗಾಮ, belgaum, belagavi | |
| District | Dharwad | ಧಾರವಾಡ | dharwad, dharwar | |
| District | Ballari | ಬಳ್ಳಾರಿ | bellary, ballari | |
| District | Kalaburagi | ಕಲಬುರಗಿ | ಕಲಬುರ್ಗ, ಗುಲ್ಬರ್ಗ, ಗುಲಬರ್ಗ, gulbarga, kalaburagi | |
| District | Shivamogga | ಶಿವಮೊಗ್ಗ | ಶಿಮೊಗ್ಗ, shimoga, shivamogga | |
| District | Davanagere | ದಾವಣಗೆರೆ | davangere, davanagere | |
| District | Bagalkote | ಬಾಗಲಕೋಟೆ | ಬಾಗಲ್ಕೋಟ, bagalkote, bagalkot | |
| District | Bengaluru North | ಬೆಂಗಳೂರು ಉತ್ತರ | ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ, ಬೆಂಗಳೂರು ಗ್ರಾಮೀಣ, ದೊಡ್ಡಬಳ್ಳಾಪುರ, bengaluru north, bangalore north, bengaluru rural, bangalore rural, doddaballapura, doddaballapur | |
| District | Bengaluru South | ಬೆಂಗಳೂರು ದಕ್ಷಿಣ | ರಾಮನಗರ, bengaluru south, bangalore south, ramanagara, ramanagar, ramanagaram | |
| District | Bidar | ಬೀದರ್ | bidar | |
| District | Chamarajanagara | ಚಾಮರಾಜನಗರ | chamarajanagara, chamarajanagar, chamrajnagar, chamarajnagar | |
| District | Chikkaballapura | ಚಿಕ್ಕಬಳ್ಳಾಪುರ | chikkaballapura, chikkaballapur, chikballapur, chickballapur | |
| District | Chikkamagaluru | ಚಿಕ್ಕಮಗಳೂರು | chikkamagaluru, chikkamagalur, chikmagalur, chickmagalur | |
| District | Chitradurga | ಚಿತ್ರದುರ್ಗ | chitradurga | |
| District | Dakshina Kannada | ದಕ್ಷಿಣ ಕನ್ನಡ | ಮಂಗಳೂರ, dakshina kannada, south canara, south kanara, mangaluru, mangalore | |
| District | Gadag | ಗದಗ | gadag | |
| District | Haveri | ಹಾವೇರಿ | haveri | |
| District | Kodagu | ಕೊಡಗು | ಮಡಿಕೇರಿ, kodagu, coorg, madikeri | |
| District | Koppal | ಕೊಪ್ಪಳ | koppal, koppala | |
| District | Raichur | ರಾಯಚೂರು | raichur, raichuru, raichoor | |
| District | Udupi | ಉಡುಪಿ | udupi, udipi | |
| District | Uttara Kannada | ಉತ್ತರ ಕನ್ನಡ | ಕಾರವಾರ, uttara kannada, north canara, north kanara, karwar | |
| District | Vijayapura | ವಿಜಯಪುರ | ಬಿಜಾಪುರ, ವಿಜಾಪುರ, vijayapura, vijayapur, bijapur | |
| District | Vijayanagara | ವಿಜಯನಗರ | ಹೊಸಪೇಟ, vijayanagara, vijayanagar, hosapete, hospet | |
| District | Yadgir | ಯಾದಗಿರಿ | ಯಾದಗೀರ, yadgir, yadgiri, yadagiri | |
| Crop | ragi | ರಾಗಿ | ragi, finger millet, mandua, madua, nachni | |
| Crop | paddy | ಭತ್ತ | paddy, rice, dhan, dhaan, chawal, chaval | |
| Crop | tomato | ಟೊಮೆಟೊ | ಟೊಮೆಟ, ಟೊಮ್ಯಾಟ, ಟೊಮೇಟ, ಟೊಮಾಟ, ಟಮೋಟ, ಟಮಾಟ, ಟಮೆಟ, ಟಮ್ಯಾಟ, tomato, tomatoes, tamatar, tamaatar | |
| Crop | maize | ಮೆಕ್ಕೆಜೋಳ | ಮೆಕ್ಕೆ ಜೋಳ, ಮುಸುಕಿನ ಜೋಳ, ಮುಸುಕಿನಜೋಳ, ಗೋವಿನ ಜೋಳ, ಗೋವಿನಜೋಳ, maize, corn, makka, makki, makai, bhutta | |
| Crop | cotton | ಹತ್ತಿ | cotton, kapas, kapaas | |
| Crop | groundnut | ಶೇಂಗಾ | ಶೇಂಗ, ಕಡಲೆಕಾಯಿ, ಕಡ್ಲೆಕಾಯಿ, ನೆಲಗಡಲೆ, groundnut, peanut, mungfali, moongfali, moongphali, mungphali | |
| Crop | sugarcane | ಕಬ್ಬು | ಕಬ್ಬಿನ, ಕಬ್ಬಿಗೆ, ಕಬ್ಬನ್ನು, sugarcane, ganna, ganne | |
| Crop | arecanut | ಅಡಿಕೆ | ಅಡಕೆ, arecanut, areca, supari | |
| Crop | onion | ಈರುಳ್ಳಿ | ಉಳ್ಳಾಗಡ್ಡಿ, ನೀರುಳ್ಳಿ, onion, onions, pyaz, pyaaz, pyaj, pyaaj, kanda | |

District and crop forms are stems: ತುಮಕೂರ also matches ತುಮಕೂರಿನಲ್ಲಿ. A name with a silent ending, such as
ಕೋಲಾರ್, is accepted too.

## Words the app listens for

The app has no language model. It chooses a service by finding these words in the sentence. A strong word
counts 2 and a weak word counts 1. If a word farmers in your district use is missing, write it in the last column.

A Kannada word in the list also matches at the start of a longer form, so ಮಳೆ covers ಮಳೆಯ and ಮಳೆಗೆ.

| Service | Kannada words (weight) | Words in Latin letters | Missing words to add |
|---|---|---|---|
| Weather and rain | ಮಳೆ (2), ಹವಾಮಾನ (2), ಮುನ್ಸೂಚನೆ (2), ವೆದರ್ (2) | rain, rains, raining, rainfall, weather, forecast, monsoon, barish, baarish, mausam, male, havamana, mazhai, barsaat, barsat, barsega, barsegi | |
| Pest and disease advisory | ಕೀಟ (2), ರೋಗ (2), ಹುಳ (2), ಸಿಂಪಡ (2), ಔಷಧ (2), ಮದ್ದು (2), ಸ್ಪ್ರೇ (2), ಫಂಗಸ್ (2), ಹಳದಿ (1), ಎಲೆ (1), ಚುಕ್ಕೆ (1), ಒಣಗ (1), ಹಾನಿ (1), ಹಾಳ (1) | pest, pests, insect, insects, worm, worms, armyworm, disease, fungus, spray, pesticide, yellow, yellowing, leaves, leaf, spots, patches, eating, wilting, damage, damaged, keeta, roga, hula, hulu, keeda, poochi, keede, keedon, kida, kide, keet, keetnashak, rog, bimari, beemari, sundi, dawa, dawai, davai, chhidkav, chidkav, peela, peele, peeli, pila, pili, patte, pattiyan, patton, dhabba, dhabbe, sookh, sookha, sookhi, murjha, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| Mandi price | ಬೆಲೆ (2), ದರ (2), ಮಾರುಕಟ್ಟೆ (2), ಮಂಡಿ (2), ರೇಟ್ (2), ರೇಟು (2), ಮಾರ್ಕೆಟ್ (2), ಮಾರ (1) | price, prices, rate, rates, mandi, market, sell, selling, cost, costs, bele, dara, bhav, bhaav, daam, keemat, vilai, kimat, bazaar, bazar, bechna, bechne, bechni, bechun, bech, bikri | |
| Crop insurance | ವಿಮೆ (2), ಇನ್ಶೂರೆನ್ಸ್ (2), ಇನ್ಸೂರೆನ್ಸ್ (2), ಇನ್ಶುರೆನ್ಸ್ (2), ಕ್ಲೈಮ್ (1), ಕ್ಲೇಮ್ (1), ಪರಿಹಾರ (1), ಹಾನಿ (1), ಹಾಳ (1), ನಷ್ಟ (1) | insurance, insured, pmfby, bima, beema, vime, kaapeedu, claim, compensation, damage, damaged, loss, muavza, muawza, muaavza, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| PM-KISAN payments | ಪಿಎಂ ಕಿಸಾನ್ (2), ಕಿಸಾನ್ ಸಮ್ಮಾನ್ (2), ಕಂತು (2), pm ಕಿಸಾನ್ (2) | pmkisan, pm kisan, pm-kisan, kisan samman, installment, instalment, kantu, kist, kisht, samman nidhi | |
| Farmer helpline | ಸಹಾಯವಾಣಿ (2) | helpline, call centre, call center | |

| Meaning | Words | Missing words to add |
|---|---|---|
| Yes | yes, yeah, yep, right, correct, ok, okay, haudu, howdu, houdu, sari, haan, sahi, theek, aama, aamam, seri, ಹೌದು, ಹೌದ್ರಿ, ಹೌದಪ್ಪ, ಹೂಂ, ಸರಿ, ಆಯ್ತು | |
| No | no, nope, wrong, illa, alla, tappu, nahi, nahin, galat, illai, vendam, ಇಲ್ಲ, ಇಲ್ರಿ, ಅಲ್ಲ, ತಪ್ಪು, ಬೇಡ | |
| A negated yes, taken as no | not, isn t, wasn t, sahi nahi, theek nahi, sari illa, sari illai, ಸರಿಯಿಲ್ಲ, ಸರಿಯಲ್ಲ, ಸರಿಯಾಗಿಲ್ಲ, ಸರಿ ಇಲ್ಲ, ಸರಿ ಅಲ್ಲ | |
| Tomorrow | tomorrow, naale, naalai, kal, ನಾಳೆ | |
| A follow-up | tomorrow, next week, and in, what about, also, kal, ನಾಳೆ, ಮತ್ತೆ, ಹಾಗಾದರೆ | |
| A later day (carried to a forecast, never to a price) | tomorrow, naale, naalai, kal, ನಾಳೆ, next week, ಮುಂದಿನ ವಾರ | |
| Small joining words. A follow-up may hold these beside a place, a crop or a day. They must say nothing on their own: please strike out any that could be the main word of a question | and, in, at, for, of, the, a, an, then, now, too, please, district, or, on, how, what, about, is, it, be, will, same, as, there, that, today, much, my, ok, okay, so, aur, mein, me, ka, ke, ki, bhi, kya, kaisa, kaisi, hai, aaj, kitna, kitne, kitni, mattu, alli, jille, zila, jila, hege, hegide, eshtu, yeshtu, ivattu, enu, yenu, eppadi, evvalavu, evlo, enna, innaikku, ಮತ್ತು, ಹಾಗೂ, ಅಲ್ಲಿ, ಕೂಡ, ಈಗ, ದಯವಿಟ್ಟು, ಬಗ್ಗೆ, ಏನು, ಹೇಗೆ, ಹೇಗಿದೆ, ಹೇಗಿರುತ್ತದೆ, ಹೇಗಿರುತ್ತೆ, ಇಂದು, ಇವತ್ತು, ಅದೇ, ಎಷ್ಟು, ಇದೆ, ನನ್ನ, ಸಹ, ಜಿಲ್ಲೆ | |
| How much. Beside a crop, with nothing else, it is a weak hint of a price question | how much, kitna, kitne, kitni, eshtu, yeshtu, evvalavu, evlo, ಎಷ್ಟು | |
| Asks for a chemical or a dose (always refused) | dose, dosage, how much to spray, which pesticide, which medicine, ml per, kaun si dawa, kaunsi dawa, kaun si dawai, kaunsi dawai, kaun sa keetnashak, kaunsa keetnashak, kitni dawa, kitni dawai, kitna chhidkav, khurak, khuraak, ಯಾವ ಔಷಧ, ಎಷ್ಟು ಸಿಂಪಡ, ಯಾವ ಮದ್ದು, ಯಾವ ಕೀಟನಾಶಕ, ಡೋಸ್ | |
| A plain word for an amount (brings the refusal inside a pest question; chooses nothing on its own) | ಪ್ರಮಾಣ, matra, maatra | |

Words that only look like a keyword are set aside before matching: ಹತ್ತಿರ, ಹತ್ತಿದ, ಹತ್ತಿತು, ಹತ್ತಿಸ, ಹತ್ತಿಕೊ is not ಹತ್ತಿ; ಹುಳಿ is not ಹುಳ; ಇಲ್ಲಿ is not ಇಲ್ಲ; ಅಲ್ಲಿ is not ಅಲ್ಲ; ಬೇಡಿಕೆ is not ಬೇಡ; ಉಡುಪಿನ is not ಉಡುಪಿ; ಕೊಡಗಳ is not ಕೊಡಗ.

## Test sentences

The sentences judge mode offers, and the five of the listening check. Would a farmer say it this way?

| # | English | Kannada | Reviewer: OK, or how a farmer would say it |
|---|---|---|---|
| 1 | Will it rain in Tumakuru this week? | ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ? | |
| 2 | And tomorrow? | ನಾಳೆ? | |
| 3 | My ragi leaves are turning yellow | ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ | |
| 4 | When can I claim crop insurance? | ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು? | |
| 5 | My crop is damaged | ನನ್ನ ಬೆಳೆ ಹಾಳಾಗಿದೆ | |
| 6 | I want to sell my tomato | ನನ್ನ ಟೊಮೆಟೊ ಮಾರಬೇಕು | |
| 7 | What is the tomato price in Kolar today? | ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು? | |
| 8 | Which pesticide should I spray, and what dose? | ಯಾವ ಔಷಧ ಸಿಂಪಡಿಸಬೇಕು, ಎಷ್ಟು ಪ್ರಮಾಣ? | |
| 9 | I want a loan for a new tractor | ಹೊಸ ಟ್ರ್ಯಾಕ್ಟರ್ ಕೊಳ್ಳಲು ಸಾಲ ಬೇಕು | |
| 10 | Rain in Mandya or Mysuru | ಮಂಡ್ಯ ಅಥವಾ ಮೈಸೂರಿನಲ್ಲಿ ಮಳೆ | |
| 11 | There is armyworm on my maize | ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಹುಳು ಬಿದ್ದಿದೆ | |

## Limits of the Kannada in this prototype

- Standard written Kannada, with some loan words and short spoken forms. North Karnataka and coastal
  forms (for example ಮಳಿ for ಮಳೆ) are mostly not in the lists yet.
- Karnataka only: its 31 districts, and 9 crops.
- The spoken voice is whatever Kannada voice the device has. How it reads numbers and the helpline
  number has not been checked on a real device.

## Sign-off

| Reviewed by | Home district | Date | Lines corrected | Notes |
|---|---|---|---|---|
| | | | | |
