# Sellers nearby: sold by voice, found by a buyer fifty metres away

Written 8 December 2026. The code is `krishi_voice/nearby.py`; the buyer's page is `/near`.

## The gap

A farmer brings pineapples to a street corner. Fifty metres away, people in an office and in the flats above
would buy them, and do not know the farmer is there. The farmer has no delivery partner and no way to tell
them. By evening the fruit is unsold.

Apps that list street sellers on a map exist already (see the end of this page). A listing is only useful
while it is true: this fruit, this price, this corner, now. A seller with a cart will not type that into an app
several times a day. That is the part voice can change.

## What was built

**The seller says one sentence.** In Kannada, Hindi, Tamil or English, into the same page as the rest of
Krishi Voice, with Wispr Flow or the round button:

> ನಾನು ಅನಾನಸ್ ಮಾರುತ್ತಿದ್ದೇನೆ, ಒಂದಕ್ಕೆ 40 ರೂಪಾಯಿ
> (I am selling pineapple, 40 rupees each)

**The app says it back and asks.** "I understood this: you are selling pineapple, 40 rupees each. Shall I
show this to buyers nearby, with the place where you are now, until 18:05? Say yes or no." Nothing is shown
to anyone yet.

**After the yes it is listed.** The phone's own location goes with the yes. The listing holds four things: the
item, the price as it was said, the place, the time. It ends by itself after four hours. The seller's card has
two buttons: **Send to buyers**, which hands a ready message with a walking link to the phone's share sheet
(for the flats' or the office's group), and **Stop showing me**.

**A buyer opens `/near`.** One press, **Show sellers near me**, and the page lists every seller within 2 km,
nearest first: "Pineapple. 40 rupees each. About 50 m from you. Said by the seller at 14:05. Here until
18:05", and **Walk there**. The buyer can type or dictate what they want, in any of the four languages.

<img src="../assets/10_seller_listed.png" width="260" alt="The seller's phone, in Tamil: the listing card says buyers within 2 km can now see pineapple at 40 rupees each until 12:00, with a Send to buyers button and a Stop showing me button"> <img src="../assets/11_buyer_sees_seller.png" width="260" alt="The buyer's page: pineapple, 40 rupees each, about 50 m from you, said by the seller at 08:00, here until 12:00, and a Walk there button">

Both pictures are from the automated page check, with a made-up place for each phone.

## The rules

1. Only a sentence that says, in the first person, "I am selling ..." is an offer. A question never is:
   "selling price of onion in Kolar" and "I am selling tomato, what is the mandi price?" go to the price
   service as before. None of the 1,423 spoken questions of the Karnataka set is taken for an offer.
2. The offer is said back and listed only after a yes. This is done for typed words too, because a listing
   shows where the seller is.
3. The place is the phone's location at the moment of the yes. If the phone gives none, nothing is listed and
   the app says why.
4. One item to a sentence. Two items, or an item the app does not know: nothing is listed, and the app asks
   again.
5. The price is the number next to the rupee word, or the only number in the sentence. A price for several
   ("2 kg for 50") is not turned into a price for one: the listing goes "without a price", and the say-back
   tells the seller so.
6. A listing ends after 4 hours. A seller holds 5 at most. Saying the same item again replaces the listing.
7. A buyer's place is used to work out the distance and is not kept: no conversation is made for it, and it is
   written to no log. The buyer's page keeps nothing in the browser.
8. The app does not check the produce or the price, and says so to the seller and to the buyer. Every listing
   is shown as the seller's own words. A word such as "organic" in the sentence is not shown.

## Where Wispr Flow does the work

| | |
|---|---|
| The seller cannot type a listing | Flow writes the sentence. The app hands Flow the names a seller is likely to say: the 55 crops and seven more street fruits (pineapple, orange, apple, jackfruit, sweet lime, muskmelon, custard apple), as `dictionary_context` |
| A wrong word would publish a wrong listing | The same say-back as every spoken question: nothing is listed on Flow's word alone |
| The yes | While an offer is waiting, Flow is handed the yes and no words first |
| The buyer | The box on `/near` takes dictation from the Flow app like any text box |
| The Flow app's own dictionary | `flow/dictionary_<lang>.csv` now carries the seven fruits too |

## What is tested and what is not

| | |
|---|---|
| Reading an offer in the four languages: item, price, unit; what is not an offer | 65 tests in `tests/test_nearby.py`, as text |
| Nothing listed before the yes; nothing listed without a place; the no; Stop showing me; four-hour end | Tested |
| Seller on one phone-sized page and buyer on another, fifty metres apart; the share message; no place | 13 page checks in headless Chromium (`tests/ui_check.py`), with a made-up location for each |
| A real phone's location, indoors and on the street | Not tried. Indoors a phone can be tens of metres off, so distances are always said as "about" |
| A seller's real voice through Wispr Flow, and how Flow writes a spoken price | Not tried. Prices are read from digits in any of the four scripts; number words are read in English only |
| The Kannada, Hindi and Tamil lines | Written on 8 December 2026 and not yet checked by speakers (the three review sheets list them) |

## Limits to state plainly

- Anyone who can open the page can list. There is no check that the seller is a farmer, or is where the phone
  says, or exists. A deployment for an organisation would give its own sellers a code. Not built.
- Listings live in the server's memory. A restart clears them.
- The app shows a place and a price. It takes no order and no payment.
- A street seller's place is published only by the seller's own yes, for four hours, and can be withdrawn at
  once. Whether a seller may stand at a given spot is a matter for the city's vending rules, not the app.

## Who would pay for this

A judgement, not market research. Nobody has been asked yet.

- The buyers are organisations that already have sellers or buyers and want the other side: farmer producer
  organisations and cooperatives that run their own stalls and vans; apartment and office community apps that
  already have the residents; programmes that bring street sellers online. The government's PM SVANidhi
  scheme alone reports more than 75 lakh street vendors reached
  ([PIB, 30 May 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/may/doc2026530879701.pdf)).
- What they would pay for is the part they lack: a listing a seller can keep true by saying one sentence, in
  the seller's own language, confirmed before it is shown.
- A free app for the public to find sellers is not that business. It has been tried several times:
  [myHawkr](https://apps.apple.com/in/app/myhawkr/id1599668032),
  [Rehriwale](https://apps.apple.com/us/app/-/id6504025274),
  [Street Saathi](https://nasvinet.org/street-saathi-mobile-app/) and, in 2017,
  [eBaajaar](https://thebetterindia.com/122864/you-can-buy-fresh-veggies-from-street-vendors-bargain-all-through-an-app).
  None of those listings is made by voice in the seller's language, as far as their own pages say.
