"""Every line exists in every language, written in that language's script, with the same blanks to fill."""
import re
import string

from krishi_voice.languages import CODES, DEFAULT, LANGUAGES
from krishi_voice.strings import MONTHS, STRINGS, UI, date_words, join, phrase

# The Unicode block of each language's script. English is the one with none of them.
SCRIPT = {"kn": ("ಀ", "೿"), "hi": ("ऀ", "ॿ"), "ta": ("஀", "௿"), "te": ("ఀ", "౿"), "ml": ("ഀ", "ൿ"), "mr": ("ऀ", "ॿ")}


def blanks(text):
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


def has(text, block):
    return any(block[0] <= ch <= block[1] for ch in text)


def test_the_languages_are_the_six_the_page_offers():
    assert CODES == ("kn", "hi", "ta", "te", "ml", "mr", "en") and DEFAULT == "kn"
    assert {code: LANGUAGES[code]["speech"] for code in CODES} == {"kn": "kn-IN", "hi": "hi-IN", "ta": "ta-IN",
                                                                  "te": "te-IN", "ml": "ml-IN", "mr": "mr-IN",
                                                                  "en": "en-IN"}
    for code, block in SCRIPT.items():
        assert has(LANGUAGES[code]["name"], block), code           # each language is named in its own script
    assert set(MONTHS) == set(CODES) and all(len(names) == 12 for names in MONTHS.values())


def test_every_line_has_every_language_its_own_script_and_the_same_blanks():
    for table in (STRINGS, UI):
        for key, line in table.items():
            assert set(line) == set(CODES), key
            for lang in CODES:
                assert line[lang].strip(), (key, lang)
                assert blanks(line[lang]) == blanks(line["en"]), (key, lang)
            for lang, block in SCRIPT.items():
                assert has(line[lang], block), (key, lang)
                for other, other_block in SCRIPT.items():
                    assert other_block == block or not has(line[lang], other_block), (key, lang, other)
            assert not any(has(line["en"], block) for block in SCRIPT.values()), key


def test_no_pest_line_names_a_number():
    for key, line in STRINGS.items():
        if key.startswith("pest_"):
            assert not any(ch.isdigit() for ch in "".join(line.values())), key


def test_the_hindi_lines_do_not_fix_the_gender_of_the_voice():
    # In Hindi "I will not guess" is लगाऊँगा for a man and लगाऊँगी for a woman. The device may read the
    # line in either kind of voice, so the lines are written without such first-person verb forms.
    endings = ("ऊँगा", "ऊँगी", "ऊंगा", "ऊंगी", "ता हूँ", "ती हूँ", "ता हूं", "ती हूं", "रहा हूँ", "रही हूँ",
               "रहा हूं", "रही हूं")
    for table in (STRINGS, UI):
        for key, line in table.items():
            assert not any(ending in line["hi"] for ending in endings), key


def test_the_marathi_lines_do_not_fix_the_gender_of_the_voice():
    # In Marathi "I give" is देतो for a man and देते for a woman, and so for every verb in the present and the
    # past. A sentence that says "I" (मी) keeps to forms that are the same for both: the future (सांगेन) and
    # "am ...-ing" (ऐकत आहे).
    gendered = re.compile(r"(तो|ते|ली|ला|लो)$")
    allowed = {"ते", "ते.", "हे", "आहे"}
    for table in (STRINGS, UI):
        for key, line in table.items():
            for sentence in re.split("[.?!:]", line["mr"]):
                words = sentence.split()
                if "मी" in words:
                    verbs = [w for w in words[words.index("मी") + 1:] if gendered.search(w) and w not in allowed
                             and not w.startswith("{")]
                    assert not [w for w in verbs if w in ("देते", "देतो", "करते", "करतो", "शकते", "शकतो", "चालते",
                                                          "सांगते", "सांगतो", "केली", "केला", "दिली", "दिला")], key


def test_filling_a_line():
    mandya = {"en": "Mandya", "kn": "ಮಂಡ್ಯ", "hi": "मंड्या", "ta": "மண்டியா", "te": "మండ్య", "ml": "മണ്ഡ്യ", "mr": "मंड्या"}
    mysuru = {"en": "Mysuru", "kn": "ಮೈಸೂರು", "hi": "मैसूरु", "ta": "மைசூர்", "te": "మైసూరు", "ml": "മൈസൂരു", "mr": "म्हैसूर"}
    assert phrase("which_district", a=mandya, b=mysuru) == {
        "en": "Did you say Mandya or Mysuru?", "kn": "ನೀವು ಹೇಳಿದ್ದು ಮಂಡ್ಯ ಅಥವಾ ಮೈಸೂರು?",
        "hi": "आपने मंड्या कहा या मैसूरु?", "ta": "நீங்கள் சொன்னது மண்டியா அல்லது மைசூர்?",
        "te": "మీరు మండ్య అన్నారా, మైసూరు అన్నారా?", "ml": "നിങ്ങൾ പറഞ്ഞത് മണ്ഡ്യ ആണോ മൈസൂരു ആണോ?",
        "mr": "तुम्ही मंड्या म्हणालात की म्हैसूर?"}
    assert date_words("2026-11-29") == {"en": "29 November 2026", "kn": "29 ನವೆಂಬರ್ 2026",
                                        "hi": "29 नवंबर 2026", "ta": "29 நவம்பர் 2026",
                                        "te": "29 నవంబరు 2026", "ml": "29 നവംബർ 2026",
                                        "mr": "29 नोव्हेंबर 2026"}
    both = join(phrase("greeting"), phrase("ask_problem"))
    assert both["hi"] == "नमस्ते। अपनी समस्या बताइए। बोलिए, या बॉक्स में टाइप कीजिए।"
    assert both["ta"].startswith("வணக்கம். உங்கள் பிரச்சினையைச் சொல்லுங்கள்.")
