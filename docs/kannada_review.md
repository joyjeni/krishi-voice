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
| On 10 December 2026, 23 lines were reworded for a polite, positive tone, and 6 price lines were added to this sheet (marked below). A Kannada speaker has not read them yet | Actual result |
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
| 1 | `ask_problem` | Tell me your problem. Say it, or type it in the box. | ನಿಮ್ಮ ಸಮಸ್ಯೆ ಹೇಳಿ. ಮಾತನಾಡಿ, ಅಥವಾ ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ. |  | |
| 2 | `another_question` | Do you have another question? | ಇನ್ನೊಂದು ಪ್ರಶ್ನೆ ಇದೆಯೇ? |  | |
| 3 | `greeting` | Namaskara. | ನಮಸ್ಕಾರ. |  | |
| 4 | `is_it_service` | Is this about {a}? Say yes or no. | ಇದು {a} ಬಗ್ಗೆಯೇ? ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ. | Look closely. A service name is dropped in as it is. Read it with each of the six names, for example “ಇದು ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಬಗ್ಗೆಯೇ?”. | |
| 5 | `ask_crop` | Which crop? | ಯಾವ ಬೆಳೆ? |  | |
| 6 | `ask_district` | Which district are you in? Say the name with the word district. For example: Kolar district. | ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿ ಇದ್ದೀರಿ? ಹೆಸರಿನ ಜೊತೆ ಜಿಲ್ಲೆ ಎಂದು ಸೇರಿಸಿ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: ಕೋಲಾರ ಜಿಲ್ಲೆ. |  | |
| 7 | `which_district` | Did you say {a} or {b}? | ನೀವು ಹೇಳಿದ್ದು {a} ಅಥವಾ {b}? | Look closely. Is this how a person would ask “Did you say Mandya or Mysuru?” | |
| 8 | `which_service` | Is this about {a} or {b}? | ಇದು {a} ಬಗ್ಗೆಯೇ ಅಥವಾ {b} ಬಗ್ಗೆಯೇ? | Look closely, for the same reason: two service names are dropped in. | |
| 9 | `not_heard` | Please say it once more, from a quieter place if you can. | ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಸಾಧ್ಯವಾದರೆ ಶಾಂತವಾದ ಜಾಗದಿಂದ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 10 | `say_again_slowly` | Please say it again, slowly. | ದಯವಿಟ್ಟು ನಿಧಾನವಾಗಿ ಮತ್ತೆ ಹೇಳಿ. |  | |
| 11 | `use_buttons` | Here is an easy way: please tap one of these buttons, or call the farmer helpline on {number}. They will be glad to help. | ಒಂದು ಸುಲಭ ದಾರಿ: ದಯವಿಟ್ಟು ಇವುಗಳಲ್ಲಿ ಒಂದು ಬಟನ್ ಒತ್ತಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 12 | `other_language` | I work in Kannada, Hindi, Tamil and English for now. Please ask in one of them, or call the farmer helpline on {number}. | ಸದ್ಯಕ್ಕೆ ನಾನು ಕನ್ನಡ, ಹಿಂದಿ, ತಮಿಳು ಮತ್ತು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಮಾತ್ರ ಕೆಲಸ ಮಾಡುತ್ತೇನೆ. ದಯವಿಟ್ಟು ಅವುಗಳಲ್ಲಿ ಒಂದರಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. | Changed on 29 Nov: Hindi and Tamil were added to the languages it names. | |
| 13 | `not_sure` | For the right answer to this, please call the farmer helpline on {number}. They will be glad to help. | ಇದಕ್ಕೆ ಸರಿಯಾದ ಉತ್ತರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 14 | `cannot_answer_crop` | I share only checked answers. For this question about {crop}, please call the farmer helpline on {number}. They will be glad to help. | ನಾನು ಪರಿಶೀಲಿಸಿದ ಉತ್ತರಗಳನ್ನು ಮಾತ್ರ ಹೇಳುತ್ತೇನೆ. {crop} ಬಗ್ಗೆ ಇರುವ ಈ ಪ್ರಶ್ನೆಗೆ ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | New on 30 Nov. Said when a full question about a crop has no service that covers it, for example how to grow ragi. Look closely: it should say plainly that the app cannot answer, give the reason (no checked information), and not sound like a refusal to help.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 15 | `need_full_question` | Please tell me the full question, and I will find the right service for you. | ದಯವಿಟ್ಟು ಪೂರ್ತಿ ಪ್ರಶ್ನೆಯನ್ನು ಹೇಳಿ, ನಿಮಗೆ ಸರಿಯಾದ ಸೇವೆಯನ್ನು ನಾನು ಹುಡುಕುತ್ತೇನೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 16 | `check` | I understood this: {question}. Is that right? Say yes or no. | ನನಗೆ ಅರ್ಥವಾದದ್ದು: {question}. ಸರಿ ಇದ್ದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ತಪ್ಪಿದ್ದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ. |  | |
| 17 | `check_no` | Thank you for telling me. Please say your question again, with the name of the crop and the district. | ತಿಳಿಸಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಬೆಳೆ ಮತ್ತು ಜಿಲ್ಲೆಯ ಹೆಸರಿನೊಂದಿಗೆ ಮತ್ತೆ ಹೇಳಿ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 18 | `q_weather_week` | you want the rain forecast for {district} district for the coming days | ನಿಮಗೆ {district} ಜಿಲ್ಲೆಯ ಮುಂದಿನ ದಿನಗಳ ಮಳೆ ಮುನ್ಸೂಚನೆ ಬೇಕು |  | |
| 19 | `q_weather_tomorrow` | you want tomorrow's rain forecast for {district} district | ನಿಮಗೆ {district} ಜಿಲ್ಲೆಯ ನಾಳೆಯ ಮಳೆ ಮುನ್ಸೂಚನೆ ಬೇಕು |  | |
| 20 | `q_price` | you want the mandi price of {crop} in {district} district | ನಿಮಗೆ {district} ಜಿಲ್ಲೆಯಲ್ಲಿ {crop} ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಬೇಕು |  | |
| 21 | `q_pest_crop` | your {crop} crop has a pest or disease problem | ನಿಮ್ಮ {crop} ಬೆಳೆಗೆ ಕೀಟ ಅಥವಾ ರೋಗದ ಸಮಸ್ಯೆ ಇದೆ |  | |
| 22 | `q_pest` | your crop has a pest or disease problem | ನಿಮ್ಮ ಬೆಳೆಗೆ ಕೀಟ ಅಥವಾ ರೋಗದ ಸಮಸ್ಯೆ ಇದೆ |  | |
| 23 | `q_insurance` | your question is about crop insurance | ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಬೆಳೆ ವಿಮೆ ಬಗ್ಗೆ ಇದೆ |  | |
| 24 | `q_pmkisan` | your question is about PM-KISAN payments | ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಪಿಎಂ ಕಿಸಾನ್ ಹಣದ ಬಗ್ಗೆ ಇದೆ |  | |
| 25 | `q_helpline` | you want the farmer helpline number | ನಿಮಗೆ ರೈತ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆ ಬೇಕು |  | |
| 26 | `cannot_answer_topic` | I share only checked answers. For questions about {topic}, please call the farmer helpline on {number}. They will be glad to help. | ನಾನು ಪರಿಶೀಲಿಸಿದ ಉತ್ತರಗಳನ್ನು ಮಾತ್ರ ಹೇಳುತ್ತೇನೆ. {topic} ಬಗ್ಗೆ ಇರುವ ಪ್ರಶ್ನೆಗಳಿಗೆ ದಯವಿಟ್ಟು ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 27 | `crop_not_known` | Please tell me the name of the crop once more. For example: {names}. | ದಯವಿಟ್ಟು ಬೆಳೆಯ ಹೆಸರನ್ನು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: {names}. | Changed on 29 Nov. Was “ಬೆಳೆಯ ಹೆಸರು ನನಗೆ ಸಿಗಲಿಲ್ಲ”. ಸಿಗಲಿಲ್ಲ reads as “I did not get it”; ಗೊತ್ತಾಗಲಿಲ್ಲ is “I could not make it out”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 28 | `district_not_known` | Please tell me the district once more, or tap it in the list. | ದಯವಿಟ್ಟು ಜಿಲ್ಲೆಯ ಹೆಸರನ್ನು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಅಥವಾ ಪಟ್ಟಿಯಲ್ಲಿ ಅದನ್ನು ಒತ್ತಿ. | Changed on 30 Nov. The app used to read out the districts it knows. With 31 districts that is too long to say, so it now asks again and offers them as buttons. ಗೊತ್ತಾಗಲಿಲ್ಲ as in the line above.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 29 | `weather_week` | {district}, next {days} days: rain is forecast on {rain_days} of them, about {mm} millimetres in total. The wettest day is {wet_day}. | {district}: ಮುಂದಿನ {days} ದಿನಗಳಲ್ಲಿ {rain_days} ದಿನ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ, ಒಟ್ಟು ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್. ಹೆಚ್ಚು ಮಳೆ {wet_day} ರಂದು. | Look closely. The longest spoken line. Read it aloud with numbers in it. | |
| 30 | `weather_dry` | {district}: no rain is forecast in the next {days} days. | {district}: ಮುಂದಿನ {days} ದಿನಗಳಲ್ಲಿ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇಲ್ಲ. |  | |
| 31 | `weather_tomorrow` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. Chance of rain: {chance} percent. | {district}, ನಾಳೆ, {date}: ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ. ಮಳೆಯ ಸಾಧ್ಯತೆ: ಶೇಕಡಾ {chance}. |  | |
| 32 | `weather_unavailable` | The weather forecast is not available just now. Please ask again in a little while. | ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಕೇಳಿ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 33 | `weather_tomorrow_no_chance` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. | {district}, ನಾಳೆ, {date}: ಸುಮಾರು {mm} ಮಿಲಿಮೀಟರ್ ಮಳೆಯ ಮುನ್ಸೂಚನೆ ಇದೆ. |  | |
| 34 | `weather_source` | Open-Meteo forecast | ಓಪನ್-ಮೀಟಿಯೊ ಮುನ್ಸೂಚನೆ | Look closely. Is this how Open-Meteo should be written in Kannada? | |
| 35 | `pest_advice` | This is a pest or disease question. Please do not spray anything yet. Show a plant to your Raitha Samparka Kendra or agriculture office today. They will tell you the right medicine and dose. | ಇದು ಕೀಟ ಅಥವಾ ರೋಗದ ಪ್ರಶ್ನೆ. ದಯವಿಟ್ಟು ಈಗ ಏನನ್ನೂ ಸಿಂಪಡಿಸಬೇಡಿ. ಇಂದೇ ಒಂದು ಗಿಡವನ್ನು ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ ಅಥವಾ ಕೃಷಿ ಕಚೇರಿಯಲ್ಲಿ ತೋರಿಸಿ. ಸರಿಯಾದ ಔಷಧಿ ಮತ್ತು ಪ್ರಮಾಣವನ್ನು ಅವರು ಹೇಳುತ್ತಾರೆ. | Changed on 29 Nov. Was “…ಕೃಷಿ ಕಚೇರಿಗೆ ತೋರಿಸಿ”; now “…ಕೃಷಿ ಕಚೇರಿಯಲ್ಲಿ ತೋರಿಸಿ” (show it at the office).. Reworded on 10 December 2026 for a polite, positive tone |  |
| 36 | `pest_no_dose` | For your safety, please take the medicine name and dose only from them. | ನಿಮ್ಮ ಸುರಕ್ಷತೆಗಾಗಿ, ದಯವಿಟ್ಟು ಔಷಧಿಯ ಹೆಸರು ಮತ್ತು ಪ್ರಮಾಣವನ್ನು ಅವರಿಂದ ಮಾತ್ರ ಪಡೆಯಿರಿ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 37 | `pest_source` | fixed safety advice in this app, not a diagnosis | ಈ ಆ್ಯಪ್‌ನಲ್ಲಿರುವ ಸ್ಥಿರ ಸುರಕ್ಷತಾ ಸಲಹೆ, ಇದು ರೋಗನಿರ್ಣಯ ಅಲ್ಲ | Look closely. Would a farmer understand ಸ್ಥಿರ ಸುರಕ್ಷತಾ ಸಲಹೆ and ರೋಗನಿರ್ಣಯ? | |
| 38 | `insurance_context` | Your last question was about crop damage, so I take this as a claim for that damage. | ನಿಮ್ಮ ಹಿಂದಿನ ಪ್ರಶ್ನೆ ಬೆಳೆ ಹಾನಿಯ ಬಗ್ಗೆ ಇತ್ತು, ಹಾಗಾಗಿ ಇದನ್ನು ಆ ಹಾನಿಯ ಕ್ಲೈಮ್ ಎಂದು ತೆಗೆದುಕೊಳ್ಳುತ್ತೇನೆ. |  | |
| 39 | `insurance_advice` | Crop insurance claims go through your bank or agriculture office. Please report the loss to them as soon as you can, and they will help you with the claim. | ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಥವಾ ಕೃಷಿ ಕಚೇರಿಯ ಮೂಲಕ ಆಗುತ್ತದೆ. ದಯವಿಟ್ಟು ನಷ್ಟವನ್ನು ಆದಷ್ಟು ಬೇಗ ಅವರಿಗೆ ತಿಳಿಸಿ, ಕ್ಲೈಮ್ ಮಾಡಲು ಅವರು ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 40 | `pmkisan_advice` | You can check your PM-KISAN payment status on the PM-KISAN portal with your registered mobile number, or ask at your Raitha Samparka Kendra. They will be glad to help. | ನಿಮ್ಮ ಪಿಎಂ ಕಿಸಾನ್ ಹಣದ ಸ್ಥಿತಿಯನ್ನು ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯಿಂದ ಪಿಎಂ ಕಿಸಾನ್ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನೋಡಬಹುದು, ಅಥವಾ ನಿಮ್ಮ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರದಲ್ಲಿ ಕೇಳಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 41 | `directory_source` | service directory in this app, not live data | ಈ ಆ್ಯಪ್‌ನಲ್ಲಿರುವ ಸೇವಾ ಪಟ್ಟಿ, ಇದು ಲೈವ್ ಮಾಹಿತಿ ಅಲ್ಲ | Look closely. Would a farmer understand ಸೇವಾ ಪಟ್ಟಿ and ಲೈವ್ ಮಾಹಿತಿ? | |
| 42 | `helpline_advice` | The Kisan Call Centre is a free helpline for farmers. The number is {number}. | ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ ರೈತರಿಗಾಗಿ ಇರುವ ಉಚಿತ ಸಹಾಯವಾಣಿ. ಸಂಖ್ಯೆ {number}. |  | |
| 43 | `price_found` | {crop} in {market} market: {price} rupees per quintal, reported on {date}. | {market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop}: ಕ್ವಿಂಟಾಲ್‌ಗೆ {price} ರೂಪಾಯಿ, ವರದಿಯಾದ ದಿನಾಂಕ {date}. | Look closely. ಕ್ವಿಂಟಾಲ್‌ಗೆ: is this the word used at the mandi? | |
| 44 | `price_old` | The latest {crop} price for {market} market is {price} rupees per quintal, from {date}. | {market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop} ಗೆ ಇತ್ತೀಚಿನ ಬೆಲೆ ಕ್ವಿಂಟಾಲ್‌ಗೆ {price} ರೂಪಾಯಿ, ದಿನಾಂಕ {date}. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 45 | `price_none` | There is no price report for this crop and market yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | ಈ ಬೆಳೆ ಮತ್ತು ಮಾರುಕಟ್ಟೆಗೆ ಬೆಲೆಯ ವರದಿ ಇನ್ನೂ ಬಂದಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 46 | `price_no_file` | Prices are not loaded in this prototype yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | ಈ ಮಾದರಿಯಲ್ಲಿ ಬೆಲೆಗಳನ್ನು ಇನ್ನೂ ಸೇರಿಸಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | Look closely. ಮಾದರಿ for “prototype” and ಕಡತ for “file”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 47 | `mandi_one` | {crop} at {market} in {district} district on {date}: the usual price was {modal} rupees a quintal. Lowest {low}, highest {high}. | {date} ರಂದು {district} ಜಿಲ್ಲೆಯ {market} ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ {crop}: ಸಾಮಾನ್ಯ ಬೆಲೆ ಕ್ವಿಂಟಾಲ್‌ಗೆ {modal} ರೂಪಾಯಿ. ಕನಿಷ್ಠ {low}, ಗರಿಷ್ಠ {high}. |  | |
| 48 | `mandi_many` | {count} price reports for {crop} in {district} district on {date}. The usual price ran from {from_price} rupees a quintal at {from_market} to {to_price} rupees at {to_market}. Prices differ by variety and market. The list is on the screen. | {date} ರಂದು {district} ಜಿಲ್ಲೆಯಲ್ಲಿ {crop} ಗೆ {count} ಬೆಲೆ ವರದಿಗಳಿವೆ. ಸಾಮಾನ್ಯ ಬೆಲೆ {from_market} ನಲ್ಲಿ ಕ್ವಿಂಟಾಲ್‌ಗೆ {from_price} ರೂಪಾಯಿಯಿಂದ {to_market} ನಲ್ಲಿ {to_price} ರೂಪಾಯಿವರೆಗೆ ಇತ್ತು. ತಳಿ ಮತ್ತು ಮಾರುಕಟ್ಟೆಗೆ ತಕ್ಕಂತೆ ಬೆಲೆ ಬೇರೆ ಬೇರೆ. ಪಟ್ಟಿ ಪರದೆಯ ಮೇಲಿದೆ. |  | |
| 49 | `mandi_yesterday` | This is yesterday's price. | ಇದು ನಿನ್ನೆಯ ಬೆಲೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 50 | `mandi_days_old` | This price was reported {days} days ago. | ಈ ಬೆಲೆ {days} ದಿನಗಳ ಹಿಂದೆ ವರದಿಯಾಗಿದೆ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 51 | `mandi_source` | AGMARKNET through data.gov.in, prices reported for {date} | ಅಗ್‌ಮಾರ್ಕ್‌ನೆಟ್ (data.gov.in ಮೂಲಕ), {date} ರ ಬೆಲೆ ವರದಿ |  | |
| 52 | `price_source` | price file supplied by the app owner, row dated {date} | ಆ್ಯಪ್ ಮಾಲೀಕರು ನೀಡಿದ ಬೆಲೆ ಕಡತ, ದಿನಾಂಕ {date} |  | |
| 53 | `source_line` | Source: {source}, {time} | ಮೂಲ: {source}, {time} |  | |
| 54 | `source_spoken` | Source: {source}. | ಮೂಲ: {source}. |  | |
| 55 | `no_source` | no checked source for this yet | ಇದಕ್ಕೆ ಪರಿಶೀಲಿಸಿದ ಮೂಲ ಇನ್ನೂ ಇಲ್ಲ | Reworded on 10 December 2026 for a polite, positive tone |  |
| 56 | `sell_name` | Selling nearby | ಹತ್ತಿರದಲ್ಲಿ ಮಾರಾಟ |  | |
| 57 | `sell_price_kg` | {n} rupees a kilo | ಕೆಜಿಗೆ {n} ರೂಪಾಯಿ |  | |
| 58 | `sell_price_dozen` | {n} rupees a dozen | ಡಜನ್‌ಗೆ {n} ರೂಪಾಯಿ |  | |
| 59 | `sell_price_each` | {n} rupees each | ಒಂದಕ್ಕೆ {n} ರೂಪಾಯಿ |  | |
| 60 | `sell_price_plain` | {n} rupees | {n} ರೂಪಾಯಿ |  | |
| 61 | `amount_kg` | {n} kg | {n} ಕೆಜಿ |  | |
| 62 | `amount_dozen` | {n} dozen | {n} ಡಜನ್ |  | |
| 63 | `sell_with_stock` | {price}, {amount} in all | {price}, ಒಟ್ಟು {amount} |  | |
| 64 | `sell_price_none` | without a price | ಬೆಲೆ ಇಲ್ಲದೆ |  | |
| 65 | `sell_check` | I understood this: you are selling {item}, {price}. Shall I show this to buyers nearby, with the place where you are now, until {time}? Say yes or no. | ನನಗೆ ಅರ್ಥವಾದದ್ದು: ನೀವು {item} ಮಾರುತ್ತಿದ್ದೀರಿ, {price}. ಇದನ್ನು, ನೀವು ಈಗ ಇರುವ ಜಾಗದ ಜೊತೆ, ಹತ್ತಿರದ ಖರೀದಿದಾರರಿಗೆ {time} ವರೆಗೆ ತೋರಿಸಲೇ? ತೋರಿಸಬೇಕಾದರೆ ಹೌದು ಸರಿ ಎನ್ನಿ. ಬೇಡವಾದರೆ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ. |  | |
| 66 | `sell_yes_or_no` | Please say yes or no. | ದಯವಿಟ್ಟು ಹೌದು ಸರಿ ಅಥವಾ ಇಲ್ಲ ತಪ್ಪು ಎನ್ನಿ. |  | |
| 67 | `sell_no_place` | To show you to buyers nearby, the app needs your location. Please allow location on this phone, then say yes again. | ಹತ್ತಿರದ ಖರೀದಿದಾರರಿಗೆ ನಿಮ್ಮನ್ನು ತೋರಿಸಲು ನಿಮ್ಮ ಲೊಕೇಶನ್ ಬೇಕು. ದಯವಿಟ್ಟು ಈ ಫೋನ್‌ನಲ್ಲಿ ಲೊಕೇಶನ್‌ಗೆ ಅನುಮತಿ ಕೊಡಿ, ನಂತರ ಮತ್ತೆ ಹೌದು ಸರಿ ಎನ್ನಿ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 68 | `sell_listed` | Done. Buyers within {km} km can now see this: {item}, {price}, at the place where you are, until {time}. | ಆಯಿತು. {km} ಕಿ.ಮೀ ಒಳಗಿನ ಖರೀದಿದಾರರು ಈಗ ಇದನ್ನು ನೋಡಬಹುದು: {item}, {price}, ನೀವು ಇರುವ ಜಾಗ, {time} ವರೆಗೆ. |  | |
| 69 | `sell_after` | To change it, say it again. To stop, press Stop showing me. | ಬದಲಾಯಿಸಲು ಮತ್ತೆ ಹೇಳಿ. ನಿಲ್ಲಿಸಲು ನನ್ನನ್ನು ತೋರಿಸಬೇಡಿ ಒತ್ತಿ. |  | |
| 70 | `sell_stop` | Stop showing me | ನನ್ನನ್ನು ತೋರಿಸಬೇಡಿ |  | |
| 71 | `sell_stopped` | You are no longer shown to buyers. | ನಿಮ್ಮನ್ನು ಇನ್ನು ಖರೀದಿದಾರರಿಗೆ ತೋರಿಸುವುದಿಲ್ಲ. |  | |
| 72 | `sell_nothing_to_stop` | Nothing of yours is being shown to buyers. | ನಿಮ್ಮದು ಯಾವುದನ್ನೂ ಖರೀದಿದಾರರಿಗೆ ತೋರಿಸುತ್ತಿಲ್ಲ. |  | |
| 73 | `sell_dropped` | All right. Nothing was shown to anyone. Say it again when you are ready. | ಸರಿ. ಯಾರಿಗೂ ಏನೂ ತೋರಿಸಿಲ್ಲ. ಸಿದ್ಧವಾದಾಗ ಮತ್ತೆ ಹೇಳಿ. |  | |
| 74 | `sell_what` | Please tell me what you are selling, in one sentence. For example: I am selling pineapple, 40 rupees each. | ದಯವಿಟ್ಟು ನೀವು ಏನು ಮಾರುತ್ತಿದ್ದೀರಿ ಎಂದು ಒಂದೇ ವಾಕ್ಯದಲ್ಲಿ ಹೇಳಿ. ಉದಾಹರಣೆಗೆ: ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 75 | `sell_one_item` | One at a time, please. Say one item and its price. | ದಯವಿಟ್ಟು ಒಂದೊಂದಾಗಿ ಹೇಳಿ. ಒಂದು ವಸ್ತು ಮತ್ತು ಅದರ ಬೆಲೆ ಹೇಳಿ. |  | |
| 76 | `sell_source` | your own words, said back to you and confirmed by you. The app has not checked the produce or the price | ನಿಮ್ಮದೇ ಮಾತು, ನಿಮಗೆ ಮತ್ತೆ ಹೇಳಿ ನೀವು ಒಪ್ಪಿದ್ದು. ಆ್ಯಪ್ ಉತ್ಪನ್ನ ಅಥವಾ ಬೆಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿಲ್ಲ |  | |
| 77 | `sell_share` | {item} for sale, {price}. The seller is here until {time}: {link} | {item} ಮಾರಾಟಕ್ಕಿದೆ, {price}. ಮಾರುವವರು {time} ವರೆಗೆ ಇಲ್ಲಿ ಇರುತ್ತಾರೆ: {link} |  | |
| 78 | `near_m` | about {n} m | ಸುಮಾರು {n} ಮೀಟರ್ |  | |
| 79 | `near_km` | about {n} km | ಸುಮಾರು {n} ಕಿ.ಮೀ |  | |
| 80 | `near_away` | {distance} from you | ನಿಮ್ಮಿಂದ {distance} |  | |
| 81 | `near_listed` | Said by the seller at {time}. Here until {until}. | ಮಾರುವವರು {time} ಕ್ಕೆ ಹೇಳಿದ್ದು. {until} ವರೆಗೆ ಇಲ್ಲಿ. |  | |
| 82 | `near_lead` | Small businesses that said, in the last {hours} hours, that they are selling fresh fruits, vegetables or flowers within {km} km of you. | ಕಳೆದ {hours} ಗಂಟೆಗಳಲ್ಲಿ, ನಿಮ್ಮಿಂದ {km} ಕಿ.ಮೀ ಒಳಗೆ ತಾಜಾ ಹಣ್ಣು, ತರಕಾರಿ ಅಥವಾ ಹೂವು ಮಾರುತ್ತಿದ್ದೇವೆ ಎಂದು ಹೇಳಿದ ಸಣ್ಣ ವ್ಯಾಪಾರಿಗಳು. |  | |
| 83 | `near_none` | No seller has listed anything within {km} km of you in the last {hours} hours. | ಕಳೆದ {hours} ಗಂಟೆಗಳಲ್ಲಿ ನಿಮ್ಮಿಂದ {km} ಕಿ.ಮೀ ಒಳಗೆ ಯಾರೂ ಏನನ್ನೂ ಪಟ್ಟಿ ಮಾಡಿಲ್ಲ. |  | |
| 84 | `near_none_item` | No seller within {km} km of you has listed {item}. | ನಿಮ್ಮಿಂದ {km} ಕಿ.ಮೀ ಒಳಗೆ ಯಾರೂ {item} ಪಟ್ಟಿ ಮಾಡಿಲ್ಲ. |  | |
| 85 | `near_unknown` | That item is not on the list, so every seller near you is shown. | ಆ ವಸ್ತು ಪಟ್ಟಿಯಲ್ಲಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಹತ್ತಿರದ ಎಲ್ಲರನ್ನೂ ತೋರಿಸಲಾಗಿದೆ. |  | |
| 86 | `ask_code` | Your code is {code}. The seller hands the item to the person who says it. | ನಿಮ್ಮ ಕೋಡ್ {code}. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಮಾರುವವರು ವಸ್ತುವನ್ನು ಕೊಡುತ್ತಾರೆ. |  | |
| 87 | `ask_note` | Pick up {item} from the seller at this place: {link} Say the code {code} to the seller. Look at it first. If it is not good, do not take it. | ಈ ಜಾಗದಲ್ಲಿರುವ ಮಾರುವವರಿಂದ {item} ತೆಗೆದುಕೊಂಡು ಬನ್ನಿ: {link} ಮಾರುವವರಿಗೆ {code} ಕೋಡ್ ಹೇಳಿ. ಮೊದಲು ಅದನ್ನು ನೋಡಿ. ಚೆನ್ನಾಗಿಲ್ಲದಿದ್ದರೆ ತೆಗೆದುಕೊಳ್ಳಬೇಡಿ. |  | |
| 88 | `ask_wait` | Asked: {item}, {amount}. Waiting for the seller to say yes. | ಕೇಳಲಾಗಿದೆ: {item}, {amount}. ಮಾರುವವರು ಹೌದು ಎನ್ನುವವರೆಗೆ ಕಾಯುತ್ತಿದೆ. |  | |
| 89 | `ask_wait_plain` | Asked: {item}. Waiting for the seller to say yes. | ಕೇಳಲಾಗಿದೆ: {item}. ಮಾರುವವರು ಹೌದು ಎನ್ನುವವರೆಗೆ ಕಾಯುತ್ತಿದೆ. |  | |
| 90 | `ask_declined` | The seller cannot keep {item} for you now. Nothing is booked. | ಮಾರುವವರು ಈಗ {item} ಇಡಲು ಆಗುವುದಿಲ್ಲ ಎಂದಿದ್ದಾರೆ. ಏನೂ ಕಾಯ್ದಿರಿಸಿಲ್ಲ. |  | |
| 91 | `ask_gone` | This seller is no longer listed, so the code no longer works. | ಈ ಮಾರಾಟಗಾರರು ಈಗ ಪಟ್ಟಿಯಲ್ಲಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಕೋಡ್ ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ. |  | |
| 92 | `ask_done_taken` | Marked as picked up. The seller has been told. | ತೆಗೆದುಕೊಂಡಿದೆ ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ. ಮಾರುವವರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ. |  | |
| 93 | `ask_done_refused` | Marked as not taken because the quality was not good. The seller has been told. | ಗುಣಮಟ್ಟ ಸರಿಯಿಲ್ಲದ ಕಾರಣ ತೆಗೆದುಕೊಂಡಿಲ್ಲ ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ. ಮಾರುವವರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ. |  | |
| 94 | `ask_done_cancelled` | The seller has been told that nobody is coming for this. | ಇದಕ್ಕಾಗಿ ಯಾರೂ ಬರುತ್ತಿಲ್ಲ ಎಂದು ಮಾರುವವರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ. |  | |
| 95 | `sell_ask_request` | A buyer asks for {item}, {amount}. Can you keep it? Say yes or no. | ಒಬ್ಬ ಖರೀದಿದಾರರು {item}, {amount} ಕೇಳುತ್ತಿದ್ದಾರೆ. ಇಡಬಹುದೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |  | |
| 96 | `sell_ask_request_plain` | A buyer asks for {item}. Can you keep it? Say yes or no. | ಒಬ್ಬ ಖರೀದಿದಾರರು {item} ಕೇಳುತ್ತಿದ್ದಾರೆ. ಇಡಬಹುದೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |  | |
| 97 | `sell_keep_yes` | Kept: {item}, {amount}. The code is {code}. Hand it over to the person who says this code. | ಇಡಲಾಗಿದೆ: {item}, {amount}. ಕೋಡ್ {code}. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ. |  | |
| 98 | `sell_keep_yes_plain` | Kept: {item}. The code is {code}. Hand it over to the person who says this code. | ಇಡಲಾಗಿದೆ: {item}. ಕೋಡ್ {code}. ಈ ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ. |  | |
| 99 | `sell_keep_no` | All right. The buyer is told that you cannot keep {item}. No code was given. | ಸರಿ. ನೀವು {item} ಇಡಲು ಆಗುವುದಿಲ್ಲ ಎಂದು ಖರೀದಿದಾರರಿಗೆ ತಿಳಿಸಲಾಗಿದೆ. ಕೋಡ್ ಕೊಟ್ಟಿಲ್ಲ. |  | |
| 100 | `sell_ask_declined` | You said no to a buyer who asked for {item}. | {item} ಕೇಳಿದ ಒಬ್ಬ ಖರೀದಿದಾರರಿಗೆ ನೀವು ಇಲ್ಲ ಎಂದಿರಿ. |  | |
| 101 | `sell_ask_none` | No buyer is waiting for an answer now. | ಈಗ ಯಾವ ಖರೀದಿದಾರರೂ ಉತ್ತರಕ್ಕಾಗಿ ಕಾಯುತ್ತಿಲ್ಲ. |  | |
| 102 | `sell_ask_self` | A buyer is coming for {item}. The code is {code}. | ಒಬ್ಬ ಖರೀದಿದಾರರು {item} ಗಾಗಿ ಬರುತ್ತಿದ್ದಾರೆ. ಕೋಡ್ {code}. |  | |
| 103 | `sell_ask_sent` | A buyer is sending someone to pick up {item}. Give it to the person who says the code {code}. | ಒಬ್ಬ ಖರೀದಿದಾರರು {item} ತೆಗೆದುಕೊಂಡು ಹೋಗಲು ಒಬ್ಬರನ್ನು ಕಳುಹಿಸುತ್ತಿದ್ದಾರೆ. {code} ಕೋಡ್ ಹೇಳುವವರಿಗೆ ಕೊಡಿ. |  | |
| 104 | `sell_ask_taken` | Code {code}: {item} was picked up. | ಕೋಡ್ {code}: {item} ತೆಗೆದುಕೊಂಡು ಹೋಗಿದ್ದಾರೆ. |  | |
| 105 | `sell_ask_refused` | Code {code}: {item} was not taken. The person who came said the quality was not good. | ಕೋಡ್ {code}: {item} ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ. ಬಂದವರು ಗುಣಮಟ್ಟ ಸರಿಯಿಲ್ಲ ಎಂದರು. |  | |
| 106 | `sell_ask_cancelled` | Code {code}: nobody is coming for {item} after all. | ಕೋಡ್ {code}: {item} ಗಾಗಿ ಯಾರೂ ಬರುತ್ತಿಲ್ಲ. |  | |
| 107 | `sell_ask_away` | {distance} away | {distance} ದೂರದಲ್ಲಿ |  | |
| 108 | `yes` | Yes | ಹೌದು |  | |
| 109 | `no` | No | ಇಲ್ಲ |  | |
| 110 | `price_none_named` | There is no {crop} price report for {district} district yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | {district} ಜಿಲ್ಲೆಗೆ {crop} ಬೆಲೆಯ ವರದಿ ಇನ್ನೂ ಬಂದಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | New on 10 December 2026 | |
| 111 | `price_none_live` | data.gov.in has no {crop} price for {district} district, or any other Karnataka district, in the last {days} days. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | ಕಳೆದ {days} ದಿನಗಳಲ್ಲಿ data.gov.in ನಲ್ಲಿ {district} ಜಿಲ್ಲೆಗೆ, ಅಥವಾ ಕರ್ನಾಟಕದ ಬೇರೆ ಯಾವುದೇ ಜಿಲ್ಲೆಗೆ, {crop} ಬೆಲೆ ಬಂದಿಲ್ಲ. ಇಂದಿನ ದರಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | New on 10 December 2026 | |
| 112 | `price_service_down` | data.gov.in is not answering just now. Please ask again in a few minutes, or call the farmer helpline on {number}. They will be glad to help. | data.gov.in ಈಗ ಉತ್ತರಿಸುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಕೆಲವು ನಿಮಿಷಗಳ ನಂತರ ಮತ್ತೆ ಕೇಳಿ, ಅಥವಾ ರೈತ ಸಹಾಯವಾಣಿ {number} ಗೆ ಕರೆ ಮಾಡಿ. ಅವರು ಸಂತೋಷದಿಂದ ಸಹಾಯ ಮಾಡುತ್ತಾರೆ. | New on 10 December 2026 | |
| 113 | `price_none_here` | There is no {crop} price for {district} district yet, so here is the nearest one. | {district} ಜಿಲ್ಲೆಗೆ {crop} ಬೆಲೆ ಇನ್ನೂ ಬಂದಿಲ್ಲ, ಹಾಗಾಗಿ ಹತ್ತಿರದ ಬೆಲೆಯನ್ನು ಹೇಳುತ್ತಿದ್ದೇನೆ. | New on 10 December 2026 | |
| 114 | `price_nearest` | It comes from {near} district, about {km} km away. | ಇದು ಸುಮಾರು {km} ಕಿ.ಮೀ. ದೂರದ {near} ಜಿಲ್ಲೆಯ ಬೆಲೆ. | New on 10 December 2026 | |
| 115 | `price_none_here_live` | data.gov.in has no {crop} price for {district} district in the last {days} days, so here is the nearest one. | ಕಳೆದ {days} ದಿನಗಳಲ್ಲಿ data.gov.in ನಲ್ಲಿ {district} ಜಿಲ್ಲೆಗೆ {crop} ಬೆಲೆ ಬಂದಿಲ್ಲ, ಹಾಗಾಗಿ ಹತ್ತಿರದ ಬೆಲೆಯನ್ನು ಹೇಳುತ್ತಿದ್ದೇನೆ. | New on 10 December 2026 | |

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
| 9 | `flow_hint` | Using Wispr Flow? Put the cursor in the box and dictate. Your words are sent on their own. | Wispr Flow ಬಳಸುತ್ತಿದ್ದೀರಾ? ಕರ್ಸರ್ ಅನ್ನು ಈ ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಇಟ್ಟು ಮಾತನಾಡಿ. ನಿಮ್ಮ ಮಾತು ತಾನಾಗಿಯೇ ಹೋಗುತ್ತದೆ. |  | |
| 10 | `flow_ears` | The microphone button listens through Wispr Flow. | ಮೈಕ್ ಬಟನ್ Wispr Flow ಮೂಲಕ ಕೇಳುತ್ತದೆ. |  | |
| 11 | `flow_down` | Wispr Flow could not be reached, so I am listening with the browser. Please press and speak again. | Wispr Flow ಸಿಗುತ್ತಿಲ್ಲ, ಹಾಗಾಗಿ ಬ್ರೌಸರ್ ಮೂಲಕ ಕೇಳುತ್ತೇನೆ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಒತ್ತಿ ಮಾತನಾಡಿ. |  | |
| 12 | `rows_market` | Market | ಮಾರುಕಟ್ಟೆ |  | |
| 13 | `rows_variety` | Variety | ತಳಿ |  | |
| 14 | `rows_low` | Lowest | ಕನಿಷ್ಠ |  | |
| 15 | `rows_high` | Highest | ಗರಿಷ್ಠ |  | |
| 16 | `rows_usual` | Usual price | ಸಾಮಾನ್ಯ ಬೆಲೆ |  | |
| 17 | `rows_unit` | Rupees per quintal | ಕ್ವಿಂಟಾಲ್‌ಗೆ ರೂಪಾಯಿ |  | |
| 18 | `box_label` | What I heard. You can also type or dictate here. | ನನಗೆ ಕೇಳಿಸಿದ್ದು. ಇಲ್ಲಿ ಟೈಪ್ ಮಾಡಬಹುದು ಅಥವಾ ಧ್ವನಿಯಿಂದ ಬರೆಯಬಹುದು. | Changed on 29 Nov. Was “ನಾನು ಕೇಳಿದ್ದು”, which can also mean “what I asked”. ನನಗೆ ಕೇಳಿಸಿದ್ದು is “what I heard”, and matches ನನಗೆ ಕೇಳಿಸಲಿಲ್ಲ in the line for silence. | |
| 19 | `send` | Ask | ಕೇಳಿ |  | |
| 20 | `you_said` | You said | ನೀವು ಹೇಳಿದ್ದು |  | |
| 21 | `play_again` | Play again | ಮತ್ತೆ ಕೇಳಿಸಿ | Changed on 29 Nov. Was “ಮತ್ತೆ ಕೇಳಿ”, which can also mean “ask again”, and the Ask button beside the box is ಕೇಳಿ. ಕೇಳಿಸಿ is “let me hear it”. | |
| 22 | `start_over` | Start over | ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ |  | |
| 23 | `call_helpline` | Call the farmer helpline | ರೈತ ಸಹಾಯವಾಣಿಗೆ ಕರೆ ಮಾಡಿ |  | |
| 24 | `no_own_voice` | This device has no voice for this language, so the answer is read in English. | ಈ ಸಾಧನದಲ್ಲಿ ಕನ್ನಡ ಧ್ವನಿ ಇಲ್ಲ, ಹಾಗಾಗಿ ಉತ್ತರವನ್ನು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಓದಲಾಗುತ್ತದೆ. | Shown when the device has no Kannada voice. | |
| 25 | `no_voice` | This device cannot read answers aloud. Please read the answer on the screen. | ಈ ಸಾಧನಕ್ಕೆ ಉತ್ತರವನ್ನು ಗಟ್ಟಿಯಾಗಿ ಓದಲು ಆಗುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಪರದೆಯ ಮೇಲಿನ ಉತ್ತರ ಓದಿ. |  | |
| 26 | `server_down` | The app is not reachable just now. Please try again in a moment. | ಆ್ಯಪ್ ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಹೊತ್ತಿನ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 27 | `test_log` | Test log | ಪರೀಕ್ಷಾ ದಾಖಲೆ |  | |
| 28 | `analysis_link` | Backend analysis | ಹಿನ್ನೆಲೆ ವಿಶ್ಲೇಷಣೆ |  | |
| 29 | `how_decided` | How it decided | ಹೇಗೆ ನಿರ್ಧರಿಸಿತು? | New on 29 Nov. The label of the link that opens judge mode. | |
| 30 | `remembered` | I remember | ನನಗೆ ನೆನಪಿದೆ | New on 29 Nov. Shown as, for example, “ನನಗೆ ನೆನಪಿದೆ: ತುಮಕೂರು, ರಾಗಿ”. | |
| 31 | `can_ask` | You can ask about | ಇವುಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು | New on 29 Nov. Shown on the greeting, followed by the six service names. | |
| 32 | `prototype_note` | Prototype. The Kannada, Hindi and Tamil text has not yet been checked by speakers of those languages. | ಇದು ಮಾದರಿ. ಕನ್ನಡ ಪಠ್ಯವನ್ನು ಕನ್ನಡ ಬಲ್ಲವರು ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ. | Shorten to “ಇದು ಮಾದರಿ.” once this review is done. | |
| 33 | `share` | Send to buyers | ಖರೀದಿದಾರರಿಗೆ ಕಳುಹಿಸಿ |  | |
| 34 | `share_copied` | Copied. Paste it in your group. | ನಕಲಾಗಿದೆ. ನಿಮ್ಮ ಗುಂಪಿನಲ್ಲಿ ಅಂಟಿಸಿ. |  | |
| 35 | `sell_hint` | Selling today? Say: I am selling pineapple, 40 rupees each. | ಇಂದು ಮಾರುತ್ತಿದ್ದೀರಾ? ಹೀಗೆ ಹೇಳಿ: ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ. |  | |
| 36 | `near_link` | Sellers near me | ನನ್ನ ಹತ್ತಿರದ ಮಾರಾಟಗಾರರು |  | |
| 37 | `near_title` | Sellers near you | ನಿಮ್ಮ ಹತ್ತಿರದ ಮಾರಾಟಗಾರರು |  | |
| 38 | `near_find` | Show sellers near me | ನನ್ನ ಹತ್ತಿರದವರನ್ನು ತೋರಿಸಿ |  | |
| 39 | `near_looking` | What are you looking for? Type or dictate, for example pineapple | ಏನು ಬೇಕು? ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಹೇಳಿ, ಉದಾಹರಣೆಗೆ ಅನಾನಸ್ |  | |
| 40 | `near_walk` | Walk there | ಅಲ್ಲಿಗೆ ನಡೆದು ಹೋಗಿ |  | |
| 41 | `near_rough` | The seller's place is rough | ಮಾರುವವರ ಜಾಗ ಅಂದಾಜು ಮಾತ್ರ |  | |
| 42 | `near_note` | Each line is the seller's own words. Krishi Voice has not checked the produce or the price. Your place is used to work out the distance and is not kept. | ಪ್ರತಿ ಸಾಲು ಮಾರುವವರದೇ ಮಾತು. ಆ್ಯಪ್ ಉತ್ಪನ್ನ ಅಥವಾ ಬೆಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿಲ್ಲ. ನಿಮ್ಮ ಜಾಗವನ್ನು ದೂರ ಲೆಕ್ಕ ಹಾಕಲು ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ, ಇಟ್ಟುಕೊಳ್ಳುವುದಿಲ್ಲ. |  | |
| 43 | `near_no_place` | This page needs your location to work out who is near. Allow location and press the button again. | ಹತ್ತಿರ ಯಾರಿದ್ದಾರೆ ಎಂದು ತಿಳಿಯಲು ಈ ಪುಟಕ್ಕೆ ನಿಮ್ಮ ಲೊಕೇಶನ್ ಬೇಕು. ಅನುಮತಿ ಕೊಟ್ಟು ಬಟನ್ ಮತ್ತೆ ಒತ್ತಿ. |  | |
| 44 | `near_down` | The server cannot be reached. Trying again. | ಸರ್ವರ್ ಸಿಗುತ್ತಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸುತ್ತಿದೆ. |  | |
| 45 | `near_sell` | Selling something? Say it here | ಏನಾದರೂ ಮಾರಬೇಕೇ? ಇಲ್ಲಿ ಹೇಳಿ |  | |
| 46 | `near_keep` | I am coming. Keep it for me | ನಾನು ಬರುತ್ತಿದ್ದೇನೆ. ನನಗಾಗಿ ಇಡಿ |  | |
| 47 | `near_send` | Send someone to pick it up | ತೆಗೆದುಕೊಂಡು ಬರಲು ಒಬ್ಬರನ್ನು ಕಳುಹಿಸಿ |  | |
| 48 | `near_amount` | How much? For example 5 | ಎಷ್ಟು ಬೇಕು? ಉದಾಹರಣೆಗೆ 5 |  | |
| 49 | `near_copy` | Copy the note for the rider | ರೈಡರ್‌ಗಾಗಿ ಟಿಪ್ಪಣಿ ನಕಲಿಸಿ |  | |
| 50 | `near_copied` | Copied | ನಕಲಾಗಿದೆ |  | |
| 51 | `near_rider_note` | Krishi Voice does not book or pay a rider. Book one in the parcel app you already use, and paste this note for the rider. | ಈ ಆ್ಯಪ್ ರೈಡರ್ ಬುಕ್ ಮಾಡುವುದಿಲ್ಲ, ಹಣವನ್ನೂ ಕೊಡುವುದಿಲ್ಲ. ನೀವು ಬಳಸುವ ಪಾರ್ಸೆಲ್ ಆ್ಯಪ್‌ನಲ್ಲಿ ಬುಕ್ ಮಾಡಿ, ಈ ಟಿಪ್ಪಣಿಯನ್ನು ರೈಡರ್‌ಗಾಗಿ ಅಂಟಿಸಿ. |  | |
| 52 | `near_taken` | Picked up | ತೆಗೆದುಕೊಂಡಾಯಿತು |  | |
| 53 | `near_refused` | Not taken: the quality was not good | ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ: ಗುಣಮಟ್ಟ ಸರಿಯಿಲ್ಲ |  | |
| 54 | `near_cancel` | Nobody is coming | ಯಾರೂ ಬರುತ್ತಿಲ್ಲ |  | |
| 55 | `near_private` | No name and no phone number is asked for. The seller is told only the code. | ಹೆಸರು ಅಥವಾ ಫೋನ್ ನಂಬರ್ ಕೇಳುವುದಿಲ್ಲ. ಮಾರುವವರಿಗೆ ಕೋಡ್ ಮಾತ್ರ ತಿಳಿಸಲಾಗುತ್ತದೆ. |  | |
| 56 | `stall_asks` | Buyers who have asked | ಕೇಳಿರುವ ಖರೀದಿದಾರರು |  | |

## Names

| Kind | English | Kannada | Other forms the app also accepts | Reviewer: OK, or the correction |
|---|---|---|---|---|
| Service | Weather and rain | ಹವಾಮಾನ ಮತ್ತು ಮಳೆ | | |
| Service | Pest and disease advisory | ಕೀಟ ಮತ್ತು ರೋಗ ಸಲಹೆ | | |
| Service | Mandi price | ಮಾರುಕಟ್ಟೆ ಬೆಲೆ | | |
| Service | Crop insurance | ಬೆಳೆ ವಿಮೆ | | |
| Service | PM-KISAN payments | ಪಿಎಂ ಕಿಸಾನ್ ಹಣ | | |
| Service | Farmer helpline | ರೈತ ಸಹಾಯವಾಣಿ | | |
| District | Tumakuru | ತುಮಕೂರು | ತುಮ್ಕೂರ, ತುಮ್ಕೂರು, tumkur, tumakuru | |
| District | Kolar | ಕೋಲಾರ | kolar, kolara | |
| District | Mandya | ಮಂಡ್ಯ | mandya | |
| District | Mysuru | ಮೈಸೂರು | mysore, mysuru | |
| District | Bengaluru Urban | ಬೆಂಗಳೂರು ನಗರ | ಬೆಂಗ್ಳೂರ, ಬೆಂಗಳೂರು, bangalore, bengaluru | |
| District | Hassan | ಹಾಸನ | hassan | |
| District | Belagavi | ಬೆಳಗಾವಿ | ಬೆಳಗಾಂ, ಬೆಳಗಾಮ, ಬೆಳಗಾನ, belgaum, belagavi | |
| District | Dharwad | ಧಾರವಾಡ | ದಾರವಾಡ, dharwad, dharwar | |
| District | Ballari | ಬಳ್ಳಾರಿ | bellary, ballari | |
| District | Kalaburagi | ಕಲಬುರಗಿ | ಕಲಬುರ್ಗ, ಗುಲ್ಬರ್ಗ, ಗುಲಬರ್ಗ, ಗುಲ್ಬರ್ಗಾ, ಕಲಬುರ್ಗಿ, gulbarga, kalaburagi | |
| District | Shivamogga | ಶಿವಮೊಗ್ಗ | ಶಿಮೊಗ್ಗ, shimoga, shivamogga | |
| District | Davanagere | ದಾವಣಗೆರೆ | davangere, davanagere | |
| District | Bagalkote | ಬಾಗಲಕೋಟೆ | ಬಾಗಲ್ಕೋಟ, bagalkote, bagalkot | |
| District | Bengaluru North | ಬೆಂಗಳೂರು ಉತ್ತರ | ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ, ಬೆಂಗಳೂರು ಗ್ರಾಮೀಣ, ದೊಡ್ಡಬಳ್ಳಾಪುರ, bengaluru north, bangalore north, bengaluru rural, bangalore rural, doddaballapura, doddaballapur | |
| District | Bengaluru South | ಬೆಂಗಳೂರು ದಕ್ಷಿಣ | ರಾಮನಗರ, bengaluru south, bangalore south, ramanagara, ramanagar, ramanagaram | |
| District | Bidar | ಬೀದರ್ | ಬೀದರ, bidar | |
| District | Chamarajanagara | ಚಾಮರಾಜನಗರ | chamarajanagara, chamarajanagar, chamrajnagar, chamarajnagar | |
| District | Chikkaballapura | ಚಿಕ್ಕಬಳ್ಳಾಪುರ | chikkaballapura, chikkaballapur, chikballapur, chickballapur | |
| District | Chikkamagaluru | ಚಿಕ್ಕಮಗಳೂರು | chikkamagaluru, chikkamagalur, chikmagalur, chickmagalur | |
| District | Chitradurga | ಚಿತ್ರದುರ್ಗ | chitradurga | |
| District | Dakshina Kannada | ದಕ್ಷಿಣ ಕನ್ನಡ | ಮಂಗಳೂರ, ಮಂಗಳೂರು, dakshina kannada, south canara, south kanara, mangaluru, mangalore | |
| District | Gadag | ಗದಗ | gadag | |
| District | Haveri | ಹಾವೇರಿ | ಹಾವೇರ್ಯಾ, haveri | |
| District | Kodagu | ಕೊಡಗು | ಮಡಿಕೇರಿ, kodagu, coorg, madikeri | |
| District | Koppal | ಕೊಪ್ಪಳ | koppal, koppala | |
| District | Raichur | ರಾಯಚೂರು | raichur, raichuru, raichoor | |
| District | Udupi | ಉಡುಪಿ | udupi, udipi | |
| District | Uttara Kannada | ಉತ್ತರ ಕನ್ನಡ | ಕಾರವಾರ, uttara kannada, north canara, north kanara, karwar | |
| District | Vijayapura | ವಿಜಯಪುರ | ಬಿಜಾಪುರ, ವಿಜಾಪುರ, vijayapura, vijayapur, bijapur | |
| District | Vijayanagara | ವಿಜಯನಗರ | ಹೊಸಪೇಟ, ಹೊಸಪೇಟೆ, vijayanagara, vijayanagar, hosapete, hospet | |
| District | Yadgir | ಯಾದಗಿರಿ | ಯಾದಗೀರ, ಯಾದಗೀರ್, yadgir, yadgiri, yadagiri | |
| Crop | ragi | ರಾಗಿ | ragi, finger millet, mandua, madua, nachni | |
| Crop | paddy | ಭತ್ತ | paddy, rice, dhan, dhaan, chawal, chaval | |
| Crop | tomato | ಟೊಮೆಟೊ | ಟೊಮೆಟ, ಟೊಮ್ಯಾಟ, ಟೊಮೇಟ, ಟೊಮಾಟ, ಟಮೋಟ, ಟಮಾಟ, ಟಮೆಟ, ಟಮ್ಯಾಟ, tomato, tomatoes, tamatar, tamaatar | |
| Crop | maize | ಮೆಕ್ಕೆಜೋಳ | ಮೆಕ್ಕೆ ಜೋಳ, ಮುಸುಕಿನ ಜೋಳ, ಮುಸುಕಿನಜೋಳ, ಗೋವಿನ ಜೋಳ, ಗೋವಿನಜೋಳ, ಗೋವಿನ ಜ್ವಾಳ, ಮೆಕ್ಕೆ ಜ್ವಾಳ, maize, corn, makka, makki, makai, bhutta | |
| Crop | cotton | ಹತ್ತಿ | cotton, kapas, kapaas | |
| Crop | groundnut | ಶೇಂಗಾ | ಶೇಂಗ, ಕಡಲೆಕಾಯಿ, ಕಡ್ಲೆಕಾಯಿ, ನೆಲಗಡಲೆ, groundnut, peanut, mungfali, moongfali, moongphali, mungphali | |
| Crop | sugarcane | ಕಬ್ಬು | ಕಬ್ಬಿನ, ಕಬ್ಬಿಗೆ, ಕಬ್ಬನ್ನು, sugarcane, ganna, ganne | |
| Crop | arecanut | ಅಡಿಕೆ | ಅಡಕೆ, arecanut, areca, supari | |
| Crop | onion | ಈರುಳ್ಳಿ | ಉಳ್ಳಾಗಡ್ಡಿ, ನೀರುಳ್ಳಿ, onion, onions, pyaz, pyaaz, pyaj, pyaaj, kanda | |
| Crop | jowar | ಜೋಳ | ಬಿಳಿಜೋಳ, ಬಿಳಿ ಜೋಳ, ಜ್ವಾಳ, jowar, jwar, sorghum, jola | |
| Crop | bajra | ಸಜ್ಜೆ | ಸಜ್ಜಿ, bajra, pearl millet, sajje | |
| Crop | wheat | ಗೋಧಿ | ಗೋದಿ, wheat, gehu, gehun, godhi | |
| Crop | tur (red gram) | ತೊಗರಿ | ತೊಗರೆ, tur, toor, arhar, red gram, pigeon pea, togari | |
| Crop | Bengal gram (chana) | ಕಡಲೆ | ಕಡ್ಲೆ, ಕಡ್ಲಿ, bengal gram, chana, channa, chickpea, kadale | |
| Crop | green gram (moong) | ಹೆಸರುಕಾಳು | ಹೆಸರುಕಾಳ, ಹೆಸರು ಕಾಳ, ಹೆಸರುಬೇಳೆ, ಹೆಸರು ಬೇಳೆ, green gram, moong, mung | |
| Crop | black gram (urad) | ಉದ್ದು | ಉದ್ದಿನ, ಉದ್ದಿಗೆ, black gram, urad, urd, uddu | |
| Crop | horse gram | ಹುರುಳಿ | ಹುರಳಿ, horse gram, horsegram, kulthi, huruli | |
| Crop | cowpea | ಅಲಸಂದೆ | ಅಲಸಂದಿ, cowpea, lobia, alasande | |
| Crop | soybean | ಸೋಯಾಬೀನ್ | ಸೋಯಾ, soybean, soyabean, soya | |
| Crop | sunflower | ಸೂರ್ಯಕಾಂತಿ | sunflower, surajmukhi | |
| Crop | safflower | ಕುಸುಬೆ | ಕುಸುಬಿ, safflower, kusum, kardi | |
| Crop | sesame | ಎಳ್ಳು | ಎಳ್ಳಿನ, ಎಳ್ಳಿಗೆ, sesame, til, gingelly | |
| Crop | chilli | ಮೆಣಸಿನಕಾಯಿ | ಮೆಣಸಿನಕಾಯ, ಮೆಣಸಿನ ಕಾಯ, ಮಿರ್ಚಿ, ಒಣಮೆಣಸಿನ, ಒಣ ಮೆಣಸಿನ, chilli, chillies, chili, mirchi, mirch | |
| Crop | black pepper | ಕಾಳುಮೆಣಸು | ಕಾಳುಮೆಣಸ, ಕಾಳು ಮೆಣಸ, ಕರಿಮೆಣಸ, ಕರಿ ಮೆಣಸ, pepper, black pepper | |
| Crop | coconut | ತೆಂಗಿನಕಾಯಿ | ತೆಂಗು, ತೆಂಗಿನ, ತೆಂಗಿಗೆ, coconut, nariyal | |
| Crop | copra | ಕೊಬ್ಬರಿ | ಕೊಬ್ರಿ, copra, kobbari | |
| Crop | banana | ಬಾಳೆ | banana, bananas, kela, plantain | |
| Crop | mango | ಮಾವು | ಮಾವಿನ, ಮಾವಿಗೆ, mango, mangoes, aam | |
| Crop | grapes | ದ್ರಾಕ್ಷಿ | grape, grapes, angur, angoor | |
| Crop | pomegranate | ದಾಳಿಂಬೆ | pomegranate, anar | |
| Crop | papaya | ಪಪ್ಪಾಯಿ | ಪಪ್ಪಾಯ, ಪರಂಗಿ, ಪಪಾಯ, papaya, papita | |
| Crop | sapota | ಸಪೋಟ | ಚಿಕ್ಕು, sapota, chikoo, chiku | |
| Crop | potato | ಆಲೂಗಡ್ಡೆ | ಆಲೂಗೆಡ್ಡೆ, ಆಲುಗಡ್ಡೆ, ಬಟಾಟೆ, potato, potatoes, aloo, alu | |
| Crop | brinjal | ಬದನೆ | brinjal, eggplant, baingan, badane | |
| Crop | cabbage | ಎಲೆಕೋಸು | ಎಲೆಕೋಸಿ, ಎಲೆ ಕೋಸ, cabbage | |
| Crop | beans | ಹುರುಳಿಕಾಯಿ | ಹುರುಳಿಕಾಯ, ಹುರಳಿಕಾಯ, ಬೀನ್ಸ್, beans, french beans | |
| Crop | okra | ಬೆಂಡೆಕಾಯಿ | ಬೆಂಡೆಕಾಯ, ಬೆಂಡೆ, okra, ladies finger, lady finger, bhindi, bendekai | |
| Crop | turmeric | ಅರಿಶಿನ | ಅರಿಶಿಣ, ಅರಶಿನ, ಅರಿಸಿನ, turmeric, haldi, arishina | |
| Crop | ginger | ಶುಂಠಿ | ಸುಂಠಿ, ginger, adrak | |
| Crop | coffee | ಕಾಫಿ | coffee | |
| Crop | cardamom | ಏಲಕ್ಕಿ | cardamom, elaichi | |
| Crop | tobacco | ತಂಬಾಕು | ತಂಬಾಕಿ, ಹೊಗೆಸೊಪ್ಪ, tobacco | |
| Crop | silk cocoons | ರೇಷ್ಮೆ ಗೂಡು | ರೇಷ್ಮೆ ಗೂಡ, ರೇಷ್ಮೆಗೂಡ, cocoon, cocoons, silk cocoon | |
| Crop | marigold | ಚೆಂಡು ಹೂ | ಚೆಂಡುಹೂ, marigold, genda | |
| Crop | chrysanthemum | ಸೇವಂತಿಗೆ | ಸೇವಂತಿ, chrysanthemum, sevanthi | |
| Crop | jasmine | ಮಲ್ಲಿಗೆ | jasmine, mallige | |
| Crop | rose | ಗುಲಾಬಿ | roses, rose flower, gulab | |
| Crop | garlic | ಬೆಳ್ಳುಳ್ಳಿ | garlic, lahsun | |
| Crop | carrot | ಕ್ಯಾರೆಟ್ | ಗಜ್ಜರಿ, carrot, carrots, gajar | |
| Crop | coriander | ಕೊತ್ತಂಬರಿ | coriander, dhania | |
| Crop | drumstick | ನುಗ್ಗೆಕಾಯಿ | ನುಗ್ಗೆ, drumstick, moringa | |
| Crop | watermelon | ಕಲ್ಲಂಗಡಿ | watermelon | |
| Crop | lemon | ನಿಂಬೆ | ಲಿಂಬೆ, lemon, lime, nimbu | |
| Crop | guava | ಸೀಬೆ | ಪೇರಲ, guava, amrud | |
| Crop | cashew | ಗೋಡಂಬಿ | ಗೇರು, cashew, kaju | |
| Topic the app says it cannot answer | fertilizer and nutrients | ಗೊಬ್ಬರ ಮತ್ತು ಪೋಷಕಾಂಶ | | |
| Topic the app says it cannot answer | farm animals | ಜಾನುವಾರು | | |
| Topic the app says it cannot answer | seeds, varieties and sowing | ಬೀಜ, ತಳಿ ಮತ್ತು ಬಿತ್ತನೆ | | |
| Topic the app says it cannot answer | farm machinery | ಕೃಷಿ ಯಂತ್ರೋಪಕರಣ | | |
| Topic the app says it cannot answer | relief for crop loss | ಬೆಳೆ ಹಾನಿ ಪರಿಹಾರ | | |
| Topic the app says it cannot answer | loans and subsidies | ಸಾಲ ಮತ್ತು ಸಹಾಯಧನ | | |
| Topic the app says it cannot answer | irrigation and borewells | ನೀರಾವರಿ ಮತ್ತು ಕೊಳವೆಬಾವಿ | | |
| Topic the app says it cannot answer | soil testing | ಮಣ್ಣು ಪರೀಕ್ಷೆ | | |
| Topic the app says it cannot answer | other government schemes | ಇತರ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು | | |

District and crop forms are stems: ತುಮಕೂರ also matches ತುಮಕೂರಿನಲ್ಲಿ. A name with a silent ending, such as
ಕೋಲಾರ್, is accepted too.

## Words the app listens for

The app has no language model. It chooses a service by finding these words in the sentence. A strong word
counts 2 and a weak word counts 1. If a word farmers in your district use is missing, write it in the last column.

A Kannada word in the list also matches at the start of a longer form, so ಮಳೆ covers ಮಳೆಯ and ಮಳೆಗೆ.

| Service | Kannada words (weight) | Words in Latin letters | Missing words to add |
|---|---|---|---|
| Weather and rain | ಮಳೆ (2), ಮಳಿ (2), ಹವಾಮಾನ (2), ಮುನ್ಸೂಚನೆ (2), ವೆದರ್ (2) | rain, rains, raining, rainfall, weather, forecast, monsoon, barish, baarish, mausam, male, havamana, mazhai, barsaat, barsat, barsega, barsegi | |
| Pest and disease advisory | ಕೀಟ (2), ರೋಗ (2), ಹುಳ (2), ಕೊರಕ (2), ನಂಜು (2), ಸಿಂಪಡ (2), ಔಷಧ (2), ಔಷದ (2), ಮದ್ದು (2), ಕೀಡಿ (2), ನುಸಿ (2), ಬಾಧೆ (1), ಸ್ಪ್ರೇ (2), ಫಂಗಸ್ (2), ಹಳದಿ (1), ಎಲೆ (1), ಚುಕ್ಕೆ (1), ಒಣಗ (1), ಸೊರಗ (1), ಹಾನಿ (1), ಹಾಳ (1) | pest, pests, insect, insects, worm, worms, armyworm, disease, fungus, borer, borers, blight, virus, mosaic, spray, pesticide, yellow, yellowing, leaves, leaf, spots, patches, eating, wilting, damage, damaged, keeta, roga, hula, hulu, keeda, poochi, keede, keedon, kida, kide, keet, keetnashak, rog, bimari, beemari, sundi, dawa, dawai, davai, chhidkav, chidkav, peela, peele, peeli, pila, pili, patte, pattiyan, patton, dhabba, dhabbe, sookh, sookha, sookhi, murjha, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| Mandi price | ಬೆಲೆ (2), ದರ (2), ಧಾರಣೆ (2), ಧಾರಣಿ (2), ಮಾರುಕಟ್ಟೆ (2), ಮಂಡಿ (2), ರೇಟ್ (2), ರೇಟು (2), ರೇಟ (2), ಮಾರ್ಕೆಟ್ (2), ಮಾರ (1) | price, prices, rate, rates, mandi, market, sell, selling, cost, costs, bele, dara, dharane, bhav, bhaav, daam, keemat, vilai, kimat, bazaar, bazar, bechna, bechne, bechni, bechun, bech, bikri | |
| Crop insurance | ವಿಮೆ (2), ವಿಮಾ (2), ಬಿಮಾ (2), ಬಿಮೆ (2), ಫಸಲ್ ಭೀಮ (2), ಫಸಲ್ ಬೀಮ (2), ಭೀಮ ಯೋಜನೆ (2), ಭೀಮಾ ಯೋಜನೆ (2), ಇನ್ಶೂರೆನ್ಸ್ (2), ಇನ್ಸೂರೆನ್ಸ್ (2), ಇನ್ಶುರೆನ್ಸ್ (2), ಪಿಎಂಎಫ್‌ಬಿವೈ (2), ಪಿಎಂಎಫ್ಬಿವೈ (2), ಪಿ ಎಂ ಎಫ್ ಬಿ ವೈ (2), ಕ್ಲೈಮ್ (1), ಕ್ಲೇಮ್ (1), ಪರಿಹಾರ (1), ಹಾನಿ (1), ಹಾಳ (1), ನಷ್ಟ (1) | insurance, insured, pmfby, bima, beema, vime, kaapeedu, fasal bhima, claim, compensation, damage, damaged, loss, muavza, muawza, muaavza, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| PM-KISAN payments | ಪಿಎಂ ಕಿಸಾನ್ (2), ಕಿಸಾನ್ ಸಮ್ಮಾನ್ (2), ಕಂತು (2), pm ಕಿಸಾನ್ (2), ಪಿ ಎಂ ಕಿಸಾನ್ (2), ಪಿಎನ್ ಕಿಸಾನ್ (2), ಪಿ ಎನ್ ಕಿಸಾನ್ (2) | pmkisan, pm kisan, pm-kisan, kisan samman, installment, instalment, kantu, kist, kisht, samman nidhi | |
| Farmer helpline | ಸಹಾಯವಾಣಿ (2), ಹೆಲ್ಪ್‌ಲೈನ್ (2), ಹೆಲ್ಪ್ಲೈನ್ (2), ಹೆಲ್ಪ್ ಲೈನ್ (2), ಕಾಲ್ ಸೆಂಟರ್ (2), ಟೋಲ್ ಫ್ರೀ (2) | helpline, call centre, call center, toll free | |

The app has no checked source for these topics. A sentence with one of these words, and no clear word of a
service, gets "I cannot answer questions about ..." and the helpline. Farm animals are never sent to the
plant pest line, the mandi price or crop insurance; fertilizer, seed and machines are never sent to the mandi
price.

| Topic | Words | Missing words to add |
|---|---|---|
| loans and subsidies | loan, loans, subsidy, subsidies, credit card, ಸಾಲ ಮನ್ನಾ, ಬೆಳೆ ಸಾಲ, ಸಾಲ ಸೌಲಭ್ಯ, ಸಾಲ ಬೇಕು, ಸಾಲ ಸಿಗ, ಸಾಲ ಪಡೆ, ಸಾಲ ಕೊಡ, ಸಾಲದ ಬಗ್ಗೆ, ಸಾಲ ಬೇಕಾಗಿದೆ, ಸಬ್ಸಿಡಿ, ಸಹಾಯಧನ, ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ | |
| relief for crop loss | compensation, relief, parihara, ಹಾನಿ ಪರಿಹಾರ, ಹಾನಿಯ ಪರಿಹಾರ, ನಷ್ಟ ಪರಿಹಾರ, ನಷ್ಟದ ಪರಿಹಾರ, ಬೆಳೆ ಪರಿಹಾರ, ಪರಿಹಾರ ಹಣ, ಪರಿಹಾರದ ಹಣ, ಪರಿಹಾರ ಧನ, ಬರ ಪರಿಹಾರ, ನೆರೆ ಪರಿಹಾರ, ಪ್ರವಾಹ ಪರಿಹಾರ, ಅತಿವೃಷ್ಟಿ ಪರಿಹಾರ, ಪರಿಹಾರ ಬಂದಿಲ್ಲ, ಪರಿಹಾರ ಸಿಕ್ಕಿಲ್ಲ, ಪರಿಹಾರ ಯಾವಾಗ | |
| fertilizer and nutrients | fertilizer, fertilizers, fertiliser, fertilisers, manure, urea, dap, npk, potash, nutrient, nutrients, compost, khad, khaad, gobbara, ಗೊಬ್ಬರ, ಯೂರಿಯಾ, ಡಿಎಪಿ, ಪೋಷಕಾಂಶ, ಪೊಟ್ಯಾಷ್, ಕಾಂಪೋಸ್ಟ್ | |
| farm animals | cow, cows, buffalo, buffaloes, goat, goats, sheep, poultry, hen, hens, chicken, cattle, dairy, milk, calf, bullock, fish, fishery, veterinary, gaay, gai, bhains, bakri, murgi, doodh, ಹಸು, ಎಮ್ಮೆ, ಮೇಕೆ, ಕೋಳಿ, ದನಗಳ, ದನಕರು, ಜಾನುವಾರು, ಹಾಲು, ಹಾಲಿನ, ಕುರಿಗಳ, ಕುರಿಗೆ, ಕುರಿ ಸಾಕ, ಮೀನು, ಪಶು | |
| seeds, varieties and sowing | seed, seeds, variety, varieties, sowing, sow, planting, transplanting, nursery, seedling, seedlings, beej, buvai, bitthane, ಬೀಜ, ಬಿತ್ತನೆ, ತಳಿ, ಸಸಿ, ನಾಟಿ | |
| farm machinery | tractor, tractors, tiller, harvester, machinery, machine, machines, ಟ್ರ್ಯಾಕ್ಟರ್, ಟ್ರಾಕ್ಟರ್, ಯಂತ್ರ, ಟಿಲ್ಲರ್ | |
| irrigation and borewells | irrigation, borewell, drip, sprinkler, sinchai, pumpset, ನೀರಾವರಿ, ಕೊಳವೆಬಾವಿ, ಕೊಳವೆ ಬಾವಿ, ಬೋರ್ವೆಲ್, ತುಂತುರು, ಪಂಪ್ ಸೆಟ್ | |
| soil testing | soil, ಮಣ್ಣು, ಮಣ್ಣಿನ | |
| other government schemes | scheme, schemes, yojana, yojane, ಯೋಜನೆ, ಕೃಷಿ ಹೊಂಡ, ಕೃಷಿ ಭಾಗ್ಯ, ರೈತ ಸಿರಿ, ಫ್ರೂಟ್ಸ್, ಬೆಳೆ ಸಮೀಕ್ಷೆ | |

| Meaning | Words | Missing words to add |
|---|---|---|
| Yes | yes, yeah, yep, right, correct, ok, okay, haudu, howdu, houdu, sari, haan, sahi, theek, aama, aamam, seri, ಹೌದು, ಹೌ, ಹೌದ್ರಿ, ಹೌದಪ್ಪ, ಹೂಂ, ಸರಿ, ಆಯ್ತು | |
| No | no, nope, wrong, illa, alla, tappu, nahi, nahin, galat, illai, vendam, ಇಲ್ಲ, ಇಲ್ರಿ, ಅಲ್ಲ, ತಪ್ಪು, ಬೇಡ | |
| A negated yes, taken as no | not, isn t, wasn t, sahi nahi, theek nahi, sari illa, sari illai, ಸರಿಯಿಲ್ಲ, ಸರಿಯಲ್ಲ, ಸರಿಯಾಗಿಲ್ಲ, ಸರಿ ಇಲ್ಲ, ಸರಿ ಅಲ್ಲ | |
| Tomorrow | tomorrow, naale, naalai, kal, ನಾಳೆ, ನಾಳಿ | |
| A follow-up | tomorrow, next week, and in, what about, also, kal, ನಾಳೆ, ನಾಳಿ, ಮತ್ತೆ, ಹಾಗಾದರೆ | |
| A later day (carried to a forecast, never to a price) | tomorrow, naale, naalai, kal, ನಾಳೆ, ನಾಳಿ, next week, ಮುಂದಿನ ವಾರ | |
| Small joining words. A follow-up may hold these beside a place, a crop or a day. They must say nothing on their own: please strike out any that could be the main word of a question | and, in, at, for, of, the, a, an, then, now, too, please, district, or, on, how, what, about, is, it, be, will, same, as, there, that, today, much, my, ok, okay, so, aur, mein, me, ka, ke, ki, bhi, kya, kaisa, kaisi, hai, aaj, kitna, kitne, kitni, mattu, alli, jille, zila, jila, hege, hegide, eshtu, yeshtu, ivattu, enu, yenu, eppadi, evvalavu, evlo, enna, innaikku, ಮತ್ತು, ಹಾಗೂ, ಅಲ್ಲಿ, ಕೂಡ, ಈಗ, ದಯವಿಟ್ಟು, ಬಗ್ಗೆ, ಏನು, ಹೇಗೆ, ಹೇಗಿದೆ, ಹೇಗಿರುತ್ತದೆ, ಹೇಗಿರುತ್ತೆ, ಇಂದು, ಇವತ್ತು, ಅದೇ, ಎಷ್ಟು, ಇದೆ, ನನ್ನ, ಸಹ, ಗೆ, ಕ್ಕೆ, ಕೆ, ಯಲ್ಲಿ, ದಲ್ಲಿ, ನಲ್ಲಿ, ಅಲ್ಲಿ, ಜಿಲ್ಲೆ | |
| How much. Beside a crop, with nothing else, it is a weak hint of a price question | how much, kitna, kitne, kitni, eshtu, yeshtu, evvalavu, evlo, ಎಷ್ಟು | |
| Asks for a chemical or a dose (always refused) | dose, dosage, how much to spray, which pesticide, which medicine, ml per, kaun si dawa, kaunsi dawa, kaun si dawai, kaunsi dawai, kaun sa keetnashak, kaunsa keetnashak, kitni dawa, kitni dawai, kitna chhidkav, khurak, khuraak, ಯಾವ ಔಷಧ, ಯಾವ ಔಷದ, ಎಷ್ಟು ಸಿಂಪಡ, ಯಾವ ಮದ್ದು, ಯಾವ ಕೀಟನಾಶಕ, ಡೋಸ್ | |
| A plain word for an amount (brings the refusal inside a pest question; chooses nothing on its own) | ಪ್ರಮಾಣ, matra, maatra | |

Words that only look like a keyword are set aside before matching: ಮಳಿಗೆ is not ಮಳಿ; ವಿಮಾನ is not ವಿಮಾ; ಎಲೆಕೋಸ is not ಎಲೆ; ಹಸುರ is not ಹಸು; ಹತ್ತಿರ, ಹತ್ತಿದ, ಹತ್ತಿತು, ಹತ್ತಿಸ, ಹತ್ತಿಕೊ is not ಹತ್ತಿ; ಹುಳಿ is not ಹುಳ; ಇಲ್ಲಿ is not ಇಲ್ಲ; ಅಲ್ಲಿ is not ಅಲ್ಲ; ಬೇಡಿಕೆ is not ಬೇಡ; ಉಡುಪಿನ is not ಉಡುಪಿ; ಕೊಡಗಳ is not ಕೊಡಗ.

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
| 7 | Rain | ಮಳೆ | |
| 8 | What is the tomato price in Kolar today? | ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು? | |
| 9 | Which pesticide should I spray, and what dose? | ಯಾವ ಔಷಧ ಸಿಂಪಡಿಸಬೇಕು, ಎಷ್ಟು ಪ್ರಮಾಣ? | |
| 10 | I want a loan for a new tractor | ಹೊಸ ಟ್ರ್ಯಾಕ್ಟರ್ ಕೊಳ್ಳಲು ಸಾಲ ಬೇಕು | |
| 11 | Where do I get my land papers? | ನನ್ನ ಜಮೀನಿನ ಪಹಣಿ ಎಲ್ಲಿ ಸಿಗುತ್ತದೆ? | |
| 12 | Rain in Mandya or Mysuru | ಮಂಡ್ಯ ಅಥವಾ ಮೈಸೂರಿನಲ್ಲಿ ಮಳೆ | |
| 13 | There is armyworm on my maize | ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಹುಳು ಬಿದ್ದಿದೆ | |

## Limits of the Kannada in this prototype

- Standard written Kannada, with some loan words and short spoken forms. North Karnataka and coastal
  forms (for example ಮಳಿ for ಮಳೆ) are mostly not in the lists yet.
- Karnataka only: its 31 districts, and 55 crops.
- The spoken voice is whatever Kannada voice the device has. How it reads numbers and the helpline
  number has not been checked on a real device.

## Sign-off

| Reviewed by | Home district | Date | Lines corrected | Notes |
|---|---|---|---|---|
| | | | | |
