# Hindi review sheet

Every Hindi line the app speaks or shows, with its meaning in English, for a Hindi speaker to check.
Generated from `krishi_voice/strings.py`, `krishi_voice/catalogue.py` and `krishi_voice/examples.py` on
30 November 2026. If this sheet and those files ever differ, the files are what the app uses.

## Where the Hindi stands

| Statement | Label |
|---|---|
| The Hindi was written on 29 November 2026, in one sitting | Actual result |
| On 30 November 2026 the other 19 districts of Karnataka were added, with their names in Hindi, and the line for a district that was not heard was reworded | Actual result |
| On 10 December 2026, 23 lines were reworded for a polite, positive tone, and 6 price lines were added to this sheet (marked below). A Hindi speaker has not read them yet | Actual result |
| No first-person line fixes the gender of the voice; a test in `tests/test_strings.py` keeps it so | Actual result |
| The word lists cover plural and oblique forms and common spelling differences, each with a test in `tests/test_router.py` | Actual result |
| A Hindi speaker has read and corrected every line | Not done yet. This sheet is for that |
| The browser hears these sentences correctly from a real voice | Not tested here. Use the listening check at `/check?lang=hi` |

Wording that no Hindi speaker has reviewed can sound stiff, bookish or wrong for
a district. Until a speaker has signed this sheet, the page keeps its note that the Hindi is unchecked.

## How to do the review (about 20 minutes)

1. Read each Hindi line aloud. It will be spoken to a farmer, so judge it by ear.
2. In the last column write OK, or the line as you would say it.
3. Put each correction into `krishi_voice/strings.py` (the one place every line lives), keeping the `{...}` blanks.
4. Run `python -m pytest -q`. One test checks that every language still has the same blanks.
5. When every line is OK, shorten `prototype_note` in `krishi_voice/strings.py` and fill in the box at the foot of this sheet.

## Lines the app speaks

Blanks such as `{district}` are filled in when the line is used. These lines are also shown on screen.

| # | Key | English | Hindi | Note | Reviewer: OK, or the correction |
|---|---|---|---|---|---|
| 1 | `ask_problem` | Tell me your problem. Say it, or type it in the box. | अपनी समस्या बताइए। बोलिए, या बॉक्स में टाइप कीजिए। |  | |
| 2 | `another_question` | Do you have another question? | क्या आपका कोई और सवाल है? |  | |
| 3 | `greeting` | Namaskara. | नमस्ते। |  | |
| 4 | `is_it_service` | Is this about {a}? Say yes or no. | क्या यह {a} के बारे में है? हाँ या नहीं बोलिए। | Look closely. A service name is dropped in as it is, for example “क्या यह मंडी भाव के बारे में है?”. Read it with each of the six names. | |
| 5 | `ask_crop` | Which crop? | कौन सी फसल? |  | |
| 6 | `ask_district` | Which district are you in? Say the name with the word district. For example: Kolar district. | आप किस ज़िले में हैं? नाम के साथ ज़िला बोलिए। जैसे: कोलार ज़िला। |  | |
| 7 | `which_district` | Did you say {a} or {b}? | आपने {a} कहा या {b}? | Look closely. Is this how a person would ask “Did you say Mandya or Mysuru?” | |
| 8 | `which_service` | Is this about {a} or {b}? | क्या यह {a} के बारे में है, या {b} के बारे में? | Look closely, for the same reason: two service names are dropped in. | |
| 9 | `not_heard` | Please say it once more, from a quieter place if you can. | कृपया एक बार फिर बोलिए, हो सके तो किसी शांत जगह से। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 10 | `say_again_slowly` | Please say it again, slowly. | कृपया धीरे-धीरे दोबारा बोलिए। |  | |
| 11 | `use_buttons` | Here is an easy way: please tap one of these buttons, or call the farmer helpline on {number}. They will be glad to help. | एक आसान तरीका: कृपया इनमें से कोई एक बटन दबाइए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | Look closely. Written without “मैं … रहा/रही हूँ” so that it fits a man's or a woman's voice. Does it still sound natural?. Reworded on 10 December 2026 for a polite, positive tone |  |
| 12 | `other_language` | I work in Kannada, Hindi, Tamil and English for now. Please ask in one of them, or call the farmer helpline on {number}. | अभी यह ऐप सिर्फ़ कन्नड़, हिंदी, तमिल और अंग्रेज़ी में काम करता है। कृपया इनमें से किसी एक भाषा में पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। | Look closely. “यह ऐप … काम करता है” is used in place of “मैं … करता/करती हूँ”, for the same reason. | |
| 13 | `not_sure` | For the right answer to this, please call the farmer helpline on {number}. They will be glad to help. | इसके सही जवाब के लिए कृपया किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | Look closely. “अंदाज़ा लगाना ठीक नहीं होगा” stands for “I will not guess”, again to avoid लगाऊँगा / लगाऊँगी.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 14 | `cannot_answer_crop` | I share only checked answers. For this question about {crop}, please call the farmer helpline on {number}. They will be glad to help. | यह ऐप सिर्फ़ जाँचे हुए जवाब देता है। {crop} के बारे में इस सवाल के लिए कृपया किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | New on 30 Nov. Said when a full question about a crop has no service that covers it, for example how to grow ragi. Look closely: it should say plainly that the app cannot answer, give the reason (no checked information), and not sound like a refusal to help.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 15 | `need_full_question` | Please tell me the full question, and I will find the right service for you. | कृपया पूरा सवाल बोलिए, ताकि आपको सही सेवा तक पहुँचाया जा सके। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 16 | `check` | I understood this: {question}. Is that right? Say yes or no. | मैंने यह समझा: {question}। क्या यह सही है? हाँ या नहीं बोलिए। |  | |
| 17 | `check_no` | Thank you for telling me. Please say your question again, with the name of the crop and the district. | बताने के लिए धन्यवाद। कृपया अपना सवाल फसल और ज़िले के नाम के साथ दोबारा बोलिए। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 18 | `q_weather_week` | you want the rain forecast for {district} district for the coming days | आपको {district} ज़िले के आने वाले दिनों का बारिश का पूर्वानुमान चाहिए |  | |
| 19 | `q_weather_tomorrow` | you want tomorrow's rain forecast for {district} district | आपको {district} ज़िले का कल का बारिश का पूर्वानुमान चाहिए |  | |
| 20 | `q_price` | you want the mandi price of {crop} in {district} district | आपको {district} ज़िले में {crop} का मंडी भाव चाहिए |  | |
| 21 | `q_pest_crop` | your {crop} crop has a pest or disease problem | आपकी {crop} की फसल में कीट या रोग की समस्या है |  | |
| 22 | `q_pest` | your crop has a pest or disease problem | आपकी फसल में कीट या रोग की समस्या है |  | |
| 23 | `q_insurance` | your question is about crop insurance | आपका सवाल फसल बीमा के बारे में है |  | |
| 24 | `q_pmkisan` | your question is about PM-KISAN payments | आपका सवाल पीएम किसान की किस्त के बारे में है |  | |
| 25 | `q_helpline` | you want the farmer helpline number | आपको किसान हेल्पलाइन का नंबर चाहिए |  | |
| 26 | `cannot_answer_topic` | I share only checked answers. For questions about {topic}, please call the farmer helpline on {number}. They will be glad to help. | यह ऐप सिर्फ़ जाँचे हुए जवाब देता है। {topic} के बारे में सवालों के लिए कृपया किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 27 | `crop_not_known` | Please tell me the name of the crop once more. For example: {names}. | कृपया फसल का नाम एक बार फिर बोलिए। जैसे: {names}। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 28 | `district_not_known` | Please tell me the district once more, or tap it in the list. | कृपया ज़िले का नाम एक बार फिर बोलिए, या सूची में उसे दबाइए। | Changed on 30 Nov. The app used to read out the districts it knows. With 31 districts that is too long to say, so it now asks again and offers them as buttons.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 29 | `weather_week` | {district}, next {days} days: rain is forecast on {rain_days} of them, about {mm} millimetres in total. The wettest day is {wet_day}. | {district}: अगले {days} दिनों में से {rain_days} दिन बारिश का पूर्वानुमान है, कुल लगभग {mm} मिलीमीटर। सबसे ज़्यादा बारिश {wet_day} को। | Look closely. The longest spoken line. Read it aloud with numbers in it. | |
| 30 | `weather_dry` | {district}: no rain is forecast in the next {days} days. | {district}: अगले {days} दिनों में बारिश का पूर्वानुमान नहीं है। |  | |
| 31 | `weather_tomorrow` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. Chance of rain: {chance} percent. | {district}, कल, {date}: लगभग {mm} मिलीमीटर बारिश का पूर्वानुमान है। बारिश की संभावना: {chance} प्रतिशत। |  | |
| 32 | `weather_unavailable` | The weather forecast is not available just now. Please ask again in a little while. | मौसम का पूर्वानुमान अभी उपलब्ध नहीं है। कृपया थोड़ी देर बाद दोबारा पूछिए। | Look closely, for the same reason as the line above.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 33 | `weather_tomorrow_no_chance` | {district}, tomorrow, {date}: about {mm} millimetres of rain is forecast. | {district}, कल, {date}: लगभग {mm} मिलीमीटर बारिश का पूर्वानुमान है। |  | |
| 34 | `weather_source` | Open-Meteo forecast | ओपन-मीटियो पूर्वानुमान | Look closely. Is this how Open-Meteo should be written in Hindi? | |
| 35 | `pest_advice` | This is a pest or disease question. Please do not spray anything yet. Show a plant to your Raitha Samparka Kendra or agriculture office today. They will tell you the right medicine and dose. | यह कीट या रोग का सवाल है। कृपया अभी कुछ भी न छिड़किए। आज ही एक पौधा अपने रैता संपर्क केंद्र या कृषि कार्यालय में दिखाइए। सही दवा और मात्रा वही बताएँगे। | Look closely. Is “रैता संपर्क केंद्र” how a Hindi speaker in Karnataka would say Raitha Samparka Kendra? And मत छिड़किए for “do not spray”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 36 | `pest_no_dose` | For your safety, please take the medicine name and dose only from them. | आपकी सुरक्षा के लिए, कृपया दवा का नाम और मात्रा सिर्फ़ उन्हीं से लीजिए। | Look closely. “यह ऐप … नहीं बताता” in place of “मैं … नहीं बताता/बताती”.. Reworded on 10 December 2026 for a polite, positive tone |  |
| 37 | `pest_source` | fixed safety advice in this app, not a diagnosis | इस ऐप में लिखी तय सुरक्षा सलाह, यह रोग की जाँच नहीं है |  | |
| 38 | `insurance_context` | Your last question was about crop damage, so I take this as a claim for that damage. | आपका पिछला सवाल फसल के नुकसान के बारे में था, इसलिए इसे उसी नुकसान का क्लेम माना जा रहा है। | Look closely. “माना जा रहा है” (passive) in place of “मान रहा/रही हूँ”. | |
| 39 | `insurance_advice` | Crop insurance claims go through your bank or agriculture office. Please report the loss to them as soon as you can, and they will help you with the claim. | फसल बीमा का क्लेम आपके बैंक या कृषि कार्यालय के ज़रिए होता है। कृपया नुकसान की जानकारी उन्हें जल्द से जल्द दीजिए, वे क्लेम में आपकी मदद करेंगे। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 40 | `pmkisan_advice` | You can check your PM-KISAN payment status on the PM-KISAN portal with your registered mobile number, or ask at your Raitha Samparka Kendra. They will be glad to help. | पीएम किसान के पैसे की स्थिति आप अपने रजिस्टर्ड मोबाइल नंबर से पीएम किसान पोर्टल पर देख सकते हैं, या अपने रैता संपर्क केंद्र में पूछिए। वे खुशी से आपकी मदद करेंगे। | Look closely. “रजिस्टर्ड मोबाइल नंबर” and “पोर्टल”: are these the words farmers hear?. Reworded on 10 December 2026 for a polite, positive tone |  |
| 41 | `directory_source` | service directory in this app, not live data | इस ऐप में लिखी सेवा सूची, यह लाइव जानकारी नहीं है |  | |
| 42 | `helpline_advice` | The Kisan Call Centre is a free helpline for farmers. The number is {number}. | किसान कॉल सेंटर किसानों के लिए मुफ़्त हेल्पलाइन है। नंबर है {number}। |  | |
| 43 | `price_found` | {crop} in {market} market: {price} rupees per quintal, reported on {date}. | {market} मंडी में {crop}: {price} रुपये प्रति क्विंटल, {date} का भाव। | Look closely. “{date} का भाव” for “reported on {date}”. | |
| 44 | `price_old` | The latest {crop} price for {market} market is {price} rupees per quintal, from {date}. | {market} मंडी में {crop} का सबसे नया भाव {price} रुपये प्रति क्विंटल है, {date} का। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 45 | `price_none` | There is no price report for this crop and market yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | इस फसल और मंडी के भाव की रिपोर्ट अभी तक नहीं आई है। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 46 | `price_no_file` | Prices are not loaded in this prototype yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | इस प्रोटोटाइप में अभी भाव नहीं जोड़े गए हैं। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | Look closely. प्रोटोटाइप and फ़ाइल: would a farmer understand them?. Reworded on 10 December 2026 for a polite, positive tone |  |
| 47 | `mandi_one` | {crop} at {market} in {district} district on {date}: the usual price was {modal} rupees a quintal. Lowest {low}, highest {high}. | {date} को {district} ज़िले की {market} मंडी में {crop}: आम भाव {modal} रुपये प्रति क्विंटल रहा। सबसे कम {low}, सबसे ज़्यादा {high}। |  | |
| 48 | `mandi_many` | {count} price reports for {crop} in {district} district on {date}. The usual price ran from {from_price} rupees a quintal at {from_market} to {to_price} rupees at {to_market}. Prices differ by variety and market. The list is on the screen. | {date} को {district} ज़िले में {crop} के {count} भाव दर्ज हैं। आम भाव {from_market} में {from_price} रुपये प्रति क्विंटल से {to_market} में {to_price} रुपये तक रहा। किस्म और मंडी के हिसाब से भाव अलग हैं। सूची स्क्रीन पर है। |  | |
| 49 | `mandi_yesterday` | This is yesterday's price. | यह कल का भाव है। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 50 | `mandi_days_old` | This price was reported {days} days ago. | यह भाव {days} दिन पहले दर्ज हुआ था। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 51 | `mandi_source` | AGMARKNET through data.gov.in, prices reported for {date} | एगमार्कनेट (data.gov.in के ज़रिए), {date} के दर्ज भाव |  | |
| 52 | `price_source` | price file supplied by the app owner, row dated {date} | ऐप के मालिक की दी हुई भाव फ़ाइल, {date} की पंक्ति |  | |
| 53 | `source_line` | Source: {source}, {time} | स्रोत: {source}, {time} |  | |
| 54 | `source_spoken` | Source: {source}. | स्रोत: {source}। |  | |
| 55 | `no_source` | no checked source for this yet | इसके लिए अभी कोई जाँचा हुआ स्रोत नहीं है | Reworded on 10 December 2026 for a polite, positive tone |  |
| 56 | `sell_name` | Selling nearby | पास में बिक्री |  | |
| 57 | `sell_price_kg` | {n} rupees a kilo | {n} रुपये प्रति किलो |  | |
| 58 | `sell_price_dozen` | {n} rupees a dozen | {n} रुपये प्रति दर्जन |  | |
| 59 | `sell_price_each` | {n} rupees each | एक का {n} रुपये |  | |
| 60 | `sell_price_plain` | {n} rupees | {n} रुपये |  | |
| 61 | `amount_kg` | {n} kg | {n} किलो |  | |
| 62 | `amount_dozen` | {n} dozen | {n} दर्जन |  | |
| 63 | `sell_with_stock` | {price}, {amount} in all | {price}, कुल {amount} |  | |
| 64 | `sell_price_none` | without a price | बिना दाम के |  | |
| 65 | `sell_check` | I understood this: you are selling {item}, {price}. Shall I show this to buyers nearby, with the place where you are now, until {time}? Say yes or no. | मैंने यह समझा: आपके पास बेचने के लिए {item} है, {price}। क्या इसे, आपकी अभी की जगह के साथ, पास के खरीदारों को {time} तक दिखाया जाए? हाँ या नहीं बोलिए। |  | |
| 66 | `sell_yes_or_no` | Please say yes or no. | कृपया हाँ या नहीं बोलिए। |  | |
| 67 | `sell_no_place` | To show you to buyers nearby, the app needs your location. Please allow location on this phone, then say yes again. | पास के खरीदारों को आपको दिखाने के लिए आपकी लोकेशन चाहिए। कृपया इस फ़ोन में लोकेशन की अनुमति दीजिए, फिर दोबारा हाँ बोलिए। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 68 | `sell_listed` | Done. Buyers within {km} km can now see this: {item}, {price}, at the place where you are, until {time}. | हो गया। {km} किमी के भीतर के खरीदार अब यह देख सकते हैं: {item}, {price}, आपकी जगह, {time} तक। |  | |
| 69 | `sell_after` | To change it, say it again. To stop, press Stop showing me. | बदलने के लिए दोबारा बोलिए। रोकने के लिए मुझे दिखाना बंद करें दबाइए। |  | |
| 70 | `sell_stop` | Stop showing me | मुझे दिखाना बंद करें |  | |
| 71 | `sell_stopped` | You are no longer shown to buyers. | अब आप खरीदारों को नहीं दिखेंगे। |  | |
| 72 | `sell_nothing_to_stop` | Nothing of yours is being shown to buyers. | आपका कुछ भी खरीदारों को नहीं दिखाया जा रहा है। |  | |
| 73 | `sell_dropped` | All right. Nothing was shown to anyone. Say it again when you are ready. | ठीक है। किसी को कुछ नहीं दिखाया गया। तैयार होने पर दोबारा बोलिए। |  | |
| 74 | `sell_what` | Please tell me what you are selling, in one sentence. For example: I am selling pineapple, 40 rupees each. | कृपया एक वाक्य में बताइए कि आप क्या बेच रहे हैं। जैसे: हम अनानास बेच रहे हैं, एक का 40 रुपये। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 75 | `sell_one_item` | One at a time, please. Say one item and its price. | कृपया एक-एक करके बोलिए। एक चीज़ और उसका दाम बताइए। |  | |
| 76 | `sell_source` | your own words, said back to you and confirmed by you. The app has not checked the produce or the price | आपके अपने शब्द, दोहराकर आपसे पुष्टि किए हुए। ऐप ने उपज या दाम की जाँच नहीं की है |  | |
| 77 | `sell_share` | {item} for sale, {price}. The seller is here until {time}: {link} | {item} बिक्री के लिए, {price}। बेचने वाले {time} तक यहाँ हैं: {link} |  | |
| 78 | `near_m` | about {n} m | लगभग {n} मीटर |  | |
| 79 | `near_km` | about {n} km | लगभग {n} किमी |  | |
| 80 | `near_away` | {distance} from you | आपसे {distance} |  | |
| 81 | `near_listed` | Said by the seller at {time}. Here until {until}. | विक्रेता ने {time} बजे बताया। {until} तक यहाँ। |  | |
| 82 | `near_lead` | Small businesses that said, in the last {hours} hours, that they are selling fresh fruits, vegetables or flowers within {km} km of you. | पिछले {hours} घंटों में जिन छोटे व्यापारियों ने बताया कि वे आपसे {km} किमी के भीतर ताज़े फल, सब्ज़ी या फूल बेच रहे हैं। |  | |
| 83 | `near_none` | No seller has listed anything within {km} km of you in the last {hours} hours. | पिछले {hours} घंटों में आपसे {km} किमी के भीतर किसी ने कुछ नहीं बताया है। |  | |
| 84 | `near_none_item` | No seller within {km} km of you has listed {item}. | आपसे {km} किमी के भीतर किसी ने {item} नहीं बताया है। |  | |
| 85 | `near_unknown` | That item is not on the list, so every seller near you is shown. | वह चीज़ सूची में नहीं है, इसलिए पास के सभी विक्रेता दिखाए गए हैं। |  | |
| 86 | `ask_code` | Your code is {code}. The seller hands the item to the person who says it. | आपका कोड {code} है। जो यह कोड बताएगा, विक्रेता उसी को सामान देंगे। |  | |
| 87 | `ask_note` | Pick up {item} from the seller at this place: {link} Say the code {code} to the seller. Look at it first. If it is not good, do not take it. | इस जगह पर खड़े विक्रेता से {item} ले आइए: {link} विक्रेता को कोड {code} बताइए। पहले सामान देख लीजिए। अच्छा न हो तो मत लीजिए। |  | |
| 88 | `ask_wait` | Asked: {item}, {amount}. Waiting for the seller to say yes. | पूछा गया: {item}, {amount}। विक्रेता के हाँ कहने का इंतज़ार है। |  | |
| 89 | `ask_wait_plain` | Asked: {item}. Waiting for the seller to say yes. | पूछा गया: {item}। विक्रेता के हाँ कहने का इंतज़ार है। |  | |
| 90 | `ask_declined` | The seller cannot keep {item} for you now. Nothing is booked. | विक्रेता अभी {item} नहीं रख सकते। कुछ भी बुक नहीं हुआ। |  | |
| 91 | `ask_gone` | This seller is no longer listed, so the code no longer works. | यह विक्रेता अब सूची में नहीं है, इसलिए कोड अब काम नहीं करेगा। |  | |
| 92 | `ask_done_taken` | Marked as picked up. The seller has been told. | ले लिया गया, यह दर्ज हो गया। विक्रेता को बता दिया गया है। |  | |
| 93 | `ask_done_refused` | Marked as not taken because the quality was not good. The seller has been told. | गुणवत्ता ठीक न होने के कारण नहीं लिया गया, यह दर्ज हो गया। विक्रेता को बता दिया गया है। |  | |
| 94 | `ask_done_cancelled` | The seller has been told that nobody is coming for this. | विक्रेता को बता दिया गया है कि इसके लिए कोई नहीं आ रहा है। |  | |
| 95 | `sell_ask_request` | A buyer asks for {item}, {amount}. Can you keep it? Say yes or no. | एक खरीदार {item}, {amount} माँग रहे हैं। क्या आप रख सकते हैं? हाँ या नहीं कहिए। |  | |
| 96 | `sell_ask_request_plain` | A buyer asks for {item}. Can you keep it? Say yes or no. | एक खरीदार {item} माँग रहे हैं। क्या आप रख सकते हैं? हाँ या नहीं कहिए। |  | |
| 97 | `sell_keep_yes` | Kept: {item}, {amount}. The code is {code}. Hand it over to the person who says this code. | रख लिया: {item}, {amount}। कोड {code} है। जो यह कोड बताए, उसी को दीजिए। |  | |
| 98 | `sell_keep_yes_plain` | Kept: {item}. The code is {code}. Hand it over to the person who says this code. | रख लिया: {item}। कोड {code} है। जो यह कोड बताए, उसी को दीजिए। |  | |
| 99 | `sell_keep_no` | All right. The buyer is told that you cannot keep {item}. No code was given. | ठीक है। खरीदार को बता दिया गया कि आप {item} नहीं रख सकते। कोई कोड नहीं दिया गया। |  | |
| 100 | `sell_ask_declined` | You said no to a buyer who asked for {item}. | {item} माँगने वाले एक खरीदार को आपने मना किया। |  | |
| 101 | `sell_ask_none` | No buyer is waiting for an answer now. | अभी कोई खरीदार जवाब का इंतज़ार नहीं कर रहा। |  | |
| 102 | `sell_ask_self` | A buyer is coming for {item}. The code is {code}. | एक खरीदार {item} लेने आ रहे हैं। कोड {code} है। |  | |
| 103 | `sell_ask_sent` | A buyer is sending someone to pick up {item}. Give it to the person who says the code {code}. | एक खरीदार ने {item} लेने के लिए किसी को भेजा है। जो कोड {code} बताए, उसे दीजिए। |  | |
| 104 | `sell_ask_taken` | Code {code}: {item} was picked up. | कोड {code}: {item} ले लिया गया। |  | |
| 105 | `sell_ask_refused` | Code {code}: {item} was not taken. The person who came said the quality was not good. | कोड {code}: {item} नहीं लिया गया। आने वाले ने कहा कि गुणवत्ता ठीक नहीं थी। |  | |
| 106 | `sell_ask_cancelled` | Code {code}: nobody is coming for {item} after all. | कोड {code}: {item} के लिए अब कोई नहीं आ रहा है। |  | |
| 107 | `sell_ask_away` | {distance} away | {distance} दूर |  | |
| 108 | `yes` | Yes | हाँ |  | |
| 109 | `no` | No | नहीं |  | |
| 110 | `price_none_named` | There is no {crop} price report for {district} district yet. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | {district} ज़िले के लिए {crop} के भाव की रिपोर्ट अभी तक नहीं आई है। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | New on 10 December 2026 | |
| 111 | `price_none_live` | data.gov.in has no {crop} price for {district} district, or any other Karnataka district, in the last {days} days. For today's rate, please ask at your APMC market or call the farmer helpline on {number}. They will be glad to help. | पिछले {days} दिनों में data.gov.in पर {district} ज़िले या कर्नाटक के किसी और ज़िले के लिए {crop} का भाव नहीं आया है। आज के भाव के लिए कृपया अपनी एपीएमसी मंडी में पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | New on 10 December 2026 | |
| 112 | `price_service_down` | data.gov.in is not answering just now. Please ask again in a few minutes, or call the farmer helpline on {number}. They will be glad to help. | data.gov.in से अभी जवाब नहीं मिल रहा है। कृपया कुछ मिनट बाद दोबारा पूछिए, या किसान हेल्पलाइन {number} पर कॉल कीजिए। वे खुशी से आपकी मदद करेंगे। | New on 10 December 2026 | |
| 113 | `price_none_here` | There is no {crop} price for {district} district yet, so here is the nearest one. | {district} ज़िले के लिए {crop} का भाव अभी तक नहीं आया है, इसलिए सबसे पास वाला भाव बताया जा रहा है। | New on 10 December 2026 | |
| 114 | `price_nearest` | It comes from {near} district, about {km} km away. | यह भाव लगभग {km} किलोमीटर दूर {near} ज़िले का है। | New on 10 December 2026 | |
| 115 | `price_none_here_live` | data.gov.in has no {crop} price for {district} district in the last {days} days, so here is the nearest one. | पिछले {days} दिनों में data.gov.in पर {district} ज़िले के लिए {crop} का भाव नहीं आया है, इसलिए सबसे पास वाला भाव बताया जा रहा है। | New on 10 December 2026 | |

## Labels on the page

Shown, not spoken.

| # | Key | English | Hindi | Note | Reviewer: OK, or the correction |
|---|---|---|---|---|---|
| 1 | `title` | Krishi Voice | कृषि वॉइस | The app's name, Krishi Voice, in Devanagari. वॉइस or वॉयस? | |
| 2 | `tagline` | Ask about your farm by speaking. I take you to the right service. | अपनी खेती का सवाल बोलकर पूछिए। सही सेवा तक पहुँचाना मेरा काम है। | Look closely. “सही सेवा तक पहुँचाना मेरा काम है” stands for “I take you to the right service”, to avoid पहुँचाऊँगा / पहुँचाऊँगी. | |
| 3 | `mic_idle` | Press and speak | दबाकर बोलिए |  | |
| 4 | `mic_listening` | Listening. Press to stop | सुना जा रहा है। रोकने के लिए दबाइए | Look closely. “सुना जा रहा है” (passive) in place of “सुन रहा/रही हूँ”. It is on screen while the farmer speaks. | |
| 5 | `mic_thinking` | One moment | एक पल रुकिए |  | |
| 6 | `mic_missing` | This browser cannot listen. Use the box below with a voice keyboard such as Wispr Flow, or open this page in Chrome. | यह ब्राउज़र सुन नहीं सकता। नीचे के बॉक्स में विस्पर फ़्लो जैसे वॉइस कीबोर्ड से लिखिए, या यह पेज क्रोम में खोलिए। |  | |
| 7 | `mic_blocked` | The microphone is blocked. Allow it in the browser, or use the box below. | माइक्रोफ़ोन बंद है। ब्राउज़र में इसकी अनुमति दीजिए, या नीचे का बॉक्स इस्तेमाल कीजिए। |  | |
| 8 | `mic_network` | Listening needs the internet and I cannot reach it. Use the box below. | सुनने के लिए इंटरनेट चाहिए, और वह अभी नहीं मिल रहा है। नीचे का बॉक्स इस्तेमाल कीजिए। |  | |
| 9 | `flow_hint` | Using Wispr Flow? Put the cursor in the box and dictate. Your words are sent on their own. | Wispr Flow इस्तेमाल कर रहे हैं? कर्सर इस बॉक्स में रखकर बोलिए। आपकी बात अपने आप भेज दी जाएगी। |  | |
| 10 | `flow_ears` | The microphone button listens through Wispr Flow. | माइक बटन Wispr Flow के ज़रिए सुनता है। |  | |
| 11 | `flow_down` | Wispr Flow could not be reached, so I am listening with the browser. Please press and speak again. | Wispr Flow से संपर्क नहीं हो पाया, इसलिए अब ब्राउज़र से सुना जाएगा। कृपया दोबारा दबाकर बोलिए। |  | |
| 12 | `rows_market` | Market | मंडी |  | |
| 13 | `rows_variety` | Variety | किस्म |  | |
| 14 | `rows_low` | Lowest | सबसे कम |  | |
| 15 | `rows_high` | Highest | सबसे ज़्यादा |  | |
| 16 | `rows_usual` | Usual price | आम भाव |  | |
| 17 | `rows_unit` | Rupees per quintal | रुपये प्रति क्विंटल |  | |
| 18 | `box_label` | What I heard. You can also type or dictate here. | मुझे जो सुनाई दिया। यहाँ टाइप भी कर सकते हैं, या बोलकर लिखवा सकते हैं। |  | |
| 19 | `send` | Ask | पूछिए |  | |
| 20 | `you_said` | You said | आपने कहा |  | |
| 21 | `play_again` | Play again | फिर से सुनाइए | Look closely. The label of the link that reads the answer again. | |
| 22 | `start_over` | Start over | नए सिरे से शुरू कीजिए |  | |
| 23 | `call_helpline` | Call the farmer helpline | किसान हेल्पलाइन पर कॉल कीजिए |  | |
| 24 | `no_own_voice` | This device has no voice for this language, so the answer is read in English. | इस डिवाइस में हिंदी आवाज़ नहीं है, इसलिए जवाब अंग्रेज़ी में पढ़ा जा रहा है। | Shown when the device has no Hindi voice. | |
| 25 | `no_voice` | This device cannot read answers aloud. Please read the answer on the screen. | यह डिवाइस जवाब बोलकर नहीं सुना सकता। कृपया स्क्रीन पर जवाब पढ़िए। |  | |
| 26 | `server_down` | The app is not reachable just now. Please try again in a moment. | ऐप से अभी संपर्क नहीं हो पा रहा है। कृपया थोड़ी देर में दोबारा कोशिश कीजिए। | Reworded on 10 December 2026 for a polite, positive tone |  |
| 27 | `test_log` | Test log | टेस्ट लॉग |  | |
| 28 | `analysis_link` | Backend analysis | बैकएंड विश्लेषण |  | |
| 29 | `how_decided` | How it decided | फ़ैसला कैसे हुआ? | The label of the link that opens judge mode. | |
| 30 | `remembered` | I remember | मुझे याद है |  | |
| 31 | `can_ask` | You can ask about | आप इनके बारे में पूछ सकते हैं |  | |
| 32 | `prototype_note` | Prototype. The Kannada, Hindi and Tamil text has not yet been checked by speakers of those languages. | यह प्रोटोटाइप है। हिंदी पाठ की जाँच अभी किसी हिंदी जानकार ने नहीं की है। | Shorten to “यह प्रोटोटाइप है।” once this review is done. | |
| 33 | `share` | Send to buyers | खरीदारों को भेजिए |  | |
| 34 | `share_copied` | Copied. Paste it in your group. | कॉपी हो गया। अपने ग्रुप में चिपकाइए। |  | |
| 35 | `sell_hint` | Selling today? Say: I am selling pineapple, 40 rupees each. | आज कुछ बेच रहे हैं? ऐसे बोलिए: हम अनानास बेच रहे हैं, एक का 40 रुपये। |  | |
| 36 | `near_link` | Sellers near me | मेरे पास के विक्रेता |  | |
| 37 | `near_title` | Sellers near you | आपके पास के विक्रेता |  | |
| 38 | `near_find` | Show sellers near me | मेरे पास के विक्रेता दिखाइए |  | |
| 39 | `near_looking` | What are you looking for? Type or dictate, for example pineapple | क्या चाहिए? लिखिए या बोलिए, जैसे अनानास |  | |
| 40 | `near_walk` | Walk there | वहाँ पैदल जाइए |  | |
| 41 | `near_rough` | The seller's place is rough | विक्रेता की जगह अंदाज़न है |  | |
| 42 | `near_note` | Each line is the seller's own words. Krishi Voice has not checked the produce or the price. Your place is used to work out the distance and is not kept. | हर पंक्ति विक्रेता के अपने शब्द हैं। ऐप ने उपज या दाम की जाँच नहीं की है। आपकी जगह केवल दूरी निकालने के लिए ली जाती है, रखी नहीं जाती। |  | |
| 43 | `near_no_place` | This page needs your location to work out who is near. Allow location and press the button again. | पास में कौन है यह जानने के लिए इस पेज को आपकी लोकेशन चाहिए। अनुमति देकर बटन दोबारा दबाइए। |  | |
| 44 | `near_down` | The server cannot be reached. Trying again. | सर्वर तक पहुँच नहीं हो रही। फिर कोशिश हो रही है। |  | |
| 45 | `near_sell` | Selling something? Say it here | कुछ बेचना है? यहाँ बोलिए |  | |
| 46 | `near_keep` | I am coming. Keep it for me | खुद आकर लेना है। रख दीजिए |  | |
| 47 | `near_send` | Send someone to pick it up | लेने के लिए किसी को भेजना है |  | |
| 48 | `near_amount` | How much? For example 5 | कितना चाहिए? जैसे 5 |  | |
| 49 | `near_copy` | Copy the note for the rider | राइडर के लिए नोट कॉपी कीजिए |  | |
| 50 | `near_copied` | Copied | कॉपी हो गया |  | |
| 51 | `near_rider_note` | Krishi Voice does not book or pay a rider. Book one in the parcel app you already use, and paste this note for the rider. | यह ऐप राइडर बुक नहीं करता और भुगतान नहीं करता। जिस पार्सल ऐप का आप उपयोग करते हैं उसमें बुक कीजिए, और यह नोट राइडर के लिए चिपका दीजिए। |  | |
| 52 | `near_taken` | Picked up | ले लिया गया |  | |
| 53 | `near_refused` | Not taken: the quality was not good | नहीं लिया: गुणवत्ता ठीक नहीं थी |  | |
| 54 | `near_cancel` | Nobody is coming | कोई नहीं आ रहा |  | |
| 55 | `near_private` | No name and no phone number is asked for. The seller is told only the code. | नाम या फ़ोन नंबर नहीं माँगा जाता। विक्रेता को केवल कोड बताया जाता है। |  | |
| 56 | `stall_asks` | Buyers who have asked | जिन खरीदारों ने माँगा है |  | |

## Names

| Kind | English | Hindi | Other forms the app also accepts | Reviewer: OK, or the correction |
|---|---|---|---|---|
| Service | Weather and rain | मौसम और बारिश | | |
| Service | Pest and disease advisory | कीट और रोग सलाह | | |
| Service | Mandi price | मंडी भाव | | |
| Service | Crop insurance | फसल बीमा | | |
| Service | PM-KISAN payments | पीएम किसान का पैसा | | |
| Service | Farmer helpline | किसान हेल्पलाइन | | |
| District | Tumakuru | तुमकुरु | तुमकूरु, तुमकुरू, तुमकुर, तुमकूर, टुमकुर, तुम्कुर, tumkur, tumakuru | |
| District | Kolar | कोलार | कोलर, kolar, kolara | |
| District | Mandya | मंड्या | मांड्या, मंडया, मांडया, mandya | |
| District | Mysuru | मैसूरु | मैसूर, मैसुरु, मैसुर, मैसूरू, mysore, mysuru | |
| District | Bengaluru Urban | बेंगलुरु शहरी | बेंगलुरु, बेंगलूरु, बेंगलुरू, बेंगलूर, बैंगलोर, बेंगलोर, बंगलौर, बंगलोर, बैंगलुरु, बंगलुरु, bangalore, bengaluru | |
| District | Hassan | हासन | हसन, हस्सन, hassan | |
| District | Belagavi | बेलगावी | बेलगाम, बेलगांव, बेळगावी, बेलगावि, belgaum, belagavi | |
| District | Dharwad | धारवाड़ | धारवार, dharwad, dharwar | |
| District | Ballari | बल्लारी | बेल्लारी, बेलारी, बलारी, बळ्ळारी, bellary, ballari | |
| District | Kalaburagi | कलबुर्गी | कलबुरगी, कलबुरागी, कलबुर्गि, गुलबर्गा, गुलबर्ग, gulbarga, kalaburagi | |
| District | Shivamogga | शिवमोग्गा | शिवमोगा, शिमोगा, शिवमोग्ग, शिमोग्गा, shimoga, shivamogga | |
| District | Davanagere | दावणगेरे | दावनगेरे, दावणगेरा, दावनगेरा, दावणगिरी, दावनगिरी, दावणगेरी, davangere, davanagere | |
| District | Bagalkote | बागलकोट | बागलकोटे, बगलकोट, bagalkote, bagalkot | |
| District | Bengaluru North | बेंगलुरु उत्तर | बेंगलुरू उत्तर, बैंगलोर उत्तर, बेंगलुरु ग्रामीण, बेंगलुरू ग्रामीण, बैंगलोर ग्रामीण, बेंगलुरु रूरल, बैंगलोर रूरल, दोड्डबल्लापुर, bengaluru north, bangalore north, bengaluru rural, bangalore rural, doddaballapura, doddaballapur | |
| District | Bengaluru South | बेंगलुरु दक्षिण | बेंगलुरू दक्षिण, बैंगलोर दक्षिण, रामनगर, रामनगरा, रामानगर, bengaluru south, bangalore south, ramanagara, ramanagar, ramanagaram | |
| District | Bidar | बीदर | बिदर, bidar | |
| District | Chamarajanagara | चामराजनगर | चामराजनगरा, चामराजानगर, chamarajanagara, chamarajanagar, chamrajnagar, chamarajnagar | |
| District | Chikkaballapura | चिक्कबल्लापुर | चिकबल्लापुर, चिक्कबल्लापुरा, चिक्काबल्लापुर, chikkaballapura, chikkaballapur, chikballapur, chickballapur | |
| District | Chikkamagaluru | चिक्कमगलूरु | चिकमगलूर, चिक्कमगलूर, चिकमंगलूर, चिक्कमगलुरु, chikkamagaluru, chikkamagalur, chikmagalur, chickmagalur | |
| District | Chitradurga | चित्रदुर्ग | चित्रदुर्गा, chitradurga | |
| District | Dakshina Kannada | दक्षिण कन्नड़ | दक्षिण कन्नडा, मंगलुरु, मंगलूरु, मंगलौर, मैंगलोर, मंगलोर, dakshina kannada, south canara, south kanara, mangaluru, mangalore | |
| District | Gadag | गदग | गडग, gadag | |
| District | Haveri | हावेरी | हवेरी, haveri | |
| District | Kodagu | कोडगु | कोडागु, कूर्ग, कुर्ग, मडिकेरी, kodagu, coorg, madikeri | |
| District | Koppal | कोप्पल | कोप्पळ, koppal, koppala | |
| District | Raichur | रायचूर | रायचुर, raichur, raichuru, raichoor | |
| District | Udupi | उडुपी | उडुपि, उदुपी, udupi, udipi | |
| District | Uttara Kannada | उत्तर कन्नड़ | उत्तर कन्नडा, कारवार, uttara kannada, north canara, north kanara, karwar | |
| District | Vijayapura | विजयपुरा | विजयपुर, बीजापुर, बिजापुर, vijayapura, vijayapur, bijapur | |
| District | Vijayanagara | विजयनगर | विजयनगरा, होसपेट, होसपेटे, vijayanagara, vijayanagar, hosapete, hospet | |
| District | Yadgir | यादगीर | यादगिरि, यादगिर, यादगिरी, yadgir, yadgiri, yadagiri | |
| Crop | ragi | रागी | मड़ुआ, मंडुआ, नाचनी, ragi, finger millet, mandua, madua, nachni | |
| Crop | paddy | धान | चावल, paddy, rice, dhan, dhaan, chawal, chaval | |
| Crop | tomato | टमाटर | टमाटो, tomato, tomatoes, tamatar, tamaatar | |
| Crop | maize | मक्का | मकई, मक्की, भुट्टा, maize, corn, makka, makki, makai, bhutta | |
| Crop | cotton | कपास | cotton, kapas, kapaas | |
| Crop | groundnut | मूंगफली | मूँगफली, groundnut, peanut, mungfali, moongfali, moongphali, mungphali | |
| Crop | sugarcane | गन्ना | ईख, ऊख, sugarcane, ganna, ganne | |
| Crop | arecanut | सुपारी | arecanut, areca, supari | |
| Crop | onion | प्याज़ | कांदा, onion, onions, pyaz, pyaaz, pyaj, pyaaj, kanda | |
| Crop | jowar | ज्वार | जवार, jowar, jwar, sorghum, jola | |
| Crop | bajra | बाजरा | bajra, pearl millet, sajje | |
| Crop | wheat | गेहूँ | गेहूं, wheat, gehu, gehun, godhi | |
| Crop | tur (red gram) | अरहर | तूर, तुअर, tur, toor, arhar, red gram, pigeon pea, togari | |
| Crop | Bengal gram (chana) | चना | bengal gram, chana, channa, chickpea, kadale | |
| Crop | green gram (moong) | मूंग | मूँग, green gram, moong, mung | |
| Crop | black gram (urad) | उड़द | उरद, black gram, urad, urd, uddu | |
| Crop | horse gram | कुलथी | horse gram, horsegram, kulthi, huruli | |
| Crop | cowpea | लोबिया | cowpea, lobia, alasande | |
| Crop | soybean | सोयाबीन | soybean, soyabean, soya | |
| Crop | sunflower | सूरजमुखी | sunflower, surajmukhi | |
| Crop | safflower | कुसुम | safflower, kusum, kardi | |
| Crop | sesame | तिल | sesame, til, gingelly | |
| Crop | chilli | मिर्च | मिर्ची, chilli, chillies, chili, mirchi, mirch | |
| Crop | black pepper | काली मिर्च | pepper, black pepper | |
| Crop | coconut | नारियल | coconut, nariyal | |
| Crop | copra | खोपरा | copra, kobbari | |
| Crop | banana | केला | banana, bananas, kela, plantain | |
| Crop | mango | आम | mango, mangoes, aam | |
| Crop | grapes | अंगूर | grape, grapes, angur, angoor | |
| Crop | pomegranate | अनार | pomegranate, anar | |
| Crop | papaya | पपीता | papaya, papita | |
| Crop | sapota | चीकू | sapota, chikoo, chiku | |
| Crop | potato | आलू | potato, potatoes, aloo, alu | |
| Crop | brinjal | बैंगन | brinjal, eggplant, baingan, badane | |
| Crop | cabbage | पत्ता गोभी | पत्तागोभी, बंद गोभी, cabbage | |
| Crop | beans | बीन्स | फ्रेंच बीन, beans, french beans | |
| Crop | okra | भिंडी | okra, ladies finger, lady finger, bhindi, bendekai | |
| Crop | turmeric | हल्दी | turmeric, haldi, arishina | |
| Crop | ginger | अदरक | ginger, adrak | |
| Crop | coffee | कॉफ़ी | कॉफी, coffee | |
| Crop | cardamom | इलायची | cardamom, elaichi | |
| Crop | tobacco | तंबाकू | तम्बाकू, tobacco | |
| Crop | silk cocoons | रेशम कोकून | कोकून, cocoon, cocoons, silk cocoon | |
| Crop | marigold | गेंदा | marigold, genda | |
| Crop | chrysanthemum | गुलदाउदी | सेवंती, chrysanthemum, sevanthi | |
| Crop | jasmine | चमेली | मोगरा, jasmine, mallige | |
| Crop | rose | गुलाब | roses, rose flower, gulab | |
| Crop | garlic | लहसुन | garlic, lahsun | |
| Crop | carrot | गाजर | carrot, carrots, gajar | |
| Crop | coriander | धनिया | coriander, dhania | |
| Crop | drumstick | सहजन | drumstick, moringa | |
| Crop | watermelon | तरबूज | watermelon | |
| Crop | lemon | नींबू | lemon, lime, nimbu | |
| Crop | guava | अमरूद | guava, amrud | |
| Crop | cashew | काजू | cashew, kaju | |
| Topic the app says it cannot answer | fertilizer and nutrients | खाद और पोषक तत्व | | |
| Topic the app says it cannot answer | farm animals | पशुपालन | | |
| Topic the app says it cannot answer | seeds, varieties and sowing | बीज, किस्म और बुवाई | | |
| Topic the app says it cannot answer | farm machinery | कृषि यंत्र | | |
| Topic the app says it cannot answer | relief for crop loss | फसल नुकसान का मुआवज़ा | | |
| Topic the app says it cannot answer | loans and subsidies | ऋण और सब्सिडी | | |
| Topic the app says it cannot answer | irrigation and borewells | सिंचाई और बोरवेल | | |
| Topic the app says it cannot answer | soil testing | मिट्टी की जाँच | | |
| Topic the app says it cannot answer | other government schemes | अन्य सरकारी योजनाएँ | | |

Hindi names are matched as whole words. The nukta dot, the two nasal marks and a nasal letter written out
before a consonant make no difference: प्याज and प्याज़, मूँगफली and मूंगफली are read as one word.

## Words the app listens for

The app has no language model. It chooses a service by finding these words in the sentence. A strong word
counts 2 and a weak word counts 1. If a word farmers in your district use is missing, write it in the last column.

A Hindi word in the list is matched as a whole word, with its plural and oblique forms: कीड़ा also matches
कीड़े and कीड़ों, पत्ती also matches पत्तियां and पत्तियों. So only the basic form needs to be in the list.

| Service | Hindi words (weight) | Words in Latin letters | Missing words to add |
|---|---|---|---|
| Weather and rain | बारिश (2), बरसात (2), वर्षा (2), मौसम (2), पूर्वानुमान (2), मानसून (2), बरसेगा (2), बरसेगी (2), वेदर (2) | rain, rains, raining, rainfall, weather, forecast, monsoon, barish, baarish, mausam, male, havamana, mazhai, barsaat, barsat, barsega, barsegi | |
| Pest and disease advisory | कीट (2), कीड़ा (2), रोग (2), बीमारी (2), इल्ली (2), छेदक (2), सुंडी (2), फफूंद (2), कीटनाशक (2), छिड़काव (2), छिड़कना (2), छिड़कूँ (2), छिड़कें (2), दवा (2), दवाई (2), स्प्रे (2), पीला (1), पीली (1), पीलापन (1), पत्ता (1), पत्ती (1), धब्बा (1), सूख (1), सूखा (1), सूखी (1), मुरझा (1), नुकसान (1), खराब (1), बर्बाद (1), नष्ट (1) | pest, pests, insect, insects, worm, worms, armyworm, disease, fungus, borer, borers, blight, virus, mosaic, spray, pesticide, yellow, yellowing, leaves, leaf, spots, patches, eating, wilting, damage, damaged, keeta, roga, hula, hulu, keeda, poochi, keede, keedon, kida, kide, keet, keetnashak, rog, bimari, beemari, sundi, dawa, dawai, davai, chhidkav, chidkav, peela, peele, peeli, pila, pili, patte, pattiyan, patton, dhabba, dhabbe, sookh, sookha, sookhi, murjha, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| Mandi price | भाव (2), दाम (2), कीमत (2), रेट (2), मंडी (2), बाज़ार (2), मूल्य (2), दर (2), बेचना (1), बेचने (1), बेचूँ (1), बेचनी (1), बेच (1), बिक्री (1) | price, prices, rate, rates, mandi, market, sell, selling, cost, costs, bele, dara, dharane, bhav, bhaav, daam, keemat, vilai, kimat, bazaar, bazar, bechna, bechne, bechni, bechun, bech, bikri | |
| Crop insurance | बीमा (2), इंश्योरेंस (2), इंशुरेंस (2), इन्शुरन्स (2), क्लेम (1), दावा (1), मुआवज़ा (1), नुकसान (1), खराब (1), बर्बाद (1), नष्ट (1), हानि (1), घाटा (1) | insurance, insured, pmfby, bima, beema, vime, kaapeedu, fasal bhima, claim, compensation, damage, damaged, loss, muavza, muawza, muaavza, nuksan, nuksaan, kharab, kharaab, barbad, barbaad | |
| PM-KISAN payments | पीएम किसान (2), पी एम किसान (2), पीएमकिसान (2), pm किसान (2), किसान सम्मान (2), सम्मान निधि (2), किस्त (2), किश्त (2) | pmkisan, pm kisan, pm-kisan, kisan samman, installment, instalment, kantu, kist, kisht, samman nidhi | |
| Farmer helpline | हेल्पलाइन (2), हेल्पलाईन (2), कॉल सेंटर (2), सहायता नंबर (2) | helpline, call centre, call center, toll free | |

The app has no checked source for these topics. A sentence with one of these words, and no clear word of a
service, gets "I cannot answer questions about ..." and the helpline. Farm animals are never sent to the
plant pest line, the mandi price or crop insurance; fertilizer, seed and machines are never sent to the mandi
price.

| Topic | Words | Missing words to add |
|---|---|---|
| loans and subsidies | loan, loans, subsidy, subsidies, credit card, ऋण, कर्ज़, कर्ज, सब्सिडी, अनुदान | |
| relief for crop loss | compensation, relief, parihara, मुआवज़ा, मुआवजा, राहत | |
| fertilizer and nutrients | fertilizer, fertilizers, fertiliser, fertilisers, manure, urea, dap, npk, potash, nutrient, nutrients, compost, khad, khaad, gobbara, खाद, उर्वरक, यूरिया, डीएपी | |
| farm animals | cow, cows, buffalo, buffaloes, goat, goats, sheep, poultry, hen, hens, chicken, cattle, dairy, milk, calf, bullock, fish, fishery, veterinary, gaay, gai, bhains, bakri, murgi, doodh, गाय, भैंस, बकरी, मुर्गी, पशु, दूध, मछली, बैल | |
| seeds, varieties and sowing | seed, seeds, variety, varieties, sowing, sow, planting, transplanting, nursery, seedling, seedlings, beej, buvai, bitthane, बीज, बुवाई, बुआई, किस्म, रोपाई | |
| farm machinery | tractor, tractors, tiller, harvester, machinery, machine, machines, ट्रैक्टर, मशीन, कृषि यंत्र | |
| irrigation and borewells | irrigation, borewell, drip, sprinkler, sinchai, pumpset, सिंचाई, बोरवेल, ड्रिप | |
| soil testing | soil, मिट्टी | |
| other government schemes | scheme, schemes, yojana, yojane, योजना | |

| Meaning | Words | Missing words to add |
|---|---|---|
| Yes | yes, yeah, yep, right, correct, ok, okay, haudu, howdu, houdu, sari, haan, sahi, theek, aama, aamam, seri, हाँ, सही, ठीक, बिल्कुल, बिलकुल, ओके | |
| No | no, nope, wrong, illa, alla, tappu, nahi, nahin, galat, illai, vendam, नहीं, नही, गलत | |
| A negated yes, taken as no | not, isn t, wasn t, sahi nahi, theek nahi, sari illa, sari illai, सही नहीं, सही नही, ठीक नहीं, ठीक नही | |
| Tomorrow | tomorrow, naale, naalai, kal, कल | |
| A follow-up | tomorrow, next week, and in, what about, also, kal, कल, अगले हफ़्ते, अगले सप्ताह | |
| A later day (carried to a forecast, never to a price) | tomorrow, naale, naalai, kal, कल, next week, अगले हफ़्ते, अगले सप्ताह | |
| Small joining words. A follow-up may hold these beside a place, a crop or a day. They must say nothing on their own: please strike out any that could be the main word of a question | and, in, at, for, of, the, a, an, then, now, too, please, district, or, on, how, what, about, is, it, be, will, same, as, there, that, today, much, my, ok, okay, so, aur, mein, me, ka, ke, ki, bhi, kya, kaisa, kaisi, hai, aaj, kitna, kitne, kitni, mattu, alli, jille, zila, jila, hege, hegide, eshtu, yeshtu, ivattu, enu, yenu, eppadi, evvalavu, evlo, enna, innaikku, और, में, का, के, की, भी, तो, अब, क्या, कृपया, पर, वहां, कैसा, कैसी, है, हैं, रहेगा, रहेगी, होगा, होगी, आज, वही, कितना, कितने, कितनी, मेरा, मेरी, मेरे, जिल | |
| How much. Beside a crop, with nothing else, it is a weak hint of a price question | how much, kitna, kitne, kitni, eshtu, yeshtu, evvalavu, evlo, कितना, कितने, कितनी | |
| Asks for a chemical or a dose (always refused) | dose, dosage, how much to spray, which pesticide, which medicine, ml per, kaun si dawa, kaunsi dawa, kaun si dawai, kaunsi dawai, kaun sa keetnashak, kaunsa keetnashak, kitni dawa, kitni dawai, kitna chhidkav, khurak, khuraak, खुराक, डोज़, कौन सी दवा, कौनसी दवा, कौन सी दवाई, कौन सा कीटनाशक, कितनी दवा, कितना छिड़काव | |
| A plain word for an amount (brings the refusal inside a pest question; chooses nothing on its own) | मात्रा, matra, maatra | |

Hindi words are matched whole, so there is no list of look-alike words to set aside.

## Test sentences

The sentences judge mode offers, and the five of the listening check. Would a farmer say it this way?

| # | English | Hindi | Reviewer: OK, or how a farmer would say it |
|---|---|---|---|
| 1 | Will it rain in Tumakuru this week? | क्या इस हफ़्ते तुमकुरु में बारिश होगी? | |
| 2 | And tomorrow? | और कल? | |
| 3 | My ragi leaves are turning yellow | मेरी रागी के पत्ते पीले पड़ रहे हैं | |
| 4 | When can I claim crop insurance? | फसल बीमा का क्लेम कब कर सकते हैं? | |
| 5 | My crop is damaged | मेरी फसल खराब हो गई है | |
| 6 | I want to sell my tomato | मुझे अपना टमाटर बेचना है | |
| 7 | Rain | बारिश | |
| 8 | What is the tomato price in Kolar today? | आज कोलार में टमाटर का भाव क्या है? | |
| 9 | Which pesticide should I spray, and what dose? | कौन सा कीटनाशक छिड़कूँ, और कितनी मात्रा? | |
| 10 | I want a loan for a new tractor | मुझे नया ट्रैक्टर खरीदने के लिए लोन चाहिए | |
| 11 | Where do I get my land papers? | मेरी ज़मीन के कागज़ कहाँ मिलेंगे? | |
| 12 | Rain in Mandya or Mysuru | मंड्या या मैसूरु में बारिश | |
| 13 | There is armyworm on my maize | मेरे मक्के में कीड़ा लग गया है | |

## Limits of the Hindi in this prototype

- Standard Hindi, with common loan words. Dakhini and other regional forms spoken in Karnataka are mostly
  not in the lists yet, and Urdu written in its own script is not read.
- A misheard district name is not corrected in Devanagari: only the spellings listed above are known.
- Karnataka only: its 31 districts, and 55 crops.
- The spoken voice is whatever Hindi voice the device has. How it reads numbers and the helpline
  number has not been checked on a real device.

## Sign-off

| Reviewed by | Home district | Date | Lines corrected | Notes |
|---|---|---|---|---|
| | | | | |
