"""The numbers of tests/record_check.py, which the README and docs/conversation_record.md quote."""
from record_check import KINDS, run


def test_the_numbers_quoted_in_the_documents():
    result = run()
    on, off = result["on"], result["off"]
    assert len(KINDS) == 10 and on["conversations"] == off["conversations"] == 40
    assert (on["at_once"], on["after_1"], on["after_2"], on["start_again"], on["wrong"]) == (32, 8, 0, 0, 0)
    assert (off["at_once"], off["after_1"], off["after_2"], off["start_again"], off["wrong"]) == (8, 4, 4, 24, 0)
    # Every fact that an answer took from an earlier turn names that turn, and that turn did give it.
    assert on["handed"] == on["traced"] == 56 and off["handed"] == 0
    assert (on["claim_for_damage"], off["claim_for_damage"]) == (8, 0)


def test_the_record_never_makes_an_answer_slower_or_wrong():
    for kind in run()["kinds"]:
        on, off = kind["on"], kind["off"]
        assert on["wrong"] == off["wrong"] == 0, kind["name"]
        assert on["start_again"] == 0, kind["name"]
        assert on["at_once"] >= off["at_once"], kind["name"]
