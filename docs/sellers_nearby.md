# Sellers nearby: sold by voice, found by a buyer fifty metres away

Written 8 December 2026. The code is `krishi_voice/nearby.py`; the buyer's page is `/near`.

## The gap

A small business sells fresh fruit, vegetables or flowers from a cart, a basket or a stall: a grower who has
brought pineapples to a corner, a vegetable seller, a woman with jasmine. Fifty metres away, people in an office
and in the flats above would buy, and do not know the seller is there. The seller has no delivery partner and no
way to tell them. By evening the produce is unsold.

Apps that list such sellers on a map exist already (see the end of this page). A listing is only useful
while it is true: this item, this price, this corner, now. A seller with a cart will not type that into an app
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

## Picking it up, with no names and no numbers

Added later on 8 December 2026. The buyer may not want to walk, and neither side should have to hand a phone
number to a stranger.

1. On `/near` the buyer may say how much: a number is enough ("5"), and "5 kilos" or "2 dozen" is read too.
   With no number the request goes without an amount. Then the buyer presses **I am coming. Keep it for me**
   or **Send someone to pick it up**. No name and no number is typed. **Nothing is kept yet and there is no
   code yet:** the buyer's page says "Asked: tomato, 5 kg. Waiting for the seller to say yes."
2. The seller's phone, which is watching its own listing, reads the request out: "A buyer asks for tomato,
   5 kg. Can you keep it? Say yes or no." It shows a yes and a no, and is told roughly how far away the buyer
   was, and nothing else.
3. **The seller says yes or no,** by voice, by a voice keyboard, or by a tap. With a yes, a four-digit code is
   given to both: the seller hears "Kept: tomato, 5 kg. The code is 8 4 1 3. Hand it over to the person who
   says this code.", and the buyer's page shows the code within a few seconds. With a no, the buyer is told
   "The seller cannot keep tomato for you now. Nothing is booked.", and nobody is given a code.
4. For someone who is sent (a neighbour, a rider from a parcel app) the buyer's page writes a note to hand
   them: the item, a walking link to the place, the code, and "Look at it first. If it is not good, do not
   take it." One press copies it.
5. Whoever picks the item up looks at it and may refuse it. On the buyer's page: **Picked up**, **Not taken:
   the quality was not good**, or **Nobody is coming**. The seller's phone says which.
6. A request and its code end after 45 minutes, or when the listing ends. They survive the seller saying the
   item again at a new price.

The yes is the seller's, as the yes before a listing is: nothing is promised to a buyer by the app alone. A
spoken yes answers the oldest request still waiting. It answers a buyer only when the app is not waiting on a
question of its own; a yes to "Shall I show this to buyers nearby?" is never taken for a yes to a buyer.

**How much there is.** A seller may say it: "I am selling tomato, 20 kilos, 30 rupees a kilo" is read as 30
rupees a kilo with 20 kg in all, said back that way, and shown to buyers that way. The app does not count it
down as buyers ask. "2 kg for 50 rupees" is still a price for several, and is still listed without a price.

<img src="../assets/14_seller_is_asked.png" width="260" alt="The seller's phone, in Tamil: a buyer's request read out with how much, a question mark where the code will be, and a yes and a no"> <img src="../assets/12_buyer_code.png" width="260" alt="The buyer's page after the seller's yes: the item and amount, the code in large digits, the note for the rider, and the three buttons that say what happened"> <img src="../assets/13_seller_hears_code.png" width="260" alt="The seller's phone, in Tamil, after the yes: the box Buyers who have asked with the same code and what to do with it">

**What each side learns about the other**

| | The seller learns | The buyer learns |
|---|---|---|
| Name, phone number | Nothing: none is asked for or kept | Nothing: none is asked for or kept |
| Place | That the buyer was "about 50 m away" when asking. The buyer's coordinates are used once for that and not kept | The place the seller agreed to show, for four hours |
| Anything else | The code, and whether the item was picked up, refused or not come for | The item and the price, as the seller said them |

**What this does not do**

- It does not book or pay a rider. The buyer books one in a parcel app they already use and pastes the note.
  Booking from inside the app would go through a delivery company's own service for businesses; Porter and
  Borzo publish such services, and Uber runs one in Bengaluru. Each needs a business account. Not built.
- A rider from a parcel app carries a parcel and does not usually judge fruit. The note asks them to look. A
  refusal that can be relied on needs the buyer's own person, or a partner whose riders are told to check.
- It does not put the two on a phone call. A call that shows neither number to the other needs a telephone
  company's masked-number service. Not built. The code is there so that no call is needed.
- There is no record of a seller's past refusals for later buyers to see. With no accounts, anyone could mark
  a refusal, so such a record would be easy to abuse.

## What can be listed: fresh fruit, vegetables and flowers

What a seller can name is fresh produce that is grown in Karnataka, in a neighbouring state or elsewhere in
India. 78 items are sorted by kind (`nearby.FRESH`), each with its Kannada, Hindi, Tamil and English name:

- **31 fruits:** banana, mango, grapes, pomegranate, papaya, sapota, watermelon, lemon, guava, coconut,
  pineapple, orange, apple, jackfruit, sweet lime, muskmelon, custard apple, soursop, star fruit, Indian plum
  (ber), jamun, amla, wood apple, ice apple, tender coconut, fig, strawberry, dragon fruit, avocado (butter
  fruit), litchi and pomelo.
- **36 vegetables and greens:** tomato, onion, potato, brinjal, cabbage, beans, okra, garlic, carrot,
  coriander, drumstick, chilli, ginger, cucumber, cauliflower, capsicum, bitter gourd, bottle gourd, ridge
  gourd, snake gourd, pumpkin, ivy gourd, radish, beetroot, spinach, amaranth greens, fenugreek leaves, mint,
  curry leaves, green peas, sweet potato, tapioca, elephant foot yam, mushroom, field beans (avarekai) and
  knol khol.
- **11 flowers and leaves:** marigold, chrysanthemum, jasmine, rose, crossandra (kanakambara), tuberose,
  lotus, hibiscus, champak (sampige), tulsi and betel leaves.

27 of these are among the 55 crops of the price service; the other 51 are for selling only, and the mandi
price and the pest advisory do not cover them. The remaining crops of the price service (grain, pulses,
oilseeds, cotton and the like) can still be named in a listing. "Sour soup" is read as soursop, since that is
how the word is often heard and typed. A name inside a longer name is one item, not two: capsicum (ದೊಣ್ಣೆ
ಮೆಣಸಿನಕಾಯಿ, शिमला मिर्च) is not also chilli, sweet potato is not also potato, tender coconut is not also coconut.
Everyday words that look like a name are left alone: அவரை ("him") is not field beans.

An item that is not on the list cannot be listed yet. Flowers are priced by the kilo, the dozen or each;
the length of a string of flowers (ಮೊಳ, முழம்) is not a unit the app knows yet. The names in Kannada, Hindi and
Tamil have not been checked by a speaker of each language.

The app names an item. It says nothing about what it does for health, in any language, and a test holds
it to that.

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
| The seller cannot type a listing | Flow writes the sentence. The app hands Flow the names a seller is likely to say: the 55 crops and the 51 other fruits, vegetables and flowers, as `dictionary_context` (150 names at most; the English list is now exactly 150) |
| A wrong word would publish a wrong listing | The same say-back as every spoken question: nothing is listed on Flow's word alone |
| The yes | While an offer is waiting, Flow is handed the yes and no words first |
| The buyer | The box on `/near` takes dictation from the Flow app like any text box |
| The Flow app's own dictionary | `flow/dictionary_<lang>.csv` carries those 51 names too |

## What is tested and what is not

| | |
|---|---|
| Reading an offer in the four languages: item, price, unit; what is not an offer; the code, the note and what each side is told | 243 tests in `tests/test_nearby.py`, as text |
| Nothing listed before the yes; nothing listed without a place; the no; Stop showing me; four-hour end | Tested |
| Seller on one phone-sized page and buyer on another, fifty metres apart; the share message; no place; the code shown to the buyer and read out to the seller; a refusal for quality | 19 page checks in headless Chromium (`tests/ui_check.py`), with a made-up location for each |
| A real phone's location, indoors and on the street | Not tried. Indoors a phone can be tens of metres off, so distances are always said as "about" |
| A seller's real voice through Wispr Flow, and how Flow writes a spoken price | Not tried. Prices are read from digits in any of the four scripts; number words are read in English only ("thirty rupees" is read as 30 rupees). One sentence, "tomato, 20 kilos, 30 rupees a kilo", was written on 9 December 2026 in 24 English and 22 Tamil ways a voice keyboard might write it (capitals, full stops, ₹, Rs., kg, everyday Tamil verbs, English words inside Tamil): 23 and 20 are read the same. Not read: a price written "30/-" with no rupee word, and a number in Tamil words (முப்பது). There the listing goes without a price and the say-back says so |
| The Kannada, Hindi and Tamil lines | Written on 8 December 2026 and not yet checked by speakers (the three review sheets list them) |

## Limits to state plainly

- Anyone who can open the page can list. There is no check that the seller is a farmer, or is where the phone
  says, or exists. A deployment for an organisation would give its own sellers a code. Not built.
- Listings live in the server's memory. A restart clears them.
- The app shows a place and a price. It takes no order and no payment.
- A seller's place is published only by the seller's own yes, for four hours, and can be withdrawn at
  once. Whether a seller may stand at a given spot is a matter for the city's vending rules, not the app.

## Who would pay for this

A judgement, not market research. Nobody has been asked yet.

- The buyers are organisations that already have sellers or buyers and want the other side: farmer producer
  organisations and cooperatives that run their own stalls and vans; apartment and office community apps that
  already have the residents; programmes that bring small sellers online. The government's PM SVANidhi
  scheme, whose own word for them is street vendors, alone reports more than 75 lakh reached
  ([PIB, 30 May 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/may/doc2026530879701.pdf)).
- What they would pay for is the part they lack: a listing a seller can keep true by saying one sentence, in
  the seller's own language, confirmed before it is shown.
- A free app for the public to find sellers is not that business. It has been tried several times:
  [myHawkr](https://apps.apple.com/in/app/myhawkr/id1599668032),
  [Rehriwale](https://apps.apple.com/us/app/-/id6504025274),
  [Street Saathi](https://nasvinet.org/street-saathi-mobile-app/) and, in 2017,
  [eBaajaar](https://thebetterindia.com/122864/you-can-buy-fresh-veggies-from-street-vendors-bargain-all-through-an-app).
  None of those listings is made by voice in the seller's language, as far as their own pages say.
