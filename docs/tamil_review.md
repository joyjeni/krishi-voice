# Tamil review sheet

Every Tamil line the app speaks or shows, with its meaning in English, for a Tamil speaker to check.
Generated from `krishi_voice/strings.py`, `krishi_voice/catalogue.py` and `krishi_voice/examples.py` on
30 November 2026. If this sheet and those files ever differ, the files are what the app uses.

## Where the Tamil stands

| Statement | Label |
|---|---|
| The Tamil was written on 29 November 2026, in one sitting | Actual result |
| On 30 November 2026 the other 19 districts of Karnataka were added, with their names in Tamil letters, and the line for a district that was not heard was reworded | Actual result |
| On 10 December 2026, 23 lines were reworded for a polite, positive tone, and 6 price lines were added to this sheet (marked below). A Tamil speaker has not read them yet | Actual result |
| The word lists cover word endings, compound words and a few look-alike words, each with a test in `tests/test_router.py` | Actual result |
| A Tamil speaker has read and corrected every line | Not done yet. This sheet is for that |
| The browser hears these sentences correctly from a real voice | Not tested here. Use the listening check at `/check?lang=ta` |

Wording that no Tamil speaker has reviewed can sound stiff, bookish or wrong for
a district. Until a speaker has signed this sheet, the page keeps its note that the Tamil is unchecked.

## How to do the review (about 20 minutes)

1. Read each Tamil line aloud. It will be spoken to a farmer, so judge it by ear.
2. In the last column write OK, or the line as you would say it.
3. Put each correction into `krishi_voice/strings.py` (the one place every line lives), keeping the `{...}` blanks.
4. Run `python -m pytest -q`. One test checks that every language still has the same blanks.
5. When every line is OK, shorten `prototype_note` in `krishi_voice/strings.py` and fill in the box at the foot of this sheet.

## Lines the app speaks

Blanks such as `{district}` are filled in when the line is used. These lines are also shown on screen.

| # | Key | English | Tamil | Note | Reviewer: OK, or the correction |
|---|---|---|---|---|---|
| 1 | `ask_problem` | Tell me your problem. Say it, or type it in the box. | உங்கள் பிரச்சினையைச் சொல்லுங்கள். பேசுங்கள், அல்லது பெட்டியில் தட்டச்சு செய்யுங்கள். |  | |
| 2 | `another_question` | Do you have another question? | வேறு ஏதாவது கேள்வி இருக்கிறதா? |  | |
| 3 | `greeting` | Namaskara. | வணக்கம். |  | |
| 4 | `is_it_service` | Is this about {a}? Say yes or no. | இது {a} பற்றியதா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள். | Look closely. A service name is dropped in as it is, for example “இது சந்தை விலை பற்றியதா?”. Read it with each of the six names. | |
| 5 | `ask_crop` | Which crop? | எந்தப் பயிர்? |  | |
| 6 | `ask_district` | Which district are you in? Say the name with the word district. For example: Kolar district. | நீங்கள் எந்த மாவட்டத்தில் இருக்கிறீர்கள்? பெயருடன் மாவட்டம் என்று சேர்த்துச் சொல்லுங்கள். எடுத்துக்காட்டாக: கோலார் மாவட்டம். |  | |
| 7 | `which_district` | Did you say {a} or {b}? | நீங்கள் சொன்னது {a} அல்லது {b}? | Look closely. Is this how a person would ask “Did you say Mandya or Mysuru?” | |
| 8 | `which_service` | Is this about {a} or {b}? | இது {a} பற்றியதா, அல்லது {b} பற்றியதா? | Look closely, for the same reason: two service names are dropped in. | |
| 9 | `not_heard` | Please say it once more, from a quieter place if you can. | தயவுசெய்து மீண்டும் ஒருமுறை சொல்லுங்கள், முடிந்தால் அமைதியான இடத்திலிருந்து. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 10 | `say_again_slowly` | Please say it again, slowly. | தயவுசெய்து மெதுவாக மீண்டும் சொல்லுங்கள். |  | |
| 11 | `use_buttons` | Here is an easy way: please tap one of these buttons, or call the farmer helpline on {number}. They will be glad to help. | ஒரு எளிய வழி: தயவுசெய்து இவற்றில் ஒரு பட்டனை அழுத்துங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | Look closely. “{number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும்” keeps the number free of an ending, so a voice can read it. Does it sound natural?. Reworded on 10 December 2026 for a polite, positive tone |  |
| 12 | `other_language` | I work in Kannada, Hindi, Tamil and English for now. Please ask in one of them, or call the farmer helpline on {number}. | இப்போதைக்கு நான் கன்னடம், இந்தி, தமிழ், ஆங்கிலம் ஆகிய மொழிகளில் மட்டுமே வேலை செய்கிறேன். தயவுசெய்து அவற்றில் ஒன்றில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். |  | |
| 13 | `not_sure` | For the right answer to this, please call the farmer helpline on {number}. They will be glad to help. | இதற்குச் சரியான பதிலுக்கு, தயவுசெய்து {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 14 | `cannot_answer_crop` | I share only checked answers. For this question about {crop}, please call the farmer helpline on {number}. They will be glad to help. | நான் சரிபார்க்கப்பட்ட பதில்களை மட்டுமே சொல்வேன். {crop} பற்றிய இந்தக் கேள்விக்கு, தயவுசெய்து {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | New on 30 Nov. Said when a full question about a crop has no service that covers it, for example how to grow ragi. Look closely: it should say plainly that the app cannot answer, give the reason (no checked information), and not sound like a refusal to help.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 15 | `need_full_question` | Please tell me the full question, and I will find the right service for you. | தயவுசெய்து முழுக் கேள்வியையும் சொல்லுங்கள், உங்களுக்கான சரியான சேவையைக் கண்டுபிடித்துத் தருகிறேன். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 16 | `check` | I understood this: {question}. Is that right? Say yes or no. | நான் புரிந்துகொண்டது: {question}. இது சரியா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள். |  | |
| 17 | `check_no` | Thank you for telling me. Please say your question again, with the name of the crop and the district. | சொன்னதற்கு நன்றி. தயவுசெய்து உங்கள் கேள்வியைப் பயிர் மற்றும் மாவட்டத்தின் பெயருடன் மீண்டும் சொல்லுங்கள். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 18 | `q_weather_week` | you want the rain forecast for {district} district for the coming days | உங்களுக்கு {district} மாவட்டத்தின் வரும் நாட்களுக்கான மழை முன்னறிவிப்பு வேண்டும் |  | |
| 19 | `q_weather_tomorrow` | you want tomorrow's rain forecast for {district} district | உங்களுக்கு {district} மாவட்டத்தின் நாளைய மழை முன்னறிவிப்பு வேண்டும் |  | |
| 20 | `q_price` | you want the mandi price of {crop} in {district} district | உங்களுக்கு {district} மாவட்டத்தில் {crop} சந்தை விலை வேண்டும் |  | |
| 21 | `q_pest_crop` | your {crop} crop has a pest or disease problem | உங்கள் {crop} பயிரில் பூச்சி அல்லது நோய் பிரச்சனை உள்ளது |  | |
| 22 | `q_pest` | your crop has a pest or disease problem | உங்கள் பயிரில் பூச்சி அல்லது நோய் பிரச்சனை உள்ளது |  | |
| 23 | `q_insurance` | your question is about crop insurance | உங்கள் கேள்வி பயிர் காப்பீடு பற்றியது |  | |
| 24 | `q_pmkisan` | your question is about PM-KISAN payments | உங்கள் கேள்வி பிஎம் கிசான் தொகை பற்றியது |  | |
| 25 | `q_helpline` | you want the farmer helpline number | உங்களுக்கு விவசாயி உதவி எண் வேண்டும் |  | |
| 26 | `cannot_answer_topic` | I share only checked answers. For questions about {topic}, please call the farmer helpline on {number}. They will be glad to help. | நான் சரிபார்க்கப்பட்ட பதில்களை மட்டுமே சொல்வேன். {topic} பற்றிய கேள்விகளுக்கு, தயவுசெய்து {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 27 | `crop_not_known` | Please tell me the name of the crop once more. For example: {names}. | தயவுசெய்து பயிரின் பெயரை மீண்டும் ஒருமுறை சொல்லுங்கள். எடுத்துக்காட்டாக: {names}. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 28 | `district_not_known` | Please tell me the district once more, or tap it in the list. | தயவுசெய்து மாவட்டத்தின் பெயரை மீண்டும் ஒருமுறை சொல்லுங்கள், அல்லது பட்டியலில் அதைத் தொடுங்கள். | Changed on 30 Nov. The app used to read out the districts it knows. With 31 districts that is too long to say, so it now asks again and offers them as buttons.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 29 | `weather_week` | {district}, next {days} days: rain is forecast on {rain_days} of them, about {mm} millimetres in total. The wettest day is {wet_day}. | {district}: அடுத்த {days} நாட்களில் {rain_days} நாள் மழை பெய்யும் என்று முன்னறிவிப்பு உள்ளது, மொத்தம் சுமார் {mm} மில்லிமீட்டர். அதிக மழை {wet_day} அன்று. | Look closely. The longest spoken line. Read it aloud with numbers in it. | |
| 30 | `weather_dry` | {district}: no rain is forecast in the next {days} days. | {district}: அடுத்த {days} நாட்களில் மழை பெய்யும் என்ற முன்னறிவிப்பு இல்லை. |  | |
| 31 | `weather_tomorrow` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. Chance of rain: {chance} percent. | {district}, நாளை, {date}: சுமார் {mm} மில்லிமீட்டர் மழை பெய்யும் என்று முன்னறிவிப்பு உள்ளது. மழைக்கான வாய்ப்பு: {chance} சதவீதம். |  | |
| 32 | `weather_unavailable` | The weather forecast is not available just now. Please ask again in a little while. | வானிலை முன்னறிவிப்பு இப்போது கிடைக்கவில்லை. தயவுசெய்து சிறிது நேரம் கழித்து மீண்டும் கேளுங்கள். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 33 | `weather_tomorrow_no_chance` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. | {district}, நாளை, {date}: சுமார் {mm} மில்லிமீட்டர் மழை பெய்யும் என்று முன்னறிவிப்பு உள்ளது. |  | |
| 34 | `weather_source` | Open-Meteo forecast | ஓபன்-மீட்டியோ முன்னறிவிப்பு | Look closely. Is this how Open-Meteo should be written in Tamil? | |
| 35 | `pest_advice` | This is a pest or disease question. Please do not spray anything yet. Show a plant to your Raitha Samparka Kendra or agriculture office today. They will tell you the right medicine and dose. | இது பூச்சி அல்லது நோய் பற்றிய கேள்வி. தயவுசெய்து இப்போது எதையும் தெளிக்க வேண்டாம். இன்றே ஒரு செடியை உங்கள் ரைத சம்பர்க கேந்திரா அல்லது வேளாண்மை அலுவலகத்தில் காட்டுங்கள். சரியான மருந்தையும் அளவையும் அவர்கள் சொல்வார்கள். | Look closely. Is “ரைத சம்பர்க கேந்திரா” how a Tamil speaker in Karnataka would say Raitha Samparka Kendra? And வேளாண்மை அலுவலகம் for “agriculture office”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 36 | `pest_no_dose` | For your safety, please take the medicine name and dose only from them. | உங்கள் பாதுகாப்புக்காக, தயவுசெய்து மருந்தின் பெயரையும் அளவையும் அவர்களிடமிருந்து மட்டுமே பெறுங்கள். | Look closely. பூச்சிக்கொல்லி for “pesticide”, அளவு for “dose”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 37 | `pest_source` | fixed safety advice in this app, not a diagnosis | இந்த ஆப்பில் உள்ள நிலையான பாதுகாப்பு அறிவுரை, இது நோய் கண்டறிதல் அல்ல |  | |
| 38 | `insurance_context` | Your last question was about crop damage, so I take this as a claim for that damage. | உங்கள் முந்தைய கேள்வி பயிர் சேதம் பற்றியது, அதனால் இதை அந்தச் சேதத்திற்கான கிளைம் என்று எடுத்துக்கொள்கிறேன். | Look closely. கிளைம் is used for “claim”, as it is spoken. Or கோரிக்கை? | |
| 39 | `insurance_advice` | Crop insurance claims go through your bank or agriculture office. Please report the loss to them as soon as you can, and they will help you with the claim. | பயிர் காப்பீட்டு கிளைம் உங்கள் வங்கி அல்லது வேளாண்மை அலுவலகம் மூலம் நடக்கிறது. தயவுசெய்து இழப்பை முடிந்தவரை விரைவில் அவர்களிடம் தெரிவியுங்கள், கிளைம் செய்ய அவர்கள் உதவுவார்கள். | Look closely. பாலிசி for “policy”, இழப்பு for “loss”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 40 | `pmkisan_advice` | You can check your PM-KISAN payment status on the PM-KISAN portal with your registered mobile number, or ask at your Raitha Samparka Kendra. They will be glad to help. | உங்கள் பிஎம் கிசான் பணத்தின் நிலையைப் பதிவு செய்த மொபைல் எண்ணைக் கொண்டு பிஎம் கிசான் போர்ட்டலில் பார்க்கலாம், அல்லது உங்கள் ரைத சம்பர்க கேந்திராவில் கேளுங்கள். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | Look closely. லாகின், போர்ட்டல்: are these the words farmers hear?. Reworded on 10 December 2026 for a polite, positive tone |  |
| 41 | `directory_source` | service directory in this app, not live data | இந்த ஆப்பில் உள்ள சேவைப் பட்டியல், இது நேரடித் தகவல் அல்ல |  | |
| 42 | `helpline_advice` | The Kisan Call Centre is a free helpline for farmers. The number is {number}. | கிசான் கால் சென்டர் விவசாயிகளுக்கான இலவச உதவி எண். எண்: {number}. |  | |
| 43 | `price_found` | {crop} in {market} market: {price} rupees per quintal, reported on {date}. | {market} சந்தையில் {crop}: ஒரு குவிண்டாலுக்கு {price} ரூபாய், {date} அன்று பதிவான விலை. | Look closely. குவிண்டாலுக்கு: is this the word used at the market? | |
| 44 | `price_old` | The latest {crop} price for {market} market is {price} rupees per quintal, from {date}. | {market} சந்தையில் {crop}: சமீபத்திய விலை ஒரு குவிண்டாலுக்கு {price} ரூபாய், {date} அன்று பதிவானது. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 45 | `price_none` | There is no price report for this crop and market yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | இந்தப் பயிருக்கும் சந்தைக்கும் விலை அறிக்கை இன்னும் வரவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் ஏபிஎம்சி சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 46 | `price_no_file` | Prices are not loaded in this prototype yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | இந்த முன்மாதிரியில் விலைகள் இன்னும் சேர்க்கப்படவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் ஏபிஎம்சி சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | Look closely. முன்மாதிரி for “prototype” and கோப்பு for “file”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 47 | `mandi_one` | {crop} at {market} in {district} district on {date}: the usual price was {modal} rupees a quintal. Lowest {low}, highest {high}. | {date} அன்று {district} மாவட்டத்தின் {market} சந்தையில் {crop}: வழக்கமான விலை ஒரு குவிண்டாலுக்கு {modal} ரூபாய். குறைந்தது {low}, அதிகபட்சம் {high}. |  | |
| 48 | `mandi_many` | {count} price reports for {crop} in {district} district on {date}. The usual price ran from {from_price} rupees a quintal at {from_market} to {to_price} rupees at {to_market}. Prices differ by variety and market. The list is on the screen. | {date} அன்று {district} மாவட்டத்தில் {crop} க்கு {count} விலைப் பதிவுகள் உள்ளன. வழக்கமான விலை {from_market} சந்தையில் ஒரு குவிண்டாலுக்கு {from_price} ரூபாய் முதல் {to_market} சந்தையில் {to_price} ரூபாய் வரை இருந்தது. ரகத்தையும் சந்தையையும் பொறுத்து விலை மாறும். பட்டியல் திரையில் உள்ளது. |  | |
| 49 | `mandi_yesterday` | This is yesterday's price. | இது நேற்றைய விலை. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 50 | `mandi_days_old` | This price was reported {days} days ago. | இந்த விலை {days} நாட்களுக்கு முன்பு பதிவானது. | Reworded on 10 December 2026 for a polite, positive tone |  |
| 51 | `mandi_source` | AGMARKNET through data.gov.in, prices reported for {date} | அக்மார்க்நெட் (data.gov.in வழியாக), {date} அன்று பதிவான விலை |  | |
| 52 | `price_source` | price file supplied by the app owner, row dated {date} | ஆப் உரிமையாளர் கொடுத்த விலைக் கோப்பு, {date} தேதியிட்ட வரி |  | |
| 53 | `source_line` | Source: {source}, {time} | மூலம்: {source}, {time} | Look closely. மூலம் is used for “Source”. It can also mean “through”. | |
| 54 | `source_spoken` | Source: {source}. | மூலம்: {source}. |  | |
| 55 | `no_source` | no checked source for this yet | இதற்குச் சரிபார்க்கப்பட்ட மூலம் இன்னும் இல்லை | Reworded on 10 December 2026 for a polite, positive tone |  |
| 56 | `sell_name` | Selling nearby | அருகில் விற்பனை |  | |
| 57 | `sell_price_kg` | {n} rupees a kilo | கிலோ {n} ரூபாய் |  | |
| 58 | `sell_price_dozen` | {n} rupees a dozen | டஜன் {n} ரூபாய் |  | |
| 59 | `sell_price_each` | {n} rupees each | ஒன்று {n} ரூபாய் |  | |
| 60 | `sell_price_plain` | {n} rupees | {n} ரூபாய் |  | |
| 61 | `amount_kg` | {n} kg | {n} கிலோ |  | |
| 62 | `amount_dozen` | {n} dozen | {n} டஜன் |  | |
| 63 | `sell_with_stock` | {price}, {amount} in all | {price}, மொத்தம் {amount} |  | |
| 64 | `sell_price_none` | without a price | விலை இல்லாமல் |  | |
| 65 | `sell_check` | I understood this: you are selling {item}, {price}. Shall I show this to buyers nearby, with the place where you are now, until {time}? Say yes or no. | நான் புரிந்துகொண்டது: நீங்கள் {item} விற்கிறீர்கள், {price}. இதை, நீங்கள் இப்போது இருக்கும் இடத்துடன், அருகிலுள்ள வாங்குபவர்களுக்கு {time} வரை காட்டட்டுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள். |  | |
| 66 | `sell_yes_or_no` | Please say yes or no. | தயவுசெய்து ஆம் அல்லது இல்லை என்று சொல்லுங்கள். |  | |
| 67 | `sell_no_place` | To show you to buyers nearby, the app needs your location. Please allow location on this phone, then say yes again. | அருகிலுள்ள வாங்குபவர்களுக்கு உங்களைக் காட்ட உங்கள் இருப்பிடம் தேவை. தயவுசெய்து இந்த ஃபோனில் இருப்பிட அனுமதி கொடுங்கள், பிறகு மீண்டும் ஆம் என்று சொல்லுங்கள். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 68 | `sell_listed` | Done. Buyers within {km} km can now see this: {item}, {price}, at the place where you are, until {time}. | ஆயிற்று. {km} கி.மீ.க்குள் உள்ள வாங்குபவர்கள் இப்போது இதைப் பார்க்கலாம்: {item}, {price}, நீங்கள் இருக்கும் இடம், {time} வரை. |  | |
| 69 | `sell_after` | To change it, say it again. To stop, press Stop showing me. | மாற்ற மீண்டும் சொல்லுங்கள். நிறுத்த என்னைக் காட்ட வேண்டாம் என்பதை அழுத்துங்கள். |  | |
| 70 | `sell_stop` | Stop showing me | என்னைக் காட்ட வேண்டாம் |  | |
| 71 | `sell_stopped` | You are no longer shown to buyers. | இனி நீங்கள் வாங்குபவர்களுக்குக் காட்டப்பட மாட்டீர்கள். |  | |
| 72 | `sell_nothing_to_stop` | Nothing of yours is being shown to buyers. | உங்களுடைய எதுவும் வாங்குபவர்களுக்குக் காட்டப்படவில்லை. |  | |
| 73 | `sell_dropped` | All right. Nothing was shown to anyone. Say it again when you are ready. | சரி. யாருக்கும் எதுவும் காட்டப்படவில்லை. தயாரானதும் மீண்டும் சொல்லுங்கள். |  | |
| 74 | `sell_what` | Please tell me what you are selling, in one sentence. For example: I am selling pineapple, 40 rupees each. | தயவுசெய்து நீங்கள் என்ன விற்கிறீர்கள் என்று ஒரே வாக்கியத்தில் சொல்லுங்கள். உதாரணமாக: நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 75 | `sell_one_item` | One at a time, please. Say one item and its price. | தயவுசெய்து ஒவ்வொன்றாகச் சொல்லுங்கள். ஒரு பொருளையும் அதன் விலையையும் சொல்லுங்கள். |  | |
| 76 | `sell_source` | your own words, said back to you and confirmed by you. The app has not checked the produce or the price | உங்கள் சொந்த வார்த்தைகள், திரும்பச் சொல்லி நீங்கள் உறுதி செய்தவை. ஆப் பொருளையோ விலையையோ சரிபார்க்கவில்லை |  | |
| 77 | `sell_share` | {item} for sale, {price}. The seller is here until {time}: {link} | {item} விற்பனைக்கு, {price}. விற்பவர் {time} வரை இங்கே இருக்கிறார்: {link} |  | |
| 78 | `near_m` | about {n} m | சுமார் {n} மீட்டர் |  | |
| 79 | `near_km` | about {n} km | சுமார் {n} கி.மீ |  | |
| 80 | `near_away` | {distance} from you | உங்களிடமிருந்து {distance} |  | |
| 81 | `near_listed` | Said by the seller at {time}. Here until {until}. | விற்பவர் {time} மணிக்குச் சொன்னது. {until} வரை இங்கே. |  | |
| 82 | `near_lead` | Small businesses that said, in the last {hours} hours, that they are selling fresh fruits, vegetables or flowers within {km} km of you. | கடந்த {hours} மணி நேரத்தில், உங்களிடமிருந்து {km} கி.மீ.க்குள் புதிய பழம், காய்கறி அல்லது பூ விற்பதாகச் சொன்ன சிறு வியாபாரிகள். |  | |
| 83 | `near_none` | No seller has listed anything within {km} km of you in the last {hours} hours. | கடந்த {hours} மணி நேரத்தில் உங்களிடமிருந்து {km} கி.மீ.க்குள் யாரும் எதையும் பட்டியலிடவில்லை. |  | |
| 84 | `near_none_item` | No seller within {km} km of you has listed {item}. | உங்களிடமிருந்து {km} கி.மீ.க்குள் யாரும் {item} பட்டியலிடவில்லை. |  | |
| 85 | `near_unknown` | That item is not on the list, so every seller near you is shown. | அந்தப் பொருள் பட்டியலில் இல்லை, அதனால் அருகிலுள்ள எல்லோரும் காட்டப்படுகிறார்கள். |  | |
| 86 | `ask_code` | Your code is {code}. The seller hands the item to the person who says it. | உங்கள் குறியீடு {code}. இதைச் சொல்பவரிடம் விற்பவர் பொருளைக் கொடுப்பார். |  | |
| 87 | `ask_note` | Pick up {item} from the seller at this place: {link} Say the code {code} to the seller. Look at it first. If it is not good, do not take it. | இந்த இடத்தில் உள்ள விற்பவரிடமிருந்து {item} எடுத்து வாருங்கள்: {link} விற்பவரிடம் {code} என்ற குறியீட்டைச் சொல்லுங்கள். முதலில் பொருளைப் பாருங்கள். நன்றாக இல்லையென்றால் எடுக்க வேண்டாம். |  | |
| 88 | `ask_wait` | Asked: {item}, {amount}. Waiting for the seller to say yes. | கேட்கப்பட்டது: {item}, {amount}. விற்பவர் ஆம் என்று சொல்லக் காத்திருக்கிறது. |  | |
| 89 | `ask_wait_plain` | Asked: {item}. Waiting for the seller to say yes. | கேட்கப்பட்டது: {item}. விற்பவர் ஆம் என்று சொல்லக் காத்திருக்கிறது. |  | |
| 90 | `ask_declined` | The seller cannot keep {item} for you now. Nothing is booked. | விற்பவரால் இப்போது {item} வைத்திருக்க முடியாது. எதுவும் பதிவு செய்யப்படவில்லை. |  | |
| 91 | `ask_gone` | This seller is no longer listed, so the code no longer works. | இந்த விற்பனையாளர் இப்போது பட்டியலில் இல்லை, அதனால் குறியீடு வேலை செய்யாது. |  | |
| 92 | `ask_done_taken` | Marked as picked up. The seller has been told. | எடுக்கப்பட்டதாகக் குறிக்கப்பட்டது. விற்பவருக்குத் தெரிவிக்கப்பட்டது. |  | |
| 93 | `ask_done_refused` | Marked as not taken because the quality was not good. The seller has been told. | தரம் சரியில்லாததால் எடுக்கப்படவில்லை என்று குறிக்கப்பட்டது. விற்பவருக்குத் தெரிவிக்கப்பட்டது. |  | |
| 94 | `ask_done_cancelled` | The seller has been told that nobody is coming for this. | இதற்காக யாரும் வரவில்லை என்று விற்பவருக்குத் தெரிவிக்கப்பட்டது. |  | |
| 95 | `sell_ask_request` | A buyer asks for {item}, {amount}. Can you keep it? Say yes or no. | ஒரு வாங்குபவர் {item}, {amount} கேட்கிறார். வைத்திருக்க முடியுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள். |  | |
| 96 | `sell_ask_request_plain` | A buyer asks for {item}. Can you keep it? Say yes or no. | ஒரு வாங்குபவர் {item} கேட்கிறார். வைத்திருக்க முடியுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள். |  | |
| 97 | `sell_keep_yes` | Kept: {item}, {amount}. The code is {code}. Hand it over to the person who says this code. | வைக்கப்பட்டது: {item}, {amount}. குறியீடு {code}. இந்தக் குறியீட்டைச் சொல்பவரிடம் கொடுங்கள். |  | |
| 98 | `sell_keep_yes_plain` | Kept: {item}. The code is {code}. Hand it over to the person who says this code. | வைக்கப்பட்டது: {item}. குறியீடு {code}. இந்தக் குறியீட்டைச் சொல்பவரிடம் கொடுங்கள். |  | |
| 99 | `sell_keep_no` | All right. The buyer is told that you cannot keep {item}. No code was given. | சரி. உங்களால் {item} வைத்திருக்க முடியாது என்று வாங்குபவருக்குத் தெரிவிக்கப்பட்டது. குறியீடு தரப்படவில்லை. |  | |
| 100 | `sell_ask_declined` | You said no to a buyer who asked for {item}. | {item} கேட்ட ஒரு வாங்குபவருக்கு நீங்கள் இல்லை என்றீர்கள். |  | |
| 101 | `sell_ask_none` | No buyer is waiting for an answer now. | இப்போது எந்த வாங்குபவரும் பதிலுக்காகக் காத்திருக்கவில்லை. |  | |
| 102 | `sell_ask_self` | A buyer is coming for {item}. The code is {code}. | ஒரு வாங்குபவர் {item} வாங்க வருகிறார். குறியீடு {code}. |  | |
| 103 | `sell_ask_sent` | A buyer is sending someone to pick up {item}. Give it to the person who says the code {code}. | ஒரு வாங்குபவர் {item} எடுத்துச் செல்ல ஒருவரை அனுப்புகிறார். {code} என்ற குறியீட்டைச் சொல்பவரிடம் கொடுங்கள். |  | |
| 104 | `sell_ask_taken` | Code {code}: {item} was picked up. | குறியீடு {code}: {item} எடுத்துச் செல்லப்பட்டது. |  | |
| 105 | `sell_ask_refused` | Code {code}: {item} was not taken. The person who came said the quality was not good. | குறியீடு {code}: {item} எடுக்கப்படவில்லை. வந்தவர் தரம் சரியில்லை என்றார். |  | |
| 106 | `sell_ask_cancelled` | Code {code}: nobody is coming for {item} after all. | குறியீடு {code}: {item} வாங்க யாரும் வரவில்லை. |  | |
| 107 | `sell_ask_away` | {distance} away | {distance} தொலைவில் |  | |
| 108 | `yes` | Yes | ஆம் |  | |
| 109 | `no` | No | இல்லை |  | |
| 110 | `price_none_named` | There is no {crop} price report for {district} district yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | {district} மாவட்டத்திற்கு {crop} விலை அறிக்கை இன்னும் வரவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் ஏபிஎம்சி சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | New on 10 December 2026 | |
| 111 | `price_none_live` | data.gov.in has no {crop} price for {district} district, or any other Karnataka district, in the last {days} days. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | கடந்த {days} நாட்களில் data.gov.in-இல் {district} மாவட்டத்திற்கோ கர்நாடகாவின் வேறு எந்த மாவட்டத்திற்கோ {crop} விலை வரவில்லை. இன்றைய விலைக்கு, தயவுசெய்து உங்கள் ஏபிஎம்சி சந்தையில் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | New on 10 December 2026 | |
| 112 | `price_service_down` | data.gov.in is not answering just now. Please ask again in a few minutes, or call the farmer helpline on {number}. They will be glad to help. | data.gov.in இப்போது பதில் தரவில்லை. தயவுசெய்து சில நிமிடங்கள் கழித்து மீண்டும் கேளுங்கள், அல்லது {number} என்ற விவசாயி உதவி எண்ணை அழைக்கவும். அவர்கள் மகிழ்ச்சியுடன் உதவுவார்கள். | New on 10 December 2026 | |
| 113 | `price_none_here` | There is no {crop} price for {district} district yet, so here is the nearest one. | {district} மாவட்டத்திற்கு {crop} விலை இன்னும் வரவில்லை, அதனால் அருகிலுள்ள விலையைச் சொல்கிறேன். | New on 10 December 2026 | |
| 114 | `price_nearest` | It comes from {near} district, about {km} km away. | இது சுமார் {km} கி.மீ. தொலைவில் உள்ள {near} மாவட்டத்தின் விலை. | New on 10 December 2026 | |
| 115 | `price_none_here_live` | data.gov.in has no {crop} price for {district} district in the last {days} days, so here is the nearest one. | கடந்த {days} நாட்களில் data.gov.in-இல் {district} மாவட்டத்திற்கு {crop} விலை வரவில்லை, அதனால் அருகிலுள்ள விலையைச் சொல்கிறேன். | New on 10 December 2026 | |

## Labels on the page

Shown, not spoken.

| # | Key | English | Tamil | Note | Reviewer: OK, or the correction |
|---|---|---|---|---|---|
| 1 | `title` | Krishi Voice | கிருஷி வாய்ஸ் | The app's name, Krishi Voice, in Tamil letters. | |
| 2 | `tagline` | Ask about your farm by speaking. I take you to the right service. | உங்கள் விவசாயக் கேள்வியைப் பேசிக் கேளுங்கள். சரியான சேவைக்கு நான் அழைத்துச் செல்கிறேன். |  | |
| 3 | `mic_idle` | Press and speak | அழுத்திப் பேசுங்கள் |  | |
| 4 | `mic_listening` | Listening. Press to stop | கேட்கிறேன். நிறுத்த அழுத்துங்கள் |  | |
| 5 | `mic_thinking` | One moment | ஒரு நிமிடம் |  | |
| 6 | `mic_missing` | This browser cannot listen. Use the box below with a voice keyboard such as Wispr Flow, or open this page in Chrome. | இந்த உலாவியால் கேட்க முடியாது. கீழே உள்ள பெட்டியில் விஸ்பர் ஃப்ளோ போன்ற குரல் விசைப்பலகையைப் பயன்படுத்துங்கள், அல்லது இந்தப் பக்கத்தை குரோமில் திறக்கவும். | Look closely. உலாவி for “browser”, குரல் விசைப்பலகை for “voice keyboard”. | |
| 7 | `mic_blocked` | The microphone is blocked. Allow it in the browser, or use the box below. | மைக்ரோஃபோன் தடுக்கப்பட்டுள்ளது. உலாவியில் அனுமதி கொடுங்கள், அல்லது கீழே உள்ள பெட்டியைப் பயன்படுத்துங்கள். |  | |
| 8 | `mic_network` | Listening needs the internet and I cannot reach it. Use the box below. | கேட்பதற்கு இணையம் தேவை, அது இப்போது கிடைக்கவில்லை. கீழே உள்ள பெட்டியைப் பயன்படுத்துங்கள். |  | |
| 9 | `flow_hint` | Using Wispr Flow? Put the cursor in the box and dictate. Your words are sent on their own. | Wispr Flow பயன்படுத்துகிறீர்களா? கர்சரை இந்தப் பெட்டியில் வைத்துப் பேசுங்கள். உங்கள் சொற்கள் தானாக அனுப்பப்படும். |  | |
| 10 | `flow_ears` | The microphone button listens through Wispr Flow. | மைக் பொத்தான் Wispr Flow வழியாகக் கேட்கிறது. |  | |
| 11 | `flow_down` | Wispr Flow could not be reached, so I am listening with the browser. Please press and speak again. | Wispr Flow-ஐ அணுக முடியவில்லை, அதனால் உலாவி வழியாகக் கேட்கிறேன். தயவுசெய்து மீண்டும் அழுத்திப் பேசுங்கள். |  | |
| 12 | `rows_market` | Market | சந்தை |  | |
| 13 | `rows_variety` | Variety | ரகம் |  | |
| 14 | `rows_low` | Lowest | குறைந்தது |  | |
| 15 | `rows_high` | Highest | அதிகபட்சம் |  | |
| 16 | `rows_usual` | Usual price | வழக்கமான விலை |  | |
| 17 | `rows_unit` | Rupees per quintal | ஒரு குவிண்டாலுக்கு ரூபாய் |  | |
| 18 | `box_label` | What I heard. You can also type or dictate here. | எனக்குக் கேட்டது. இங்கே தட்டச்சு செய்யலாம், அல்லது குரலால் எழுதலாம். |  | |
| 19 | `send` | Ask | கேளுங்கள் | The Ask button. It can also mean “listen”. | |
| 20 | `you_said` | You said | நீங்கள் சொன்னது |  | |
| 21 | `play_again` | Play again | மீண்டும் ஒலிக்க | Look closely. மீண்டும் ஒலிக்க is used so that it differs from கேளுங்கள், the Ask button. | |
| 22 | `start_over` | Start over | முதலிலிருந்து தொடங்குங்கள் |  | |
| 23 | `call_helpline` | Call the farmer helpline | விவசாயி உதவி எண்ணை அழைக்கவும் |  | |
| 24 | `no_own_voice` | This device has no voice for this language, so the answer is read in English. | இந்தச் சாதனத்தில் தமிழ்க் குரல் இல்லை, அதனால் பதில் ஆங்கிலத்தில் படிக்கப்படுகிறது. | Shown when the device has no Tamil voice. | |
| 25 | `no_voice` | This device cannot read answers aloud. Please read the answer on the screen. | இந்தச் சாதனத்தால் பதிலை உரக்கப் படிக்க முடியாது. தயவுசெய்து திரையில் உள்ள பதிலைப் படியுங்கள். |  | |
| 26 | `server_down` | The app is not reachable just now. Please try again in a moment. | ஆப் இப்போது கிடைக்கவில்லை. தயவுசெய்து சிறிது நேரத்தில் மீண்டும் முயற்சிக்கவும். | Reworded on 10 December 2026 for a polite, positive tone |  |
| 27 | `test_log` | Test log | சோதனைப் பதிவு |  | |
| 28 | `analysis_link` | Backend analysis | பின்புலப் பகுப்பாய்வு |  | |
| 29 | `how_decided` | How it decided | எப்படி முடிவு செய்தது? | The label of the link that opens judge mode. | |
| 30 | `remembered` | I remember | எனக்கு நினைவிருப்பது |  | |
| 31 | `can_ask` | You can ask about | இவற்றைப் பற்றிக் கேட்கலாம் |  | |
| 32 | `prototype_note` | Prototype. The Kannada, Hindi and Tamil text has not yet been checked by speakers of those languages. | இது முன்மாதிரி. தமிழ் உரையைத் தமிழ் அறிந்தவர் இன்னும் சரிபார்க்கவில்லை. | Shorten to “இது முன்மாதிரி.” once this review is done. | |
| 33 | `share` | Send to buyers | வாங்குபவர்களுக்கு அனுப்புங்கள் |  | |
| 34 | `share_copied` | Copied. Paste it in your group. | நகலெடுக்கப்பட்டது. உங்கள் குழுவில் ஒட்டுங்கள். |  | |
| 35 | `sell_hint` | Selling today? Say: I am selling pineapple, 40 rupees each. | இன்று விற்கிறீர்களா? இப்படிச் சொல்லுங்கள்: நான் அன்னாசி விற்கிறேன், ஒன்று 40 ரூபாய். |  | |
| 36 | `near_link` | Sellers near me | என் அருகிலுள்ள விற்பனையாளர்கள் |  | |
| 37 | `near_title` | Sellers near you | உங்கள் அருகிலுள்ள விற்பனையாளர்கள் |  | |
| 38 | `near_find` | Show sellers near me | என் அருகில் உள்ளவர்களைக் காட்டு |  | |
| 39 | `near_looking` | What are you looking for? Type or dictate, for example pineapple | என்ன வேண்டும்? தட்டச்சு செய்யுங்கள் அல்லது சொல்லுங்கள், உதாரணமாக அன்னாசி |  | |
| 40 | `near_walk` | Walk there | அங்கே நடந்து செல்லுங்கள் |  | |
| 41 | `near_rough` | The seller's place is rough | விற்பவரின் இடம் தோராயமானது |  | |
| 42 | `near_note` | Each line is the seller's own words. Krishi Voice has not checked the produce or the price. Your place is used to work out the distance and is not kept. | ஒவ்வொரு வரியும் விற்பவரின் சொந்த வார்த்தைகள். ஆப் பொருளையோ விலையையோ சரிபார்க்கவில்லை. உங்கள் இடம் தூரத்தைக் கணக்கிட மட்டுமே பயன்படுகிறது, சேமிக்கப்படுவதில்லை. |  | |
| 43 | `near_no_place` | This page needs your location to work out who is near. Allow location and press the button again. | அருகில் யார் இருக்கிறார்கள் என்று அறிய இந்தப் பக்கத்திற்கு உங்கள் இருப்பிடம் தேவை. அனுமதி கொடுத்து பட்டனை மீண்டும் அழுத்துங்கள். |  | |
| 44 | `near_down` | The server cannot be reached. Trying again. | சர்வரை அடைய முடியவில்லை. மீண்டும் முயல்கிறது. |  | |
| 45 | `near_sell` | Selling something? Say it here | ஏதாவது விற்க வேண்டுமா? இங்கே சொல்லுங்கள் |  | |
| 46 | `near_keep` | I am coming. Keep it for me | நான் வருகிறேன். எனக்காக வையுங்கள் |  | |
| 47 | `near_send` | Send someone to pick it up | எடுத்து வர ஒருவரை அனுப்ப |  | |
| 48 | `near_amount` | How much? For example 5 | எவ்வளவு வேண்டும்? உதாரணம் 5 |  | |
| 49 | `near_copy` | Copy the note for the rider | ரைடருக்கான குறிப்பை நகலெடு |  | |
| 50 | `near_copied` | Copied | நகலெடுக்கப்பட்டது |  | |
| 51 | `near_rider_note` | Krishi Voice does not book or pay a rider. Book one in the parcel app you already use, and paste this note for the rider. | இந்த ஆப் ரைடரைப் பதிவு செய்யாது, பணமும் செலுத்தாது. நீங்கள் பயன்படுத்தும் பார்சல் ஆப்பில் பதிவு செய்து, இந்தக் குறிப்பை ரைடருக்காக ஒட்டுங்கள். |  | |
| 52 | `near_taken` | Picked up | எடுக்கப்பட்டது |  | |
| 53 | `near_refused` | Not taken: the quality was not good | எடுக்கவில்லை: தரம் சரியில்லை |  | |
| 54 | `near_cancel` | Nobody is coming | யாரும் வரவில்லை |  | |
| 55 | `near_private` | No name and no phone number is asked for. The seller is told only the code. | பெயரோ ஃபோன் எண்ணோ கேட்கப்படுவதில்லை. விற்பவருக்குக் குறியீடு மட்டுமே தெரிவிக்கப்படும். |  | |
| 56 | `stall_asks` | Buyers who have asked | கேட்டுள்ள வாங்குபவர்கள் |  | |

## Names

| Kind | English | Tamil | Other forms the app also accepts | Reviewer: OK, or the correction |
|---|---|---|---|---|
| Service | Weather and rain | வானிலை மற்றும் மழை | | |
| Service | Pest and disease advisory | பூச்சி மற்றும் நோய் ஆலோசனை | | |
| Service | Mandi price | சந்தை விலை | | |
| Service | Crop insurance | பயிர் காப்பீடு | | |
| Service | PM-KISAN payments | பிஎம் கிசான் பணம் | | |
| Service | Farmer helpline | விவசாயி உதவி எண் | | |
| District | Tumakuru | தும்கூர் | தும்கூர, துமகூர, தும்குர, துமகுர, டும்கூர, tumkur, tumakuru | |
| District | Kolar | கோலார் | கோலார, kolar, kolara | |
| District | Mandya | மண்டியா | மண்டியா, மாண்டியா, மண்ட்யா, மாண்ட்யா, mandya | |
| District | Mysuru | மைசூர் | மைசூர, மைசுர, mysore, mysuru | |
| District | Bengaluru Urban | பெங்களூரு நகரம் | பெங்களூர, பெங்களுர, பங்களூர, bangalore, bengaluru | |
| District | Hassan | ஹாசன் | ஹாசன, ஹாஸன, ஹசன, hassan | |
| District | Belagavi | பெலகாவி | பெலகாவி, பெல்காவி, பெளகாவி, பெல்காம, பெலகாம, belgaum, belagavi | |
| District | Dharwad | தார்வாட் | தார்வாட, தார்வார, தாரவாட, dharwad, dharwar | |
| District | Ballari | பல்லாரி | பல்லாரி, பெல்லாரி, பள்ளாரி, பெள்ளாரி, bellary, ballari | |
| District | Kalaburagi | கலபுரகி | கலபுரகி, கலபுர்கி, கல்புர்கி, கலபுராகி, குல்பர்க, gulbarga, kalaburagi | |
| District | Shivamogga | சிவமொக்கா | சிவமொக்க, ஷிவமொக்க, சிவமோக்க, ஷிவமோக்க, ஷிமோக, சிமோக, ஷிவமோக, சிவமோக, shimoga, shivamogga | |
| District | Davanagere | தாவணகெரே | தாவணகெர, தாவணகர, தாவண்கெர, தாவண்கர, தாவங்கெர, தாவணகிரி, davangere, davanagere | |
| District | Bagalkote | பாகல்கோட் | பாகல்கோட, பகல்கோட, bagalkote, bagalkot | |
| District | Bengaluru North | பெங்களூரு வடக்கு | பெங்களூரு வடக்க, பெங்களூர் வடக்க, பெங்களூரு ஊரக, பெங்களூர் ஊரக, பெங்களூரு கிராமப்புற, பெங்களூர் கிராமப்புற, தொட்டபள்ளாப, தொட்டபல்லாப, bengaluru north, bangalore north, bengaluru rural, bangalore rural, doddaballapura, doddaballapur | |
| District | Bengaluru South | பெங்களூரு தெற்கு | பெங்களூரு தெற்க, பெங்களூர் தெற்க, ராமநகர, இராமநகர, bengaluru south, bangalore south, ramanagara, ramanagar, ramanagaram | |
| District | Bidar | பீதர் | பீதர, பிதர, பீடார, bidar | |
| District | Chamarajanagara | சாமராஜநகர் | சாமராஜநகர, சாம்ராஜ்நகர, சாமராஜ்நகர, சாம்ராஜநகர, chamarajanagara, chamarajanagar, chamrajnagar, chamarajnagar | |
| District | Chikkaballapura | சிக்கபள்ளாபூர் | சிக்கபள்ளாப, சிக்கபல்லாப, சிக்பள்ளாப, சிக்பல்லாப, chikkaballapura, chikkaballapur, chikballapur, chickballapur | |
| District | Chikkamagaluru | சிக்கமகளூரு | சிக்கமகளூர, சிக்மகளூர, சிக்கமங்களூர, சிக்மங்களூர, chikkamagaluru, chikkamagalur, chikmagalur, chickmagalur | |
| District | Chitradurga | சித்ரதுர்கா | சித்ரதுர்க, சித்திரதுர்க, chitradurga | |
| District | Dakshina Kannada | தட்சிண கன்னடா | தட்சிண கன்னட, தக்ஷிண கன்னட, தென் கன்னட, மங்களூர, dakshina kannada, south canara, south kanara, mangaluru, mangalore | |
| District | Gadag | கதக் | கதக், gadag | |
| District | Haveri | ஹாவேரி | ஹாவேரி, ஆவேரி, haveri | |
| District | Kodagu | குடகு | குடகு, குடகில, கொடகு, கொடகில, கூர்க், மடிக்கேரி, kodagu, coorg, madikeri | |
| District | Koppal | கொப்பள் | கொப்பள, கொப்பல, koppal, koppala | |
| District | Raichur | ராய்ச்சூர் | ராய்ச்சூர, ராயச்சூர, ரெய்ச்சூர, இராய்ச்சூர, raichur, raichuru, raichoor | |
| District | Udupi | உடுப்பி | உடுப்பி, உடுபி, udupi, udipi | |
| District | Uttara Kannada | உத்தர கன்னடா | உத்தர கன்னட, வட கன்னட, கார்வார, uttara kannada, north canara, north kanara, karwar | |
| District | Vijayapura | விஜயபுரா | விஜயபுர, பீஜப்பூர, பிஜப்பூர, பீஜாப்பூர, பிஜாப்பூர, vijayapura, vijayapur, bijapur | |
| District | Vijayanagara | விஜயநகரா | விஜயநகர, ஹோஸ்பேட, ஹொசபேட, vijayanagara, vijayanagar, hosapete, hospet | |
| District | Yadgir | யாத்கிர் | யாத்கிர, யாதகிரி, யாதகிர, யாத்கீர, yadgir, yadgiri, yadagiri | |
| Crop | ragi | ராகி | ராகி, கேழ்வரக, கேப்பை, ragi, finger millet, mandua, madua, nachni | |
| Crop | paddy | நெல் | நெல், அரிசி, paddy, rice, dhan, dhaan, chawal, chaval | |
| Crop | tomato | தக்காளி | தக்காளி, tomato, tomatoes, tamatar, tamaatar | |
| Crop | maize | மக்காச்சோளம் | மக்காச்சோள, மக்கா சோள, மக்காசோள, maize, corn, makka, makki, makai, bhutta | |
| Crop | cotton | பருத்தி | பருத்தி, cotton, kapas, kapaas | |
| Crop | groundnut | நிலக்கடலை | நிலக்கடல, வேர்க்கடல, கடலைக்காய, groundnut, peanut, mungfali, moongfali, moongphali, mungphali | |
| Crop | sugarcane | கரும்பு | கரும்ப, sugarcane, ganna, ganne | |
| Crop | arecanut | பாக்கு | பாக்கு, கமுகு, arecanut, areca, supari | |
| Crop | onion | வெங்காயம் | வெங்காய, onion, onions, pyaz, pyaaz, pyaj, pyaaj, kanda | |
| Crop | jowar | சோளம் | சோள, jowar, jwar, sorghum, jola | |
| Crop | bajra | கம்பு | கம்பு, bajra, pearl millet, sajje | |
| Crop | wheat | கோதுமை | கோதுமை, wheat, gehu, gehun, godhi | |
| Crop | tur (red gram) | துவரை | துவர, tur, toor, arhar, red gram, pigeon pea, togari | |
| Crop | Bengal gram (chana) | கொண்டைக்கடலை | கொண்டைக்கடல, கொண்டக்கடல, bengal gram, chana, channa, chickpea, kadale | |
| Crop | green gram (moong) | பாசிப்பயறு | பாசிப்பயற, பச்சைப்பயற, green gram, moong, mung | |
| Crop | black gram (urad) | உளுந்து | உளுந்த, black gram, urad, urd, uddu | |
| Crop | horse gram | கொள்ளு | கொள்ளு, horse gram, horsegram, kulthi, huruli | |
| Crop | cowpea | தட்டைப்பயறு | தட்டைப்பயற, காராமணி, cowpea, lobia, alasande | |
| Crop | soybean | சோயா | சோயா, soybean, soyabean, soya | |
| Crop | sunflower | சூரியகாந்தி | சூரியகாந்தி, sunflower, surajmukhi | |
| Crop | safflower | குசும்பா | குசும்பா, safflower, kusum, kardi | |
| Crop | sesame | எள் | எள், sesame, til, gingelly | |
| Crop | chilli | மிளகாய் | மிளகாய, chilli, chillies, chili, mirchi, mirch | |
| Crop | black pepper | மிளகு | மிளகு, pepper, black pepper | |
| Crop | coconut | தேங்காய் | தேங்காய, தென்னை, coconut, nariyal | |
| Crop | copra | கொப்பரை | கொப்பரை, copra, kobbari | |
| Crop | banana | வாழை | வாழை, banana, bananas, kela, plantain | |
| Crop | mango | மாம்பழம் | மாம்பழ, மாங்காய, mango, mangoes, aam | |
| Crop | grapes | திராட்சை | திராட்ச, grape, grapes, angur, angoor | |
| Crop | pomegranate | மாதுளை | மாதுள, pomegranate, anar | |
| Crop | papaya | பப்பாளி | பப்பாளி, papaya, papita | |
| Crop | sapota | சப்போட்டா | சப்போட்டா, sapota, chikoo, chiku | |
| Crop | potato | உருளைக்கிழங்கு | உருளைக்கிழங்க, potato, potatoes, aloo, alu | |
| Crop | brinjal | கத்தரிக்காய் | கத்தரி, brinjal, eggplant, baingan, badane | |
| Crop | cabbage | முட்டைக்கோஸ் | முட்டைக்கோஸ, முட்டைகோஸ, cabbage | |
| Crop | beans | பீன்ஸ் | பீன்ஸ, beans, french beans | |
| Crop | okra | வெண்டைக்காய் | வெண்டை, okra, ladies finger, lady finger, bhindi, bendekai | |
| Crop | turmeric | மஞ்சள் | turmeric, haldi, arishina | |
| Crop | ginger | இஞ்சி | இஞ்சி, ginger, adrak | |
| Crop | coffee | காபி | காபி, காப்பி, coffee | |
| Crop | cardamom | ஏலக்காய் | ஏலக்காய, cardamom, elaichi | |
| Crop | tobacco | புகையிலை | புகையில, tobacco | |
| Crop | silk cocoons | பட்டுக்கூடு | பட்டுக்கூட, cocoon, cocoons, silk cocoon | |
| Crop | marigold | செண்டுமல்லி | செண்டுமல்லி, marigold, genda | |
| Crop | chrysanthemum | சாமந்தி | சாமந்தி, chrysanthemum, sevanthi | |
| Crop | jasmine | மல்லிகை | மல்லிக, jasmine, mallige | |
| Crop | rose | ரோஜா | ரோஜா, roses, rose flower, gulab | |
| Crop | garlic | பூண்டு | பூண்ட, garlic, lahsun | |
| Crop | carrot | கேரட் | கேரட, carrot, carrots, gajar | |
| Crop | coriander | கொத்தமல்லி | கொத்தமல்லி, coriander, dhania | |
| Crop | drumstick | முருங்கை | முருங்க, drumstick, moringa | |
| Crop | watermelon | தர்பூசணி | தர்பூசணி, watermelon | |
| Crop | lemon | எலுமிச்சை | எலுமிச்ச, lemon, lime, nimbu | |
| Crop | guava | கொய்யா | கொய்யா, guava, amrud | |
| Crop | cashew | முந்திரி | முந்திரி, cashew, kaju | |
| Topic the app says it cannot answer | fertilizer and nutrients | உரம் மற்றும் ஊட்டச்சத்து | | |
| Topic the app says it cannot answer | farm animals | கால்நடை | | |
| Topic the app says it cannot answer | seeds, varieties and sowing | விதை, ரகம் மற்றும் விதைப்பு | | |
| Topic the app says it cannot answer | farm machinery | வேளாண் இயந்திரங்கள் | | |
| Topic the app says it cannot answer | relief for crop loss | பயிர் சேத நிவாரணம் | | |
| Topic the app says it cannot answer | loans and subsidies | கடன் மற்றும் மானியம் | | |
| Topic the app says it cannot answer | irrigation and borewells | நீர்ப்பாசனம் மற்றும் ஆழ்துளைக் கிணறு | | |
| Topic the app says it cannot answer | soil testing | மண் பரிசோதனை | | |
| Topic the app says it cannot answer | other government schemes | பிற அரசுத் திட்டங்கள் | | |

District and crop forms are stems: தும்கூர also matches தும்கூர், தும்கூரில் and தும்கூரு. Several spellings of
one name are listed because Tamil writes the sounds of Kannada names in more than one way.

## Words the app listens for

The app has no language model. It chooses a service by finding these words in the sentence. A strong word
counts 2 and a weak word counts 1. If a word farmers in your district use is missing, write it in the last column.

A Tamil word in the list also matches at the start of a longer form, so மழை covers மழையா and மழைக்கு, and the
stem மருந்த covers மருந்து and மருந்தை. Four short words (மழை, புழு, நோய், விலை) also count at the end of a
compound word, such as கனமழை.

| Service | Tamil words (weight) | Words in Latin letters | Missing words to add |
|---|---|---|---|
| Weather and rain | மழை (2), வானிலை (2), முன்னறிவிப் (2), வெதர் (2) | rain, rains, raining, rainfall, weather, forecast, monsoon, barish, baarish, mausam, male, havamana, mazhai, barsaat, barsat, barsega, barsegi | |
| Pest and disease advisory | பூச்சி (2), புழு (2), துளைப்பான் (2), நோய் (2), மருந்த (2), தெளி (2), பூஞ்ச (2), ஸ்ப்ரே (2), மஞ்சள (1), இலை (1), புள்ளி (1), வாடு (1), வாடி (1), காய்ந் (1), கருகி (1), சேத (1), பாதிப் (1), பாதிக்க (1), நாச (1), அழிந் (1) | pest, pests, insect, insects, worm, worms, armyworm, disease, fungus, borer, borers, blight, virus, mosaic, spray, pesticide, yellow, yellowing, leaves, leaf, spots, patches, eating, wilting, damage, damaged, keeta, roga, hula, hulu, keeda, poochi, keede, keedon, kida, kide, keet, keetnashak, rog, bimari, beemari, sundi, dawa, dawai, davai, chhidkav, chidkav, peela, peele, peeli, pila, pili, patte, pattiyan, patton, dhabba, dhabbe, sookh, sookha, sookhi, murjha, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| Mandi price | விலை (2), சந்தை (2), மண்டி (2), மார்க்கெட் (2), ரேட் (2), விற்க (1), விற்பனை (1), விக்கணும் (1) | price, prices, rate, rates, mandi, market, sell, selling, cost, costs, bele, dara, dharane, bhav, bhaav, daam, keemat, vilai, kimat, bazaar, bazar, bechna, bechne, bechni, bechun, bech, bikri | |
| Crop insurance | காப்பீட (2), இன்சூரன்ஸ் (2), இன்ஷூரன்ஸ் (2), இன்சுரன்ஸ் (2), கிளைம் (1), க்ளைம் (1), கிளெய்ம் (1), இழப்பீட (1), இழப்ப (1), நஷ்ட (1), சேத (1), பாதிப் (1), பாதிக்க (1), நாச (1), அழிந் (1) | insurance, insured, pmfby, bima, beema, vime, kaapeedu, fasal bhima, claim, compensation, damage, damaged, loss, muavza, muawza, muaavza, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| PM-KISAN payments | பிஎம் கிசான் (2), பி எம் கிசான் (2), பிஎம்கிசான் (2), pm கிசான் (2), கிசான் சம்மான் (2), தவணை (2) | pmkisan, pm kisan, pm-kisan, kisan samman, installment, instalment, kantu, kist, kisht, samman nidhi | |
| Farmer helpline | உதவி எண் (2), ஹெல்ப்லைன் (2), ஹெல்ப் லைன் (2), கால் சென்டர் (2), உதவி மைய (2) | helpline, call centre, call center, toll free | |

The app has no checked source for these topics. A sentence with one of these words, and no clear word of a
service, gets "I cannot answer questions about ..." and the helpline. Farm animals are never sent to the
plant pest line, the mandi price or crop insurance; fertilizer, seed and machines are never sent to the mandi
price.

| Topic | Words | Missing words to add |
|---|---|---|
| loans and subsidies | loan, loans, subsidy, subsidies, credit card, கடன், மானிய | |
| relief for crop loss | compensation, relief, parihara, நிவாரண, இழப்பீட | |
| fertilizer and nutrients | fertilizer, fertilizers, fertiliser, fertilisers, manure, urea, dap, npk, potash, nutrient, nutrients, compost, khad, khaad, gobbara, உரம், உரத்த, உரங்கள, யூரியா | |
| farm animals | cow, cows, buffalo, buffaloes, goat, goats, sheep, poultry, hen, hens, chicken, cattle, dairy, milk, calf, bullock, fish, fishery, veterinary, gaay, gai, bhains, bakri, murgi, doodh, மாடு, மாட்ட, எருமை, கோழி, கால்நடை | |
| seeds, varieties and sowing | seed, seeds, variety, varieties, sowing, sow, planting, transplanting, nursery, seedling, seedlings, beej, buvai, bitthane, விதை, ரகம், ரகங்கள, நாற்று, நடவு | |
| farm machinery | tractor, tractors, tiller, harvester, machinery, machine, machines, டிராக்டர், இயந்திர | |
| irrigation and borewells | irrigation, borewell, drip, sprinkler, sinchai, pumpset, நீர்ப்பாசன, சொட்டுநீர், ஆழ்துளை | |
| soil testing | soil, மண் பரிசோத, மண்வள | |
| other government schemes | scheme, schemes, yojana, yojane, திட்ட | |

| Meaning | Words | Missing words to add |
|---|---|---|
| Yes | yes, yeah, yep, right, correct, ok, okay, haudu, howdu, houdu, sari, haan, sahi, theek, aama, aamam, seri, ஆம், ஆமா, சரி, ஓகே | |
| No | no, nope, wrong, illa, alla, tappu, nahi, nahin, galat, illai, vendam, இல்ல, வேண்டாம், தவற, தப்பு | |
| A negated yes, taken as no | not, isn t, wasn t, sahi nahi, theek nahi, sari illa, sari illai, சரியில்ல, சரியல்ல, சரி இல்ல, சரி அல்ல, சரியாக இல்ல | |
| Tomorrow | tomorrow, naale, naalai, kal, நாளை | |
| A follow-up | tomorrow, next week, and in, what about, also, kal, நாளை, அடுத்த வாரம், அப்படியானால் | |
| A later day (carried to a forecast, never to a price) | tomorrow, naale, naalai, kal, நாளை, next week, அடுத்த வாரம் | |
| Small joining words. A follow-up may hold these beside a place, a crop or a day. They must say nothing on their own: please strike out any that could be the main word of a question | and, in, at, for, of, the, a, an, then, now, too, please, district, or, on, how, what, about, is, it, be, will, same, as, there, that, today, much, my, ok, okay, so, aur, mein, me, ka, ke, ki, bhi, kya, kaisa, kaisi, hai, aaj, kitna, kitne, kitni, mattu, alli, jille, zila, jila, hege, hegide, eshtu, yeshtu, ivattu, enu, yenu, eppadi, evvalavu, evlo, enna, innaikku, மற்றும், அங்கே, இப்போது, கூட, என்ன, பற்றி, தயவுசெய்து, எப்படி, இருக்கும், இருக்கு, உள்ளது, இன்று, இன்னைக்கு, எவ்வளவு, அதே, என், மாவட்ட | |
| How much. Beside a crop, with nothing else, it is a weak hint of a price question | how much, kitna, kitne, kitni, eshtu, yeshtu, evvalavu, evlo, எவ்வளவு | |
| Asks for a chemical or a dose (always refused) | dose, dosage, how much to spray, which pesticide, which medicine, ml per, kaun si dawa, kaunsi dawa, kaun si dawai, kaunsi dawai, kaun sa keetnashak, kaunsa keetnashak, kitni dawa, kitni dawai, kitna chhidkav, khurak, khuraak, டோஸ், எந்த மருந்த, என்ன மருந்த, எவ்வளவு மருந்த, எந்த பூச்சிக்கொல்லி, எந்தப் பூச்சிக்கொல்லி | |
| A plain word for an amount (brings the refusal inside a pest question; chooses nothing on its own) | அளவு, matra, maatra | |

Words that only look like a keyword are set aside before matching: உடுப்பில, உடுப்பின is not உடுப்பி; கொப்பளம, கொப்பளங், கொப்பளிக், கொப்பளித் is not கொப்பள; மண்டியா is not மண்டி; புழுதி, புழுக்கம, மண்புழு is not புழு; சேதி is not சேத; தெளிவ is not தெளி; வாடிக்கை is not வாடி; நெல்லிக்க is not நெல்; பாக்குற, பாக்குது, பாக்குவ is not பாக்கு; இல்லம, இல்லத் is not இல்ல.

## Test sentences

The sentences judge mode offers, and the five of the listening check. Would a farmer say it this way?

| # | English | Tamil | Reviewer: OK, or how a farmer would say it |
|---|---|---|---|
| 1 | Will it rain in Tumakuru this week? | இந்த வாரம் தும்கூரில் மழை பெய்யுமா? | |
| 2 | And tomorrow? | நாளை? | |
| 3 | My ragi leaves are turning yellow | என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன | |
| 4 | When can I claim crop insurance? | பயிர் காப்பீட்டு கிளைம் எப்போது செய்யலாம்? | |
| 5 | My crop is damaged | என் பயிர் சேதமாகிவிட்டது | |
| 6 | I want to sell my tomato | என் தக்காளியை விற்க வேண்டும் | |
| 7 | Rain | மழை | |
| 8 | What is the tomato price in Kolar today? | இன்று கோலாரில் தக்காளி விலை என்ன? | |
| 9 | Which pesticide should I spray, and what dose? | எந்தப் பூச்சிக்கொல்லி தெளிக்க வேண்டும், எவ்வளவு அளவு? | |
| 10 | I want a loan for a new tractor | புதிய டிராக்டர் வாங்க கடன் வேண்டும் | |
| 11 | Where do I get my land papers? | என் நிலப் பட்டா எங்கே கிடைக்கும்? | |
| 12 | Rain in Mandya or Mysuru | மண்டியா அல்லது மைசூரில் மழை | |
| 13 | There is armyworm on my maize | என் மக்காச்சோளத்தில் புழு விழுந்திருக்கிறது | |

## Limits of the Tamil in this prototype

- Standard written Tamil, with some loan words. Strongly spoken forms (for example மழ for மழை, or விக்க for
  விற்க) are mostly not in the lists yet.
- A misheard district name is not corrected in Tamil script: only the spellings listed above are known.
- Karnataka only: its 31 districts, and 55 crops.
- The spoken voice is whatever Tamil voice the device has. How it reads numbers and the helpline
  number has not been checked on a real device.

## Sign-off

| Reviewed by | Home district | Date | Lines corrected | Notes |
|---|---|---|---|---|
| | | | | |
