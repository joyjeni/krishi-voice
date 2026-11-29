# data

`prices.csv` is the only place a mandi price can come from. It ships with the header and no rows,
so the app says "No price file is loaded in this prototype, so I will not guess a price."

To add prices, append rows you have taken from a source you can name:

    market,crop,date,price_rs_per_quintal
    Kolar,tomato,2026-11-27,<price>

- `market`: a district the app knows (see `krishi_voice/catalogue.py`)
- `crop`: a crop the app knows (see `krishi_voice/catalogue.py`)
- `date`: the day the price was reported, as YYYY-MM-DD
- `price_rs_per_quintal`: a number

A row that cannot be read is skipped. The app reads the file again whenever it changes.
Do not add example or estimated prices: the app would speak them to a farmer as real.
