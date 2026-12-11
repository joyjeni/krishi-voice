# Farm videos by voice

A farmer asks for a video through Wispr Flow (or types it): "Show me tomato videos", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ",
"टमाटर का वीडियो दिखाइए", "தக்காளி வீடியோ காட்டுங்கள்". The app shows up to three Instagram posts that the owner
hand-picked, in Instagram's own player, with the creator's name and link. Written 11 December 2026.

## How a request is read

- A sentence asks for videos when it has a video word in any of the four languages: video, reel, clip,
  Instagram; ವಿಡಿಯೋ, ವೀಡಿಯೊ, ರೀಲ್; वीडियो, रील; வீடியோ, காணொளி, ரீல் (`VIDEO_WORDS` in `krishi_voice/videos.py`).
- The videos are picked by the crop the sentence names. With no crop, by the other words listed with each
  video (drip irrigation, ಹನಿ ನೀರಾವರಿ). With neither, by the crop the conversation remembers, then the first
  videos on the list.
- A crop with no video gets "I have no videos about cotton yet", never an unrelated video.
- A request for videos goes to none of the six services and states no fact of the app's own, so it is not
  said back first. A question the app was waiting on is dropped. Judge mode shows the rule ("videos") and
  how the videos were picked.
- With no videos listed, nothing changes: a request for videos is answered as before, with the helpline.
- A question on how to grow a crop also shows its videos, without the word "video": "How do I grow tomato?",
  "ಟೊಮೆಟೊ ಹೇಗೆ ಬೆಳೆಯುವುದು?", "टमाटर की खेती कैसे करें?", "தக்காளி எப்படி சாகுபடி செய்வது?". It needs a "how"
  word and a growing word (`HOW_WORDS`, `GROW_WORDS`), and a crop the list has a video for. For any other crop
  the question is answered as before.
- Videos in the language the sentence is written in come first.

## A video in another language

A Tamil farmer's video can answer a question asked in Kannada. The entry says which language the video is in and
what it says, in the owner's words, in the other languages:

    "language": "ta",
    "summary": {"kn": "...", "hi": "...", "en": "..."}

When the first video shown is in another language than the farmer's, the app reads out "The first video is in
Tamil. It says: ..." with the summary in the farmer's language, and the page shows the summary under the video.
Where the owner wrote no summary for a language, nothing is added. The app does not translate the video itself:
the summary is written from the video (its captions and what is said) and checked by the owner.

## Choosing the videos

The owner's rule: posts from official sources (a university, a department, a KVK, a research body) and from
farmers who post good content, judged by what viewers say. A post whose comments are mostly negative is not shown.

Each video is one entry in `data/videos.json`:

    {"link": "https://www.instagram.com/reel/SHORTCODE/",
     "source": "official",                     or "farmer"
     "comments": "mostly positive",            or "mixed" or "mostly negative" (then it is not shown)
     "checked": "2026-12-11",                  the day the comments were read
     "crops": ["tomato"],                      crop names of krishi_voice/catalogue.py
     "words": ["drip irrigation", "ಹನಿ ನೀರಾವರಿ"],
     "title": {"en": "Drip irrigation for tomato"},     optional
     "by": "@account_name"}                    optional

An entry without a source, or without the check of its comments, is not shown. Check the file with:

    python -m krishi_voice.videos

It lists the videos ready and names every entry it skipped, and why.

## What farmers ask: the topics to find videos for

From the 120 Karnataka calls in `tests/kcc_karnataka_sample.tsv` (Kisan Call Centre records on data.gov.in,
August 2024 to July 2025). About 70 of them are about the weather, PM-KISAN, crop insurance or market prices,
which the app already answers from its own sources. Most of the rest are "how do I" questions, which a short
video can answer:

| Topic | Calls | Crops asked about |
|---|---|---|
| Fertiliser and nutrient care | 14 | arecanut (3), cotton (2), onion (2), banana (2), coconut (2), groundnut, pigeon pea (even flowering), sunflower, paddy |
| Pests and diseases | 12 | paddy (shoot borer, earhead bug), cotton (streak virus), tomato (early blight), sugarcane (early stem borer), black gram (pod borer), brinjal (wilt), grape, chrysanthemum, safflower |
| Growing practices | 5 | arecanut cultivation, papaya sowing time, sugarcane planting material, groundnut seed treatment, PSB and Trichoderma without compost |
| Training and selling | 2 | drumstick powder marketing, spirulina |

A pest or disease video should show how to spot the problem and the safe first steps. The app never names a
chemical or a dose itself (`pest_*` lines in `krishi_voice/strings.py`), so a video that does would undo that rule.

## What is automatic and what is not

- Automatic: matching the farmer's words to the videos, in four languages, and showing them.
- By hand: the summary of a video in other languages.
- By hand: choosing the posts and reading their comments. Instagram's embed shows no comments, and
  Instagram's API reads the comments of the account's own posts only, so the app cannot judge another
  account's comments. Like and comment counts of other business accounts would need an approved Meta app and
  a business account; that is not set up.

## On the page

Each video is Instagram's embed markup (`blockquote.instagram-media`) with Instagram's script
(`https://www.instagram.com/embed.js`), loaded only when a video is shown (`paintVideos` in `static/app.js`). Until
the script has run, or if it cannot load, the farmer sees a plain link to the post. A badge above each video says
"Official source" or "From a farmer".

The new lines in Kannada, Hindi and Tamil (`videos_*` in `krishi_voice/strings.py`) have not been checked by a
speaker yet.

## Voiceover

A video in another language can carry a `voiceover`: timed lines per language, each starting with the time in
the video, such as `"0:09 Triangle planting."`. When the farmer taps play on the video, the page reads each line in
their language at its time and shows it as a subtitle; a tap to pause stops the lines and keeps the place, and the
next tap goes on from there. A line that is long for the time it has is read a little faster (up to 1.6 times),
and a line still being read when the next is due is cut, so the voice stays with the video. A button above the
video ("Hear it in English") does the same by hand.

Instagram's player is another site's frame: the page cannot see when it plays or pauses, and its sound cannot be
taken. What the page sees is a tap into the frame (the page loses focus to it), so a tap on something else in the
frame, such as the profile link, also counts as a tap. The lines are the owner's translation, read by the phone's
own voice. Write them from the words shown on screen and from what is said; nothing translates the audio by itself.
