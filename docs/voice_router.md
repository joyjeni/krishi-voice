# One voice engine, many customers: the voice service router

Krishi Voice is the first customer of a voice service router. A caller speaks naturally, in Kannada, Hindi, Tamil
or English (or a mix), and the same engine routes the caller to the right service, workflow or knowledge-base
answer of the company the caller reached. A new customer is a config, not a project: no code changes.

    krishi_voice/platform.py     the router: reading a config, ranking a sentence, one turn of a conversation
    customers/*.json             the demo customers, one file each
    static/setup.html, setup.js  the setup page: a customer of one's own, kept in that browser
    tests/test_platform.py       141 tests: every line of every demo customer, every test question in every
                                 language, the conversation rules, configs that cannot be used, the HTTP API
    tests/ui_check.py            the page checks, among them 18 for the router and the setup page

## The five demo customers

They are made up for the demo. The page says so under the name, and no real company has been approached.

| Customer | Kind | Services | Knowledge base | Requests by voice |
|---|---|---|---|---|
| Chiguru Crop Care | Agri-input company helpline | Agronomist (pests and diseases), product support, prices and dealers, field visit | Leaf curl in cotton, leaf curl in chilli, fall armyworm in maize | Field visit (village, crop), product complaint (product, problem) |
| Mungaru FPO | Farmer producer organisation helpdesk | Payments to members, today's buying price, collection centres, government schemes, membership | A late payment, how the grade is decided | Payment query (slip number, day) |
| Hanate Microfinance | Microfinance loan helpline | EMI and repayment, new loan, loan balance and closing, cannot pay this time | A missed EMI, paying by UPI, threats or rude collection | Loan officer visit (place, day) |
| Tejas Nutrition | Maker of ABCD powder: buys fresh carrot and beetroot, sells to shops | Sell us your fresh produce, today's buying rate, pickup from your village, payment, order our ABCD powder | What we take, and why produce is sent back | Pickup booking (crop and kilos, village), shop order (packs, town) |
| Shefa Nutrition | Maker of multigrain malt: buys ragi and jowar, sells to shops | Sell us your grain, today's buying rate, pickup from your village, payment, order our multigrain malt | What we take, and why grain is sent back | Pickup booking (grain and kilos, village), shop order (packs, town) |

Their answers, prices, places and request numbers are invented. The buying rates of Tejas and Shefa were set on 10
December 2026: carrot close to that week's Kolar market price (Bangarpet, 2,100 rupees a quintal on 9 December),
ragi and jowar above their support prices for 2026-27 (5,205 and 4,073 rupees a quintal). Mungaru's ragi and maize
prices are above theirs too. The farming advice in Chiguru's articles is
general and safe: it never names a chemical or a dose, and it sends the farmer to an agronomist before any spray.
Hanate's answers follow the RBI's Master Direction on microfinance loans (2022): no pre-payment penalty (paragraph
6.6), and, from the RBI's FAQ on it, no calls about an overdue loan before 9 in the morning or after 6 in the
evening. Complaints can go to the RBI ombudsman at cms.rbi.org.in. A real lender's own policy would replace these
lines.

## The rules, the same for every customer

| What arrives | What the app does |
|---|---|
| Nothing heard | "Please say it once more". After two misses in a row, the services as large buttons |
| A script the app does not read (Telugu, Malayalam, Urdu...) | "I work in Kannada, Hindi, Tamil and English for now" |
| From the microphone, confidence below 0.5 | "Please say it again, slowly", once |
| One target is clear | By voice (the browser's mic, Wispr Flow's API, or the Wispr Flow app typing into the box): said back, "I understood this: ... Is that right?", and answered only after a yes. Typed: answered at once |
| Two targets fit equally well | "Is this about A or B?", with a button for each. The reply can name one, or a tap chooses |
| Only a weak hint | "Is this about A? Say yes or no." |
| Nothing fits | "I can help you with: (the services). Please tell me which one you need", with the services as buttons |
| An answer that has a request after it | "Shall I book a field visit?" A yes asks each detail by voice, one at a time, says the whole request back, and gives it a number only after a yes. "Cancel" or "stop" (or ರದ್ದು, रद्द, ரத்து) drops it |

A target is a service, or an article of the knowledge base. Each of a service's words counts 2 points and each
of its hints 1. Each of an article's words counts 2 and each of its context words 1, and an article needs one of
its own words: context words alone (a crop name, "leaves") never choose it. When an article and its own service
have the same points, the article is chosen: it is the more exact answer. "My cotton leaves are curling" gives the
article on leaf curl in cotton 4 points (curling 2, cotton 1, leaves 1) and the agronomist service 3; "The leaves
are curling" fits cotton and chilli equally, so the app asks which.

Words are matched the way Krishi Voice matches its own lists (`krishi_voice/router.py`): Latin letters as whole
words, Kannada and Tamil as the start of a word (endings may follow: ಸಾಲ in ಸಾಲದ, கடன in கடனை), Hindi as whole
words with the plural and oblique forms of a noun, after the nukta and the nasal marks are made the same on both
sides.

Nothing is generated. Every answer is the customer's own text, the card names where it came from ("Source: Chiguru
Crop Care knowledge base: Leaf curl in cotton, 13 December 2026, 10:30 IST"), and the route trace on the card
shows what was found in the words, the service chosen and the source. Judge mode ("How it decided") shows the
ranking of every service and article, the rule used and the evidence, as for Krishi Voice.

## The conversation state travels with the page

The router keeps no conversation on the server. Each reply carries `keep`: what the app is waiting for, the request
being filled in, and how many turns in a row got nowhere. The page sends it back with the next turn, and the server
checks it against the customer before using it: a target, a request or a question number the customer does not
have is dropped, so a page can never make the app wait for something that does not exist. Any copy of the server
can take any turn, which suits Vercel, where a second copy may start at any time.

Turns are still written to the same test log (`/log`) and the same analysis page (`/analysis`) as Krishi Voice's,
under the same conversation id, with the customer's name.

## A config

```json
{
  "id": "chiguru",
  "order": 1,
  "made_up": true,
  "name": {"en": "Chiguru Crop Care", "kn": "ಚಿಗುರು ಕ್ರಾಪ್ ಕೇರ್", "hi": "चिगुरु क्रॉप केयर", "ta": "சிகுரு க்ராப் கேர்"},
  "kind": "Agri-input company helpline",
  "greeting": "Namaskara. This is the Chiguru Crop Care helpline.",
  "services": [
    {"id": "agronomist", "name": "Agronomist: pests and diseases",
     "about": "your crop has a pest or disease problem",
     "words": {"en": ["pest", "curling"], "kn": ["ಕೀಟ", "ಮುದುಡ"], "hi": ["कीट", "मुड़"], "ta": ["பூச்சி", "சுருண்"]},
     "hints": ["leaf", "leaves", "ಎಲೆ", "पत्ती", "இலை"],
     "answer": "Our agronomists look at pest and disease problems every day...",
     "source": "Chiguru agronomist desk",
     "then": "field_visit"}
  ],
  "knowledge": [
    {"id": "cotton-leaf-curl", "service": "agronomist", "title": "Leaf curl in cotton",
     "words": ["curl", "curling", "ಮುದುಡ"], "also": ["cotton", "ಹತ್ತಿ", "कपास"],
     "answer": "Leaf curl in cotton is most often a virus that whiteflies spread..."}
  ],
  "workflows": [
    {"id": "field_visit", "name": "Field visit request",
     "offer": "Shall I book a field visit by our agronomist? Say yes or no.",
     "asks": [{"id": "village", "label": "Village", "ask": "Which village is the field in?"},
              {"id": "crop", "label": "Crop", "ask": "Which crop is it?"}],
     "check": "I will book a field visit to {village}, for {crop}. Shall I send it? Say yes or no.",
     "done": "Booked. Your request number is {ref}.",
     "prefix": "CCC"}
  ],
  "try": [{"say": "My cotton leaves are curling", "goes_to": "article:cotton-leaf-curl"}]
}
```

- A line is one text for every language, or `{"en", "kn", "hi", "ta"}`; a language left out takes the English, or
  the first one given.
- Words are a list, words separated by commas, or either of these per language. Latin words are matched in lower
  case, as whole words; an apostrophe splits a word, as it does in a sentence ("can't pay" is "can t pay").
- Only `name`, and at least one service or one article, are needed. Without `kind`, "Voice helpline"; without a
  greeting, "Namaskara. This is <name>."; without an `about`, "your question is about <name>"; without a source,
  "<customer>: <service>" for a service and "<customer> knowledge base: <title>" for an article.
- An article with no `service` goes under a help desk the app makes, named after the customer, whose own answer
  names what it can answer (the setup page's pasted questions go there).
- `then` names the request offered after an answer. An article takes its service's unless it names its own (or
  `null` for none).
- A request's `check` and `done` may use its questions' ids and `{ref}` as blanks; any other blank is an error.
  Without `check`, the app says "I will send this request: <name>: <label>: <value>; ...". Without `done`,
  "Sent. Your request number is <ref>." Without `prefix`, the initials of the customer's name.
- `try`: test questions, each with the target it should reach. The tests run every one in every language, and the
  setup page's check shows where each goes.
- `language`: the one language a customer's text is written in, when it is written in one. The page then answers
  in that language.
- Limits, so that a config sent with each turn stays small: 60 KB, 20 services, 150 articles, 10 requests of up to 6
  questions, 150 words in a list (40 characters each), 1,500 characters in a line, 12 test questions.

A file that cannot be read stops the server at start, with the file's name and what is wrong. A config from the
setup page that cannot be used gets the same sentence back (`400`), and the setup page shows it.

## The setup page: a customer of one's own

`/setup` makes a customer without code: who you are; services, each with the words callers say about it and its
answer; a pasted list of questions and answers, which becomes the knowledge base (the words of each question become
the words that point to its answer, and can be changed); one request taken by voice, a question a line written as
`Label: question`; and test questions. "Check it" asks the server whether it can be used and where each test
question goes. "Talk to it by voice" opens the voice page with it.

It is kept in that browser's `localStorage`, under one key, until "Remove it from this browser". The voice page
sends it with each turn (`/api/route` with `"customer": "custom"` and `"config"`), and the server reads it, uses
it for that one turn and keeps nothing. "Download the config" gives the same config as a file: saved in
`customers/` on the server, it becomes a customer for everyone, like the demo customers.

A demo customer can be the start: its text is in all four languages, the form shows the one chosen, and an edit
changes that language only. The JSON at the foot of the page is the whole config, for anything the form does not
show (more than one request, the lines of a request in every language).

## The API

    GET  /api/ui                  "customers": Krishi Voice first, then each demo customer's name, kind, services
                                  and test questions
    POST /api/route               one turn: {"customer", "keep", "kind", "text", "source", "heard_by",
                                  "confidence", "choice", "session_id"}, and "config" for "custom".
                                  The reply has the shape of /api/turn's, with "keep" and "waits" added
    POST /api/customer/check      {"config"}: {"ok", "error", "warnings", "summary", "tries"}. Nothing is kept
    GET  /api/customer?id=<id>    a demo customer's config as written
    GET  /setup                   the setup page

`/api/route` and `/api/customer/check` take up to 80 KB; every other `POST` still takes up to 8 KB.

## What a live customer would add

These are not built. They are the next steps a paying customer would need, in the order they would come up:

1. Where a request goes: a webhook, an email or the customer's own ticket system, named in its config. Today a
   request gets a number and is kept in the conversation.
2. The caller's number from the phone call or the app login, so that a request needs no number said aloud.
3. Configs kept on the server per customer, behind a login, with a history of changes, instead of files and one
   browser's storage.
4. The customer's own phone line: the same engine behind an IVR number, with speech from Wispr Flow's API or a
   telephony speech service, and the replies read by a voice in each language.
5. A review of each customer's lines by speakers of the four languages, as for Krishi Voice's own lines.
