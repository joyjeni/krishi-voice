# Files for the Wispr Flow app

Written by `python -m krishi_voice.flow [district]` from the app's own word lists. Do not edit by hand: a test
compares them with the lists.

- `dictionary_kn.csv`, `dictionary_hi.csv`, `dictionary_ta.csv`, `dictionary_en.csv`: the services, the 31
  districts and the 55 crops, one to a line with no header. In Flow on a Mac or Windows computer: Dictionary,
  Import.
- `snippets_kolar_kn.json` and its sisters: voice shortcuts for Kolar district. Say the cue (`name`), Flow types
  the sentence (`text`). In Flow: Snippets, Import. For another district run, for example,
  `python -m krishi_voice.flow mandya`.

How the app uses Wispr Flow, and what has been tested: [docs/wispr_flow.md](../docs/wispr_flow.md).
