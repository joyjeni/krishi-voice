"""The reading of one sentence: service, district, crop, yes or no."""
import pytest

from krishi_voice.router import find_crop, find_districts, understand, yes_or_no

# The five test sentences of the Round 1 prompt, in English and in Kannada. (All four languages are held to
# them in test_examples.py; the Hindi and Tamil of everyday speech is tested further down this file.)
FIVE = [
    ("My ragi leaves are turning yellow with dry patches", "pest"),
    ("When can I claim crop insurance?", "insurance"),
    ("What is the tomato price in Kolar today?", "price"),
    ("Will it rain in Tumakuru this week?", "weather"),
    ("There is armyworm on my maize", "pest"),
    ("ನನ್ನ ರಾಗಿ ಎಲೆಗಳು ಹಳದಿ ಆಗುತ್ತಿವೆ", "pest"),
    ("ಬೆಳೆ ವಿಮೆ ಕ್ಲೈಮ್ ಯಾವಾಗ ಮಾಡಬಹುದು?", "insurance"),
    ("ಕೋಲಾರದಲ್ಲಿ ಇಂದು ಟೊಮೆಟೊ ಬೆಲೆ ಎಷ್ಟು?", "price"),
    ("ಈ ವಾರ ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?", "weather"),
    ("ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಹುಳು ಬಿದ್ದಿದೆ", "pest"),
]


@pytest.mark.parametrize("sentence,service", FIVE)
def test_the_five_sentences_reach_their_service(sentence, service):
    ranked = understand(sentence).ranked()
    assert ranked[0][0] == service
    assert len(ranked) == 1 or ranked[0][1] > ranked[1][1]


@pytest.mark.parametrize("sentence,service", [
    ("Kolar ನಲ್ಲಿ tomato rate ಎಷ್ಟು?", "price"),          # Kannada with English words
    ("bima claim kab milega", "insurance"),                # Hindi words in Latin letters
    ("ನನ್ನ ಬೆಳೆಗೆ insurance ಬೇಕು", "insurance"),
    ("vime claim", "insurance"),
    ("barish kab hogi", "weather"),
    ("pm kisan installment not received", "pmkisan"),
])
def test_mixed_language_sentences_are_not_rejected(sentence, service):
    assert understand(sentence).ranked()[0][0] == service


def test_district_by_old_name_new_name_and_kannada_word_form():
    assert find_districts("rain in Tumkur") == ("tumakuru", [])
    assert find_districts("rain in Tumakuru") == ("tumakuru", [])
    assert find_districts("ತುಮಕೂರಿನಲ್ಲಿ ಮಳೆ") == ("tumakuru", [])
    assert find_districts("Bangalore") == ("bengaluru", [])


@pytest.mark.parametrize("heard,district", [("tumkuru", "tumakuru"), ("mysur", "mysuru"), ("hasan", "hassan"),
                                            ("kollar", "kolar"), ("belgam", "belagavi")])
def test_a_misheard_district_is_matched_to_the_nearest_known_one(heard, district):
    assert find_districts("rain in " + heard) == (district, [])


def test_words_that_only_look_like_a_district_are_left_alone():
    assert find_districts("mandi rate for onion") == (None, [])      # "mandi" is not Mandya
    assert find_districts("polar bear") == (None, [])
    assert find_districts("rain in Nellore") == (None, [])           # a place the app does not know
    assert find_districts("tomato for sale in Bihar") == (None, [])
    assert find_districts("solar pump subsidy") == (None, [])
    assert find_districts("ಉಡುಪಿನ ಬೆಲೆ ಎಷ್ಟು") == (None, [])              # "the price of clothing": not Udupi
    assert find_districts("ನೀರಿನ ಕೊಡಗಳು ಬೇಕು") == (None, [])              # "pots": not Kodagu
    assert find_districts("இலையில் கொப்பளம் வந்திருக்கிறது") == (None, [])    # "a blister on the leaf": not Koppal
    assert find_districts("नई कोपल निकल रही है") == (None, [])          # "a new shoot": not Koppal


def test_all_31_districts_of_karnataka_are_listed_once():
    from krishi_voice import catalogue as cat
    assert len(cat.DISTRICTS) == 31
    assert len({d["en"] for d in cat.DISTRICTS.values()}) == 31
    assert len({(d["lat"], d["lon"]) for d in cat.DISTRICTS.values()}) == 31
    for key, d in cat.DISTRICTS.items():
        # Karnataka lies between about 11.5 and 18.5 degrees north and 74 and 78.6 degrees east.
        assert 11.5 <= d["lat"] <= 18.5 and 74.0 <= d["lon"] <= 78.6, key


def test_every_name_of_every_district_is_read_as_that_district_and_no_other():
    from krishi_voice import catalogue as cat
    for key, d in cat.DISTRICTS.items():
        names = [d["en"], d["kn"], d["hi"], d["ta"], d["kn_stem"]] + d["alias"] + d.get("kn_alt", [])
        names += d.get("hi_alt", []) + d["ta_stem"]
        for name in names:
            assert find_districts(name) == (key, []), (key, name)
        # the name inside a sentence, with the endings each language adds
        assert find_districts("Will it rain in %s this week?" % d["en"]) == (key, []), key
        assert find_districts("%s ಜಿಲ್ಲೆಯಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ?" % d["kn"]) == (key, []), key
        assert find_districts("क्या %s में बारिश होगी?" % d["hi"]) == (key, []), key
        assert find_districts("%s மாவட்டத்தில் மழை பெய்யுமா?" % d["ta"]) == (key, []), key


@pytest.mark.parametrize("sentence,district", [
    ("Rain in Bengaluru North tomorrow", "bengaluru_north"),
    ("rain in bangalore rural", "bengaluru_north"),                  # the name until July 2025
    ("ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರದಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ", "bengaluru_north"),
    ("ದೊಡ್ಡಬಳ್ಳಾಪುರದಲ್ಲಿ ಮಳೆ", "bengaluru_north"),
    ("बेंगलुरु दक्षिण में बारिश होगी क्या", "bengaluru_south"),
    ("ರಾಮನಗರದಲ್ಲಿ ಮಳೆ ಬರುತ್ತಾ", "bengaluru_south"),                    # the name until May 2025
    ("ராமநகராவில் மழை பெய்யுமா", "bengaluru_south"),
    ("பெங்களூரு வடக்கில் மழை பெய்யுமா", "bengaluru_north"),
    ("Bengaluru rain", "bengaluru"),
    ("ಬೆಂಗಳೂರಿನಲ್ಲಿ ಮಳೆ", "bengaluru"),
    ("Mangalore rain this week", "dakshina_kannada"),                # the headquarters town
    ("ಮಂಗಳೂರಿನಲ್ಲಿ ಮಳೆ", "dakshina_kannada"),
    ("Karwar weather", "uttara_kannada"),
    ("Coorg weather", "kodagu"),
    ("ಕೊಡಗಿನಲ್ಲಿ ಮಳೆ ಬರುತ್ತದೆಯೇ", "kodagu"),
    ("ಉಡುಪಿಯಲ್ಲಿ ಮಳೆ", "udupi"),
    ("உடுப்பியில் மழை பெய்யுமா", "udupi"),
    ("Bijapur onion price", "vijayapura"),                           # the name until 2014
    ("Hospet weather", "vijayanagara"),
    ("ಬೀದರ್‌ನಲ್ಲಿ ಮಳೆ", "bidar"),
    ("ಗದಗದಲ್ಲಿ ಈರುಳ್ಳಿ ಬೆಲೆ", "gadag"),
    ("चामराजनगर में बारिश", "chamarajanagara"),
    ("சாமராஜநகரில் மழை பெய்யுமா", "chamarajanagara"),
    ("கோலாரில் தக்காளி விலை", "kolar"),
])
def test_districts_by_new_names_old_names_and_headquarters_towns(sentence, district):
    assert find_districts(sentence) == (district, [])


def test_a_short_name_inside_a_longer_one_is_not_a_second_district():
    # "Bengaluru" is inside "Bengaluru North" and "Bengaluru South": one district is heard, not two.
    assert find_districts("Bengaluru North") == ("bengaluru_north", [])
    assert find_districts("ಬೆಂಗಳೂರು ದಕ್ಷಿಣ") == ("bengaluru_south", [])
    assert find_districts("rain in Bengaluru North or Bengaluru South") == (None, ["bengaluru_north", "bengaluru_south"])
    assert find_districts("rain in Mandya or Mysuru") == (None, ["mandya", "mysuru"])


@pytest.mark.parametrize("heard,district", [("koppall", "koppal"), ("vijaypura", "vijayapura"),
                                            ("bagalkott", "bagalkote"), ("chitradurg", "chitradurga"),
                                            ("chikmagalure", "chikkamagaluru")])
def test_a_misheard_new_district_is_matched_too(heard, district):
    assert find_districts("rain in " + heard) == (district, [])
    assert find_districts("how are you") == (None, [])


def test_two_districts_in_one_sentence_are_offered_as_a_choice():
    assert find_districts("rain in Mandya or Mysuru") == (None, ["mandya", "mysuru"])


def test_crops_in_every_language():
    assert find_crop("my ragi is dry") == "ragi"
    assert find_crop("ಟೊಮೆಟೊ ಬೆಲೆ") == "tomato" and find_crop("टमाटर का भाव") == "tomato"
    assert find_crop("தக்காளி விலை") == "tomato"
    assert find_crop("price of rice") == "paddy" and find_crop("चावल का दाम") == "paddy"
    assert find_crop("how are you") is None


def test_kannada_words_inside_other_words_do_not_count():
    reading = understand("ಆದರೆ ನನ್ನ ಆರೋಗ್ಯ ಚೆನ್ನಾಗಿದೆ, ಹತ್ತಿರ ಬನ್ನಿ")    # "but", "health", "near"
    assert reading.scores == {}                # not "rate" (ದರ), not "disease" (ರೋಗ)
    assert reading.crop is None                # not "cotton" (ಹತ್ತಿ)


def test_yes_and_no():
    assert yes_or_no("yes") == "yes" and yes_or_no("ಹೌದು") == "yes" and yes_or_no("haudu sari") == "yes"
    assert yes_or_no("no") == "no" and yes_or_no("ಇಲ್ಲ") == "no" and yes_or_no("illa") == "no"
    assert yes_or_no("yes no") is None and yes_or_no("rain tomorrow") is None


def test_a_script_the_app_does_not_serve_is_noticed():
    assert understand("আমার ফসলে পোকা লেগেছে").other_script == "Bengali"
    assert understand("મારા પાકમાં જીવાત છે").other_script == "Gujarati"
    assert understand("میری فصل میں کیڑا لگ گیا ہے").other_script == "Arabic"       # Urdu
    for ours in ("ನನ್ನ ಬೆಳೆ", "मेरी फसल में कीड़ा लग गया है", "என் பயிரில் பூச்சி", "my crop", "Kolar में tomato",
                 "मेरी फसल में পোকা लग गया है",                         # one Bengali word in a Hindi sentence
                 "నా పంటకు పురుగు పట్టింది", "എന്റെ വിളയിൽ കീടം"):      # Telugu and Malayalam are served
        assert understand(ours).other_script is None, ours


def test_a_request_for_a_chemical_or_a_dose_is_flagged():
    assert understand("which pesticide and what dose for ragi").unsafe
    assert understand("ಯಾವ ಔಷಧ ಸಿಂಪಡಿಸಬೇಕು").unsafe
    assert not understand("my ragi leaves are yellow").unsafe


# --------------------------------------------------------------------------- Kannada as it is spoken and heard
# How a speech recogniser or a farmer may put the same thing: loan words in Kannada script, short spoken
# forms, older place names, a crop name split in two. Added on 29 November 2026 from a read-through of the
# word lists. They are still not a substitute for testing with a real voice: see /check.
@pytest.mark.parametrize("sentence,service,district,crop", [
    ("ಈ ವಾರ ತುಮಕೂರಲ್ಲಿ ಮಳೆ ಬರುತ್ತಾ", "weather", "tumakuru", None),
    ("ತುಮಕೂರ್ ನಲ್ಲಿ ಮಳೆ ಬರುತ್ತಾ", "weather", "tumakuru", None),          # the name with a silent ending
    ("ಕೋಲಾರ್ ಟೊಮ್ಯಾಟೋ ರೇಟ್ ಎಷ್ಟು", "price", "kolar", "tomato"),          # "rate" in Kannada script
    ("ಕೋಲಾರದಲ್ಲಿ ಟೊಮೆಟೋ ರೇಟು ಎಷ್ಟಿದೆ", "price", "kolar", "tomato"),
    ("ಮೆಕ್ಕೆ ಜೋಳದಲ್ಲಿ ಹುಳ ಬಿದ್ದಿದೆ", "pest", None, "maize"),               # maize as two words; ಹುಳ for ಹುಳು
    ("ಮುಸುಕಿನ ಜೋಳಕ್ಕೆ ಸೈನಿಕ ಹುಳು ಬಂದಿದೆ", "pest", None, "maize"),
    ("ಕಬ್ಬಿನ ಬೆಲೆ ಎಷ್ಟು", "price", None, "sugarcane"),
    ("ಕಲಬುರ್ಗಿಯಲ್ಲಿ ಮಳೆ", "weather", "kalaburagi", None),
    ("ಗುಲ್ಬರ್ಗಾದಲ್ಲಿ ಮಳೆ ಬರುತ್ತಾ", "weather", "kalaburagi", None),         # the older name
    ("ಶಿಮೊಗ್ಗದಲ್ಲಿ ಅಡಕೆ ರೇಟ್", "price", "shivamogga", "arecanut"),
    ("ಬೆಂಗ್ಳೂರಲ್ಲಿ ಮಳೆ ಇದೆಯಾ", "weather", "bengaluru", None),
    ("ಉಳ್ಳಾಗಡ್ಡಿ ದರ ಎಷ್ಟು", "price", None, "onion"),                      # the north Karnataka word for onion
    ("ಬೆಳೆ ಇನ್ಶೂರೆನ್ಸ್ ಕ್ಲೇಮ್ ಹೇಗೆ ಮಾಡೋದು", "insurance", None, None),
    ("ಯಾವ ಮದ್ದು ಹೊಡೆಯಬೇಕು", "pest", None, None),
    ("ಸ್ಪ್ರೇ ಮಾಡಬೇಕಾ", "pest", None, None),
])
def test_spoken_and_mixed_kannada_reaches_the_same_reading(sentence, service, district, crop):
    reading = understand(sentence)
    assert reading.ranked()[0][0] == service
    assert (reading.district, reading.crop) == (district, crop)


def test_a_crop_or_district_name_must_start_a_word():
    assert find_crop("ಮಳೆ ಜೋರಾಗಿ ಬರುತ್ತಿದೆ") is None          # "heavily" ends in the letters of ರಾಗಿ (ragi)
    assert find_crop("ಬೆಳೆಗೆ ರೋಗ ಹತ್ತಿದೆ") is None             # "has caught" starts with the letters of ಹತ್ತಿ (cotton)
    assert find_crop("ಹತ್ತಿ ಬೆಳೆಗೆ ಹುಳು ಹತ್ತಿದೆ") == "cotton"
    assert find_crop("ರಾಗಿಯ ಬೆಲೆ") == "ragi" and find_crop("ಭತ್ತದ ಬೆಲೆ") == "paddy"
    assert understand("ಹುಣಸೆ ಹುಳಿ ಇದೆ").scores == {}           # "sour", not a worm


def test_asking_for_a_chemical_is_flagged_in_spoken_kannada_too():
    assert understand("ಯಾವ ಮದ್ದು ಹೊಡೆಯಬೇಕು").unsafe
    assert understand("ಯಾವ ಔಷಧಿ ಹೊಡೆಯಬೇಕು ಎಷ್ಟು ಡೋಸ್").unsafe


def test_a_negated_yes_is_a_no():
    # When the app checks what it understood, it asks "Is that right?". "Not right" must never be taken as a yes.
    for said in ("not right", "not correct", "ಸರಿಯಿಲ್ಲ", "ಸರಿಯಲ್ಲ", "ಸರಿ ಇಲ್ಲ", "ಬೇಡ"):
        assert yes_or_no(said) == "no", said
    for said in ("ಹೌದ್ರಿ", "ಸರಿಯಾಗಿದೆ", "ಆಯ್ತು", "that is right"):
        assert yes_or_no(said) == "yes", said
    assert yes_or_no("ಇಲ್ಲಿ") is None and yes_or_no("ಅಲ್ಲಿ") is None      # "here", "there": neither yes nor no


# --------------------------------------------------------------------------- Hindi
# Hindi words are matched whole, with the plural and oblique forms of a noun, after ironing out spelling
# differences that do not change the word. Written on 29 November 2026; not yet
# checked by a Hindi speaker or with a real voice (see /check and docs/hindi_review.md).
@pytest.mark.parametrize("sentence,service,district,crop", [
    ("क्या इस हफ़्ते तुमकुरु में बारिश होगी?", "weather", "tumakuru", None),
    ("तुमकुर में बारिश कब होगी", "weather", "tumakuru", None),                # the older name
    ("बेंगलुरु का मौसम कैसा रहेगा", "weather", "bengaluru", None),
    ("बैंगलोर में कल बारिश होगी क्या", "weather", "bengaluru", None),
    ("कोलार मंडी में टमाटर का भाव क्या है", "price", "kolar", "tomato"),
    ("आज प्याज़ का रेट क्या चल रहा है", "price", None, "onion"),
    ("प्याज के दाम", "price", None, "onion"),                                 # written without the nukta dot
    ("मूँगफली का भाव", "price", None, "groundnut"),                           # मूँगफली and मूंगफली are one word
    ("मेरे धान में कीड़े लग गए हैं", "pest", None, "paddy"),                    # कीड़े: the plural of कीड़ा
    ("मक्के की फसल में इल्ली का प्रकोप है", "pest", None, "maize"),             # मक्के: a form of मक्का
    ("गन्ने में रोग लग गया है", "pest", None, "sugarcane"),
    ("कपास की पत्तियां पीली पड़ रही हैं", "pest", None, "cotton"),
    ("फसल बीमा का पैसा कब मिलेगा", "insurance", None, None),
    ("इन्श्योरेन्स क्लेम कैसे करें", "insurance", None, None),                 # इन्श्योरेन्स and इंश्योरेंस are one word
    ("पीएम किसान की किस्त नहीं आई", "pmkisan", None, None),
    ("PM किसान का पैसा कब आएगा", "pmkisan", None, None),                     # Latin and Devanagari in one name
    ("किसान हेल्पलाइन का नंबर क्या है", "helpline", None, None),
    ("Kolar में tomato का rate क्या है", "price", "kolar", "tomato"),         # Hindi with English words
    ("टमाटरों के दाम गिर गए हैं", "price", None, "tomato"),                    # टमाटरों: the plural with -ों
    ("खेत में कीटों का हमला हुआ है", "pest", None, None),                      # कीटों
    ("कौन सी दवाएं अच्छी हैं", "pest", None, None),                            # दवाएं
])
def test_hindi_reaches_the_same_reading(sentence, service, district, crop):
    reading = understand(sentence)
    assert reading.ranked()[0][0] == service
    assert (reading.district, reading.crop) == (district, crop)


def test_hindi_words_are_matched_whole():
    reading = understand("कलबुर्गी में दरवाज़ा बंद है")       # "the door is shut in Kalaburagi"
    assert reading.scores == {} and not reading.tomorrow     # not "rate" (दर), not "tomorrow" (कल)
    assert reading.district == "kalaburagi"
    assert find_crop("धानुका कंपनी") is None                  # a company name: not paddy (धान)
    assert understand("मंड्या में बारिश").scores == {"weather": 2}             # Mandya: not a mandi (मंडी)


def test_yes_and_no_in_hindi():
    for said in ("हाँ", "हां", "जी हाँ", "सही है", "ठीक है", "बिल्कुल"):
        assert yes_or_no(said) == "yes", said
    for said in ("नहीं", "नहीं जी", "गलत है", "सही नहीं है", "ठीक नहीं"):      # a negated yes is a no
        assert yes_or_no(said) == "no", said
    assert yes_or_no("कल") is None and yes_or_no("हाँ नहीं") is None


def test_tomorrow_and_a_request_for_a_chemical_in_hindi():
    assert understand("और कल?").tomorrow and understand("कल बारिश होगी?").tomorrow
    assert understand("कौन सी दवा डालूँ").unsafe and understand("एक एकड़ में कितनी खुराक").unsafe
    assert not understand("मेरी रागी के पत्ते पीले पड़ रहे हैं").unsafe


# --------------------------------------------------------------------------- Hindi in Latin letters
# What a voice keyboard set to "Hinglish" types into the text box (Wispr Flow has such a setting), and how
# many people type Hindi. Latin words are matched whole, so each spoken form is listed. Written on
# 29 November 2026; not yet checked by a Hindi speaker, and not yet dictated with a
# real voice keyboard.
@pytest.mark.parametrize("sentence,service,district,crop", [
    ("Tumakuru mein is hafte barish hogi kya", "weather", "tumakuru", None),
    ("kal barsaat hogi kya", "weather", None, None),
    ("meri ragi ke patte peele pad rahe hain", "pest", None, "ragi"),
    ("makka mein keede lag gaye hain", "pest", None, "maize"),
    ("kapas mein rog lag gaya hai", "pest", None, "cotton"),
    ("dhan ki fasal mein bimari hai", "pest", None, "paddy"),
    ("fasal bima ka claim kab kar sakte hain", "insurance", None, None),
    ("fasal ka muavza kab milega", "insurance", None, None),
    ("aaj Kolar mein tamatar ka bhav kya hai", "price", "kolar", "tomato"),
    ("pyaz ka daam kya hai", "price", None, "onion"),
    ("mujhe ganna bechna hai", "price", None, "sugarcane"),
    ("mungfali ki kimat kya chal rahi hai", "price", None, "groundnut"),
    ("supari ka bhav kya hai", "price", None, "arecanut"),
    ("PM Kisan ki kist kab aayegi", "pmkisan", None, None),
    ("kisan helpline number kya hai", "helpline", None, None),
    ("mere ragi leaves yellow ho rahe hain", "pest", None, "ragi"),            # Hindi and English in one sentence
    ("Kolar mein tomato ka price kya hai aaj", "price", "kolar", "tomato"),
])
def test_hindi_in_latin_letters_reaches_the_same_reading(sentence, service, district, crop):
    reading = understand(sentence)
    ranked = reading.ranked()
    assert ranked[0][0] == service
    assert len(ranked) == 1 or ranked[0][1] > ranked[1][1]
    assert (reading.district, reading.crop) == (district, crop)


def test_hindi_in_latin_letters_keeps_the_safety_rules():
    asks_for_a_chemical = understand("kaun si dawa chhidkun aur kitni matra mein")
    assert asks_for_a_chemical.unsafe and asks_for_a_chemical.amount and asks_for_a_chemical.ranked()[0][0] == "pest"
    assert understand("ek acre mein kitni khurak").unsafe
    assert not understand("meri ragi ke patte peele pad rahe hain").unsafe
    damaged = understand("meri fasal kharab ho gayi hai")                    # pest or insurance: the app asks which
    assert damaged.scores == {"pest": 1, "insurance": 1}
    assert understand("aur kal?").tomorrow and understand("aur kal?").follow_up
    assert yes_or_no("haan") == "yes" and yes_or_no("nahi") == "no" and yes_or_no("sahi nahi hai") == "no"


def test_latin_words_of_one_language_are_not_read_as_another():
    # Kannada in Latin letters: "illi" is "here", so it is not listed as the Hindi caterpillar (इल्ली).
    assert understand("illi male barutta").scores == {"weather": 2}
    # "patta" is also a land record in the south, so only the plural forms of the Hindi "leaf" are listed.
    assert understand("patta for my land").scores == {}
    assert understand("Kalaburagi weather").tomorrow is False               # "kal" is matched as a whole word


# --------------------------------------------------------------------------- Tamil
# Tamil adds endings to words, so a keyword matches at the start of a word, as in Kannada. Written on
# 29 November 2026; not yet checked by a Tamil speaker or with a real voice
# (see /check and docs/tamil_review.md).
@pytest.mark.parametrize("sentence,service,district,crop", [
    ("இந்த வாரம் தும்கூரில் மழை பெய்யுமா?", "weather", "tumakuru", None),
    ("பெங்களூரில் நாளைக்கு மழை வருமா", "weather", "bengaluru", None),
    ("மைசூர் வானிலை எப்படி இருக்கும்", "weather", "mysuru", None),
    ("கோலார் சந்தையில் தக்காளி விலை என்ன", "price", "kolar", "tomato"),
    ("வெங்காயம் ரேட் என்ன", "price", None, "onion"),
    ("ஷிமோகாவில் பாக்கு விலை", "price", "shivamogga", "arecanut"),            # the older name
    ("நெல் பயிரில் பூச்சி தாக்குதல்", "pest", None, "paddy"),
    ("கரும்பில் நோய் வந்திருக்கிறது", "pest", None, "sugarcane"),             # கரும்பில்: an ending on கரும்பு
    ("பருத்தி செடிக்கு மருந்து அடிக்கணுமா", "pest", None, "cotton"),
    ("பயிர்க்காப்பீடு பணம் எப்போது கிடைக்கும்", "insurance", None, None),       # written as one compound word
    ("பயிர் இன்சூரன்ஸ் கிளைம் எப்படி செய்வது", "insurance", None, None),
    ("பிஎம் கிசான் தவணை வரவில்லை", "pmkisan", None, None),
    ("விவசாயி உதவி எண் என்ன", "helpline", None, None),
    ("Kolar ல tomato rate என்ன", "price", "kolar", "tomato"),                # Tamil with English words
    ("நாளை கனமழை பெய்யுமா", "weather", None, None),                         # கனமழை, "heavy rain": one compound word
    ("நெல்லில் தண்டுப்புழு தாக்குதல்", "pest", None, "paddy"),                 # தண்டுப்புழு, "stem borer"
    ("தக்காளி சந்தைவிலை என்ன", "price", None, "tomato"),
])
def test_tamil_reaches_the_same_reading(sentence, service, district, crop):
    reading = understand(sentence)
    assert reading.ranked()[0][0] == service
    assert (reading.district, reading.crop) == (district, crop)


def test_tamil_words_that_only_start_like_a_keyword_do_not_count():
    assert understand("புழுதி அதிகமாக இருக்கிறது").scores == {}        # "dust", not a worm (புழு)
    assert understand("தெளிவாக சொல்லுங்கள்").scores == {}             # "say it clearly", not spraying (தெளி)
    assert find_crop("நெல்லிக்காய் விலை") is None                       # gooseberry, not paddy (நெல்)
    assert find_crop("நான் பாக்குறேன்") is None                         # "I am looking", not arecanut (பாக்கு)
    mandya = understand("மண்டியாவில் மழை")                             # Mandya, not a mandi (மண்டி)
    assert mandya.district == "mandya" and mandya.scores == {"weather": 2}
    assert understand("மண்டி விலை").scores == {"price": 4}
    assert understand("மண்புழு உரம் எங்கே கிடைக்கும்").scores == {}       # earthworm compost: not a pest
    assert understand("என்ன சேதி").scores == {}                         # "what news?", not damage (சேத)


def test_a_short_tamil_keyword_or_a_name_must_start_a_word():
    assert understand("கார்ப்பரேட் கம்பெனி").scores == {}                 # "corporate" ends in the letters of ரேட் (rate)
    assert find_crop("திருநெல்வேலியில் மழை") is None                     # Tirunelveli holds the letters of நெல் (paddy)
    assert find_crop("நெல் வயலில் மழை") == "paddy"


def test_yes_and_no_in_tamil():
    for said in ("ஆம்", "ஆமாம்", "ஆமா", "சரி", "சரிதான்"):
        assert yes_or_no(said) == "yes", said
    for said in ("இல்லை", "இல்ல", "வேண்டாம்", "தவறு", "சரியில்லை", "சரி இல்லை"):   # a negated yes is a no
        assert yes_or_no(said) == "no", said
    assert yes_or_no("இல்லம்") is None and yes_or_no("நாளை") is None       # "home": neither yes nor no


def test_tomorrow_and_a_request_for_a_chemical_in_tamil():
    assert understand("நாளை?").tomorrow and understand("நாளைக்கு மழை வருமா").tomorrow
    assert understand("எந்த மருந்து அடிக்கணும்").unsafe and understand("எவ்வளவு டோஸ்").unsafe
    assert not understand("என் ராகி இலைகள் மஞ்சளாக மாறுகின்றன").unsafe


def test_a_word_for_an_amount_is_noted_but_chooses_nothing():
    # "How much water?" is not a pest question. Only inside a pest question does the word bring the refusal.
    for sentence in ("पानी की मात्रा कितनी हो", "தண்ணீர் அளவு எவ்வளவு", "ನೀರಿನ ಪ್ರಮಾಣ ಎಷ್ಟು"):
        reading = understand(sentence)
        assert reading.amount and not reading.unsafe and reading.scores == {}, sentence


def test_every_listed_word_is_written_in_the_composed_form_the_matcher_uses():
    # The matcher compares composed (NFC) text. A list entry typed in another form would never match.
    import unicodedata
    from krishi_voice import catalogue as cat
    words = [w for s in cat.SERVICES.values() for w, _ in s["keywords"]]
    words += cat.YES_WORDS + cat.NO_WORDS + cat.NOT_YES + cat.UNSAFE_WORDS + cat.AMOUNT_WORDS + cat.TOMORROW_WORDS
    words += cat.FOLLOW_UP_WORDS + list(cat.TAMIL_COMPOUNDS)
    for topic in cat.NOT_COVERED.values():
        words += topic["words"] + [topic["name"][lang] for lang in ("kn", "hi", "ta", "te", "ml")]
    for key, alike in cat.LOOKALIKES.items():
        words += [key] + alike
    for table in (cat.DISTRICTS, cat.CROPS):
        for entry in table.values():
            words += [entry["kn"], entry["hi"], entry["ta"]] + entry.get("kn_alt", []) + entry.get("hi_alt", [])
            words += entry["ta_stem"] + ([entry["kn_stem"]] if "kn_stem" in entry else [])
    assert len(words) > 500
    for word in words:
        assert unicodedata.normalize("NFC", word) == word, word


def test_every_look_alike_and_compound_word_belongs_to_a_listed_keyword():
    from krishi_voice import catalogue as cat
    listed = {w for s in cat.SERVICES.values() for w, _ in s["keywords"]} | set(cat.YES_WORDS) | set(cat.NO_WORDS)
    listed |= {c["kn"] for c in cat.CROPS.values()} | {stem for c in cat.CROPS.values() for stem in c["ta_stem"]}
    for d in cat.DISTRICTS.values():
        listed |= {d["kn_stem"]} | set(d.get("kn_alt", [])) | set(d["ta_stem"])
    listed |= {word for topic in cat.NOT_COVERED.values() for word in topic["words"]}
    for key in list(cat.LOOKALIKES) + list(cat.TAMIL_COMPOUNDS):
        assert key in listed, key
