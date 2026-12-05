# data

A mandi price can come from three places, and from nowhere else. The app never works a price out.

## 1. `mandi/`: dated reports from AGMARKNET

`mandi/karnataka_2026-12-04.csv` holds 293 rows for Karnataka for 4 December 2026, from the dataset
"Variety-wise Daily Market Prices Data of Commodity" on data.gov.in
(https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity), which names AGMARKNET and
the Directorate of Marketing and Inspection as its source and is published under the Government Open Data
License - India. Prices are rupees per quintal.

- The source had 544 rows for that day, 420 of them distinct. The 293 kept are the distinct rows whose
  commodity the app has a crop for. 28 of the 31 districts have a row; Hassan, Tumakuru and Yadgir had none.
- The rows were read on 5 December 2026, through the dataset's own API, and checked with a checksum.
- Columns and spellings are the source's own:
  `State,District,Market,Commodity,Variety,Grade,Arrival_Date,Min_Price,Max_Price,Modal_Price`.
  `krishi_voice/mandi.py` holds the table that matches the source's district and commodity names to the app's.
- To add a day, put another file of the same layout in `mandi/`. A row that cannot be read is skipped and
  counted, never repaired.

An answer gives the market, the usual (modal), lowest and highest price, the date, and how many days old the
report is. A price from this file is never called today's price.

## 2. The live service

With `DATA_GOV_IN_API_KEY` set (see `.env.example`), the app asks the same dataset for today and the six days
before it, newest first, and keeps each day for 30 minutes. If the service cannot be reached it falls back to
the files above.

## 3. `prices.csv`: the owner's own rows

It ships with the header and no rows. It is used when the reports have nothing for a district and crop.

    market,crop,date,price_rs_per_quintal
    Kolar,tomato,2026-11-27,<price>

- `market`: a district the app knows (see `krishi_voice/catalogue.py`)
- `crop`: a crop the app knows
- `date`: the day the price was reported, as YYYY-MM-DD
- `price_rs_per_quintal`: a number

Do not add example or estimated prices to any of these: the app would speak them to a farmer as real.
