# assets

The pictures the README shows. `python tests/readme_shots.py` makes them again.

| File | What it shows |
|---|---|
| `1_start.png` | The page as it opens, in Kannada, at phone width, with the four language buttons |
| `2_answer_hindi.png` | A rain question for Tumakuru, asked and answered in Hindi |
| `3_said_back_tamil.png` | A spoken question said back in Tamil as the app understood it, for a yes or a no, before any answer |
| `4_buttons.png` | After two misses, in Kannada: four large buttons and the helpline |
| `5_judge_mode.png` | Judge mode on a laptop screen, in English |
| `6_laptop.png` | The farmer's page on a laptop screen, in Kannada |
| `8_backend_analysis.png` | The backend-analysis page on a laptop screen: one conversation, turn by turn |
| `7_price_through_flow.png` | A Kannada price question that came in through the Wispr Flow path, answered from the AGMARKNET report of 4 December 2026 |
| `15_router_answer.png` | The voice service router: Chiguru Crop Care, a made-up agri-input company, on the same page. A dictated question said back, then the knowledge-base answer with its route, and the offer of a field visit by voice |
| `16_router_request_hindi.png` | Hanate Microfinance, a made-up lender, in Hindi: a loan officer's visit asked for by voice, said back, and booked with a number |
| `17_setup_page.png` | The setup page on a laptop screen: a dairy cooperative set up from a pasted list of questions and answers, and the check of where each test question goes |

What is real in them: the page, the server, the rules, and the forecast, which is the reply
api.open-meteo.com gave for Tumakuru on 27 November 2026 (`tests/recorded_open_meteo_reply.json`), with
the clock set to that day. What is not: the microphone and the loudspeaker are stand-ins. So the
pictures show the layout and the wording, not how well a browser hears any of the four languages.

`8_backend_analysis.png` is the backend-analysis page (`/analysis`) for a test conversation. It is also made by
`tests/ui_check.py`: the price rows in it are real, and the rain answers listed in its table use the made-up
test forecast.

`7_price_through_flow.png` is made by `tests/ui_check.py` too, not `readme_shots.py`. In it the
price row is real (data.gov.in, 4 December 2026) and the clock is set to 5 December 2026. A stand-in takes the
place of Wispr Flow and of the microphone, so it shows what the app does with Flow's words, not how Flow hears.

`9_follows_the_language.png` is made by `tests/ui_check.py` as well (`23_follows_the_language.png`). Its
forecast is made-up test data, and the words were inserted in one step in place of Wispr Flow.

`10_seller_listed.png` and `11_buyer_sees_seller.png` are made by `tests/ui_check.py` too
(`24_seller_listed.png`, `25_buyer_sees_seller.png`). The place of each phone is made up, fifty metres apart.

`14_seller_is_asked.png`, `12_buyer_code.png` and `13_seller_hears_code.png` are from the same check
(`25b_seller_is_asked.png`, `26_buyer_code.png`, `27_seller_hears_code.png`): the seller's phone reading a
buyer's request with a yes and a no, the buyer's code and note after the seller's yes, and the seller's phone
showing the same code.

All the pictures were remade on 9 December 2026, when the row of customers (the voice service router) was added
at the top of the page. `15` to `17` are made by `tests/readme_shots.py`; the companies in them are made up, and
the request numbers are sent nowhere.

The other screenshots that `tests/ui_check.py` saves (into `ui_check_output/`) use a made-up test forecast.
Do not present those as real answers.
