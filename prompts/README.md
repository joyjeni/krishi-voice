# prompts

`round1_build_prompt.txt` is the build prompt submitted in Round 1 (Activity 2). This prototype follows it.

Where the prototype differs, and why:

| Round 1 prompt | This prototype | Why |
|---|---|---|
| Ask for district and crop at the start | Asks for the district only when a service needs it; picks the crop up from the question | Fewer turns before the first answer |
| Repeat every sentence back | Repeats back only when the browser is unsure or gives no confidence | A sure sentence gets its answer one turn sooner |
| Service list in one JSON file | A Python file, `krishi_voice/catalogue.py` | Same content; comments explain each list |
| "Did you say Tumakuru or Tiptur?" | The same question, between districts in the list | Tiptur is a town, and the list holds districts for now |
| Kannada text-to-speech | The browser's voice for the chosen language when the device has one | No key is allowed, so no cloud voice is used |
| Kannada (default) and Indian English, with a Kannada/English switch | Kannada (default), Hindi, Tamil and English, with four buttons at the top | Hindi and Tamil were added on 29 November 2026. Every line, name and word list exists in all four, and the tests hold them level |
| "I work in Kannada and English for now" | "I work in Kannada, Hindi, Tamil and English for now" | The same rule, for the scripts the app still cannot read |
| A test page at /log listing each turn | The test log, one conversation at a time, with the steps of each decision; and judge mode ("How it decided") on the page itself | A judge sees why an answer was chosen without leaving the page, and a public link does not show one visitor's sentences to another |

There is no language-model prompt in this prototype: no answer is generated.
