# Farm videos by voice

A farmer asks for a video through Wispr Flow (or types it): "Show me tomato videos", "ಟೊಮೆಟೊ ವಿಡಿಯೋ ತೋರಿಸಿ",
"टमाटर का वीडियो दिखाइए", "தக்காளி வீடியோ காட்டுங்கள்". The app shows up to three videos that the owner
hand-picked, in YouTube's own player (or Instagram's), with the creator's name and link. When the owner has fewer
than three for the crop and `YOUTUBE_API_KEY` is set, YouTube is searched for more, in the farmer's language.
Written 11 December 2026; moved from Instagram to YouTube the same day.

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
- When a question about a crop has no checked answer, the crop's videos are shown in its place, under the line
  that gives the helpline: "These farm videos about banana may help." That covers a topic none of the six services
  answers (fertiliser for banana, the crop the conversation remembers counting), a crop question no service fits,
  and a price that data.gov.in (or the price file) has no report for in any district. Only videos about that crop
  are shown, the owner's first and then any found on YouTube; with none, the answer is the helpline alone
  (`_fallback_videos` in `krishi_voice/dialogue.py`).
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

## YouTube (from 11 December 2026)

The owner's videos are now on YouTube. Instagram links still work, but Instagram's player cannot be followed or turned
down by the page, and on an iPhone the page's voice stopped the video. YouTube's player tells the page when the video
plays, pauses and ends and where it is (`youtubePlayer`, `followVideo`, `followLine` in `static/app.js`):

- While the video plays, the page looks four times a second at the time in the video and reads the voiceover line
  that starts there, in the farmer's language. A pause stops the voice, a jump forward or back picks up the line at
  the new place, and a replay reads the lines again. A line is skipped when less than 1.5 seconds are left before the
  next one.
- While the translated voice is on, the video plays muted from start to end, so the farmer hears only the voice in
  their own language. The sound comes back when the voice is turned off or the video ends.
- Muting also suits an iPhone, whose speech pauses any video playing with sound. A pause that comes just as a line
  starts is undone (a muted video may be played by the page).
- A language switch reads the current line again in the new language. The video's own language has no voiceover: the
  button is hidden and the sound is left up.
- The button above the video turns the translated voice on or off.

Checked in Chrome on a computer, 11 December 2026: the shipped red banana video plays in the embed, the page gets its
play, pause and buffer events and its time, the 2:58 line was read at 2:57.8 with the sound at 15, the sound went back
to 100 when the line ended, and a jump back read it again. Not yet checked on an iPhone.

The shipped video: "Red banana farming" by Agri Info Tamil (https://www.youtube.com/watch?v=tkjXX1pNIQA), 9 minutes,
in Tamil, filmed in a farmer's field. Its 19 voiceover lines (en, kn, hi) are condensed from YouTube's automatic
Tamil captions, read by hand. Of the 19 comments read on 11 December, most are questions (where to buy suckers, which
area); about five dispute a figure (seven hands a bunch, harvest from the tenth month, the costs). So it is marked
"mixed", not "mostly positive". The cost of fertiliser at 6:51 was left out: the captions give a number that cannot
be right next to the total.

### Videos found on YouTube

With `YOUTUBE_API_KEY` set (`krishi_voice/youtube.py`): the crop's name and a farming word in the farmer's language
("ಬಾಳೆ ಕೃಷಿ", "केले की खेती", "வாழை சாகுபடி", "banana farming"), searched in India with strict safe search, videos
that can be played on another site only. Each is then judged as far as a program can follow the owner's rules:

- at least 1,000 views, likes from at least 1 viewer in 100, comments open
- no word in the title, description or tags saying it was made with AI
- the 20 most relevant comments read, and the video left out when more than half carry a complaint word ("fake",
  "wrong", "waste", "ತಪ್ಪು", "ಸುಳ್ಳು", "गलत", "झूठ", "தவறு", "பொய்", ...)

That is a count of words, not a reading, so these videos are marked "Found on YouTube", not as the owner's choice.
They have no voiceover; they are in the farmer's own language instead. One search costs 101 to 111 of the free
10,000 units a day; results are kept for six hours per crop and language. A failure (no key, no network, the day's
quota) shows the owner's videos alone. YouTube's "altered or synthetic content" label is not given by the API, so the
AI rule rests on words only.

## Keeping the voice and the video in step

- Before the first play with the translated voice on, the video is held at its start, muted, until its first
  12 seconds have loaded (at most 6 seconds of waiting), with a note that it is getting ready. Then it starts
  from the beginning, so it does not stop to load just as the voice begins.
- If the video still has to stop and load later, the voice pauses with it and goes on when the video does.
- Each line is read at a speed (up to 1.6 times normal) that ends before the next line is due. The page measures
  how fast the phone's own voice reads each language and uses that instead of a fixed guess.

## Only the answer

When a reply brings a YouTube video, the page goes straight to it: nothing is read out first, and the first video
starts on its own at the part that answers the question. The reply's words stay on the screen, and the replay
button still reads them. A browser plays a video with sound only after a tap on the page; when it refuses, the
video starts muted, and the translated voice is read as usual.

A farm video often opens with a greeting and stops part way to ask viewers to subscribe. The owner can mark the
parts of a YouTube video that are worth playing, each with words for what it answers, under `"parts"` in
data/videos.json:

```json
"parts": [
  {"from": "3:41", "to": "6:24", "about": ["fertiliser", "உரம்", "ಗೊಬ್ಬರ", "खाद"]},
  {"from": "6:40", "to": "8:57", "about": ["cost", "செலவு", "ಖರ್ಚು", "खर्च"]}
]
```

- A question that names what a part is about ("red banana fertiliser video", "செவ்வாழை உரம் வீடியோ") plays
  only those parts.
- A question that names none of them ("how do I grow red banana?") plays all the parts, in order, so the
  greeting, the request to subscribe and the thanks at the end are still left out.
- The page starts the video at the first part, jumps over what lies between parts, and stops after the last
  one as if the video had ended. The next play gives the answer again. The translated voice reads only the
  lines inside the parts.
- A video without parts, and every video found by the YouTube search, plays whole.
- `python -m krishi_voice.videos` names a part that cannot be used: one without both times, one that ends before
  it starts, or one that overlaps the part before it.

The red banana video has seven parts: growth (0:02), profit (1:01), land and suckers (1:55), planting and water
(2:58), fertiliser (3:41), harvest (6:24) and cost (6:40). Its greeting (0:00), the request to subscribe (1:10 to
1:55), a note about the costs to come (2:43 to 2:58) and the thanks at the end (8:57) are skipped.
