# Several turns: ranking, routing, evidence and the conversation record

A farmer rarely asks one complete question and stops. She asks "Will it rain in Kolar this week?" and
then "And tomorrow?". This page says how Krishi Voice handles the second sentence, how you can see it
doing so, and what was measured.

Everything here is a rule in `krishi_voice/dialogue.py`. No language model is involved.

## The conversation record

The app keeps three facts per conversation, and nothing else:

| Fact | Example | Kept with |
|---|---|---|
| District | Kolar | the turn it came from, and how: said in the sentence, given in reply to the app's question, or tapped |
| Crop | tomato | the same |
| Last service answered | Weather and rain | the turn that was answered |

The record lives in the server's memory for the length of the conversation. "Start over" empties it.

## Ranking: all six services, every sentence

Each sentence is scored against all six services, and the result is a ranking, best first. A service
gets points from two places:

- **Words.** The weights of its words found in this sentence. A strong word counts 2 ("rain"), a weak one
  1 ("damage"). The lists are in `krishi_voice/catalogue.py`. "How much" beside a crop, with nothing else
  in the sentence, counts 1 for Mandi price ("How much is tomato in Kolar?"), so the app asks before it
  answers. With any other word ("How much water does sugarcane need?") it counts for nothing.
- **Conversation.** Points that come from outside the sentence's own words, in three cases only:

| Case | When | Points |
|---|---|---|
| Carried over | The sentence has no service word, it is a follow-up (see below), the last question answered was about weather or price, and that service can use what the follow-up adds | 2, to that service |
| Backed | One service leads with a single weak word, and the question before this one was about the same service, or this is insurance straight after a pest question | 1, the point it lacks |
| Safety rule | The sentence has no service word and asks for a chemical or a dose | 2, to the pest safety line. This is a rule and not the conversation, but it is counted the same way |

A service needs 2 points to answer without the app asking first.

**What counts as a follow-up.** A follow-up holds nothing but a place, a crop, a day ("tomorrow", "next
week"), a follow-up phrase ("what about", "and in") and small joining words ("and", "in", "how", "is",
"district"): "And in Mandya?", "How about tomorrow?", "What about onion?", ಮಂಡ್ಯದಲ್ಲಿ ಹೇಗಿದೆ?. The joining
words are a short list in `krishi_voice/catalogue.py`. A sentence with any other word is a full question,
and nothing is carried over to it. "How to cultivate ragi?" names a crop, but "to" and "cultivate" are more
than a follow-up holds. Until the afternoon of 30 November that sentence was taken for a follow-up, so
after a weather question it was answered with the forecast again. Now it gets "I cannot answer this
question about ragi. I have no checked source for it, and I do not guess farming advice", and the helpline
number.

**Carried only where it fits.** A follow-up is carried over only to a service that can use what it adds. A
forecast has a place and a day, and no crop. A price has a crop and a place, and no later day. So "What
about onion?" after a rain question, and "And tomorrow?" after a price question, get "I do not know what
this is about. Please say the full question", and the step list says why.

Two services with equal points from words are never separated by the conversation. The app asks which
one. A wrong guess between crop insurance and pest advice costs the farmer more than one question does.

## Routing: one named rule per turn

The decision is read off the ranking and from nothing else (`_route()` in `krishi_voice/dialogue.py`), and
each turn names the rule it used:

| Rule | What it means |
|---|---|
| Clear match | The words of this sentence point to one service |
| Carried over | No service word, the sentence is a follow-up, and the last service answered can use what it adds |
| Backed by the conversation | A weak match that the question before this one supports |
| Safety rule | A request for a chemical or a dose always gets the pest safety line |
| Chosen by a tap, by the farmer's yes, or between two services | The farmer decided, not the ranking |
| Not routed | Two services tie (the app asks which), only a weak hint (the app asks first), a follow-up with nothing to carry over or one the last service cannot use (the app asks for the full question), a full question about a crop that no service covers (the app says it has no checked source, and gives the helpline), too little said, or nothing fits (the helpline) |

## Evidence: where each fact of an answer came from

Each answer lists the facts it rests on, and for each one its origin:

- this turn: said in the sentence, given in reply to the app's question, or tapped
- the sentence of an earlier turn that this turn completes (the farmer answered "Which district?")
- the conversation record, with the number of the turn the fact came from. These are marked
  "handed on from an earlier turn"
- for the answer text: the named source, whether it was fetched live or is a kept copy, and its time

Example, for "And tomorrow?" straight after "Will it rain in Kolar this week?". On the page the app's
greeting is turn 1, so the rain question is turn 2 and the follow-up is turn 3:

| Fact | Origin |
|---|---|
| Service: Weather and rain | the conversation record: the question answered in turn 2 was about it |
| District: Kolar | the conversation record: said in the sentence in turn 2 |
| Day: tomorrow | this sentence |
| Answer text: Open-Meteo forecast | the kept copy of a live fetch; time on the card |

## Where to see it

Open judge mode (`/?judge=1`, or "How it decided" at the foot of the page). For every turn the panel shows
the ranking table, the routing rule and the evidence. "This conversation, turn by turn" lists every turn
with how it was routed and what it took from earlier turns. The test log (`/log`) keeps the same for the
whole conversation, in the columns "Routing rule" and "Taken from earlier turns".

To see what the record is worth, tick **Read each sentence on its own** in judge mode. The record is then
emptied before every new question. Ask a rain question, then "And tomorrow?", with the switch off and on.

## What was measured

`python tests/record_check.py` plays the same 40 short conversations twice through the real dialogue code:
once as the app runs, with the record handed on, and once with every new question read on its own. There
are ten kinds of conversation, each in English, Kannada, Hindi and Tamil. A patient farmer is played:
whatever the app asks, the right button is tapped. Run on 30 November 2026:

| What happened at the last question of each conversation | Record handed on | Each sentence on its own |
|---|---|---|
| Answered at once | 32 | 8 |
| Answered after the app asked 1 question | 8 | 4 |
| Answered after the app asked 2 questions | 0 | 4 |
| Not answered: the farmer has to say the whole question again | 0 | 24 |
| Answered for the wrong service, district or crop | 0 | 0 |

| Kind of conversation (4 languages each) | Record handed on | Each sentence on its own |
|---|---|---|
| rain, then: and tomorrow? | 4 at once | 4 start again |
| rain, then only another district | 4 at once | 4 start again |
| price, then only another crop | 4 at once | 4 start again |
| price, then only another district | 4 at once | 4 start again |
| rain, another district, then: and tomorrow? | 4 at once | 4 start again |
| price, another crop, then another district | 4 at once | 4 start again |
| rain, then: I want to sell my tomato | 4 after 1 question | 4 after 2 questions |
| pest, then: when can I claim crop insurance? | 4 at once | 4 at once |
| pest, then: my crop is damaged | 4 after 1 question | 4 after 1 question |
| rain, then a new question about a pest | 4 at once | 4 at once |

Two more counts from the same run:

- The measured answers took 56 facts from earlier turns. All 56 name the turn they came from, and the
  check confirmed that the named turn did give that fact.
- With the record, 8 insurance answers were about the damage the farmer had just described. Without it,
  none were: the answer was the general one.

### What these numbers say

- Handing the record on gives a better result on follow-up questions: 32 of 40 answered at once, against
  8 of 40. Without the record the farmer has to repeat the whole question in 24 of 40.
- It never made an answer wrong, and it never made one slower. Without the record the app asks; it does
  not guess. That is why "wrong" is 0 in both columns.
- Where a sentence is complete in itself, the record changes nothing (the last row).
- A tie stays a tie with or without the record ("my crop is damaged").

### What the origins add

Keeping each fact with the turn it came from does not change which answer is given. In the table above,
the columns would read the same if the origins were not kept. What the origins add is that every
answer can be checked: a judge, a tester or the log can see that "Kolar" in an answer came from the
sentence of turn 1 and not from a guess. `tests/test_conversation.py` holds the panel to what the app did.

### What these numbers do not say

- The ten kinds of conversation were written for this check, and six of them are follow-ups that need the
  record. How often real farmer conversations contain such follow-ups is not known.
- The sentences are the app's own example sentences and the names of districts and crops, as typed text.
  No speech and no farmer is involved.
- The price rows in the check are made-up test rows. The owner's price file ships empty; real answers come from the dated reports in `data/mandi`.
- The forecast in the check is a fixed stand-in, so the check needs no network.

This is a measurement of the rules, not of how well farmers are served. That needs a pilot.
