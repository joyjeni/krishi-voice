# Open data sources: what the app can use, and what it cannot

Checked on 5 December 2026. The question was: which live, open sources could give better answers
(a daily crop price, today's schemes) or could be used to check an answer, the way Open-Meteo gives
the forecast today?

The rule the app keeps: an answer comes from a named source, or the app says it has none. A source
is taken into the app only when it is official or openly licensed, can be read by a program without
getting round a login or a captcha, and its terms allow this use.

## Usable now, with no key

| Source | What it gives | Terms | In the app |
|---|---|---|---|
| [Open-Meteo forecast API](https://open-meteo.com/) | Daily rain and its chance for a place, 7 to 16 days | No key and no sign-up. Free for non-commercial use, under 10,000 calls a day. Data under CC BY 4.0, so the source must be named. See [terms](https://open-meteo.com/en/terms). | Yes: every weather answer. The card names it. |
| [Open-Meteo geocoding API](https://open-meteo.com/en/docs/geocoding-api) | The place, district and state of a town name | Same terms | Not yet. Tried once on 5 December: "Hubballi" came back as Dharwad district, Karnataka. It could let the app take a taluk town ("in Hubballi") instead of asking for the district. |
| [Kisan Call Centre records, data.gov.in](https://www.data.gov.in/resource/kisan-call-centre-kcc-transcripts-farmers-queries-answers) | What farmers asked, by state, district and month | Government Open Data License - India | Yes, for tests only: 120 Karnataka calls are the basis of the test questions. |
| [Local Government Directory](https://www.data.gov.in/resource/local-government-directory-lgd-sub-districts) | The official list of districts and sub-districts (taluks) | Government Open Data License - India | Not yet. It is the list to check a taluk-to-district table against. |

Open-Meteo's free service is for non-commercial use. A paid product needs their paid plan, or its
own copy of the open-source server. This matters for the start-up plan, not for the hackathon.

## Official, but needs a key or an approval

| Source | What it gives | What is needed | Note |
|---|---|---|---|
| data.gov.in mandi prices: [Variety-wise Daily Market Prices Data of Commodity](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity) | Minimum, maximum and modal price by market, commodity, variety and day, from AGMARKNET (Directorate of Marketing and Inspection). Government Open Data License - India | A data.gov.in account and its API key for regular use | **Used since 5 December 2026.** Its API answers: for Karnataka on 4 December 2026 it held 544 rows (420 distinct) from 64 markets in 28 districts. The 293 rows whose commodity the app has a crop for are in `data/mandi/karnataka_2026-12-04.csv`. They were read on 5 December with the public sample key the page itself gives, which returns 10 rows a call. With the owner's own key in `DATA_GOV_IN_API_KEY` the app reads the newest day live (`krishi_voice/mandi.py`). The other price page, "Current Daily Price of Various Commodities from Various Markets (Mandi)", said on 5 December that its API does not exist. |
| [India Meteorological Department APIs](https://api.imd.gov.in/public/api_reference.html) | City forecast for 7 days, district nowcast, district rainfall, district warnings | A [request to IMD](https://city.imd.gov.in/citywx/api_request.php) to allow the server's address | The national forecaster. With it, a weather answer could be checked against IMD, and district warnings could be read out. |
| [Bhashini](https://bhashini.gov.in/) | Speech recognition, text to speech and translation for Indian languages, Kannada included | Registration and an API key | Would replace the browser's speech recognition, which works only in Chrome and cannot be tuned. |

The app reads these reports two ways: the live API when a key is set, and then nothing else; or, with no key,
the dated files in `data/mandi`. An answer is only ever a report read back: market, lowest, highest and usual price, the date, and how many days old it is.

## Official, but no way in for a program

| Source | Why not |
|---|---|
| [PM-KISAN status](https://pmkisan.gov.in/BeneficiaryStatus_New.aspx) | Asks for the farmer's registration number, a captcha and a one-time password sent to the farmer's phone. The app must not get round these. The PM-KISAN datasets on data.gov.in have no API. |
| PMFBY (crop insurance) | No open API was found. A policy can be seen only by the farmer, the bank or the insurer. |
| [myScheme](https://www.myscheme.gov.in/) | A portal to search government schemes. No open, no-key API for the list of schemes was found. API Setu is the government's API platform and lists myScheme as a partner; access is by registration. |
| [AGMARKNET](https://agmarknet.gov.in) and the Karnataka agricultural marketing reports | Daily reports on web pages. No documented API was found. |
| [Varuna Mitra, KSNDMC](https://ksndmc.org/Content/Documents/General/KSNDMC_Objectives_en.pdf) | Karnataka's 24-hour rain helpline: forecast for two days at hobli and gram panchayat level, by phone (92433 45433). A phone line, not a data feed. The app could give this number with a weather answer. |

## Not used

Sites that show mandi prices again (kisandeals.com, napanta.com and others) take their figures
from AGMARKNET and the APMCs. They are not the source, their terms do not offer the data for
re-use, and reading them by program would be scraping. The app does not use them.

## What follows for the app

1. With the owner's data.gov.in key set, prices come only from the live service, for today and the 29 days before it, newest day first: the last 7 days in every district before anything older. Without a key, they come from the dated file of 4 December 2026. Either way the answer says the date and how many days ago it was reported.
2. Schemes: the app keeps the two fixed lines it has (PM-KISAN, crop insurance) and says it cannot
   answer on other schemes. There is no open list to read "today's schemes" from.
3. Checking an answer against a second source is possible for weather only, and only after IMD
   allows access.
4. Taluk towns can be added from the Local Government Directory, with Open-Meteo's geocoding as the
   check. Today the app asks for the district when it hears a town it does not know.
