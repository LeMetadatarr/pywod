from pywod import WordOfTheDay


def test_to_dict_drops_none():
    w = WordOfTheDay(word="agua", language="es", translation="water",
                     source="transparent")
    d = w.to_dict()
    assert d == {
        "word": "agua", "language": "es", "translation": "water",
        "source": "transparent",
    }
    assert "definition" not in d  # None dropped


def test_pronunciation_alias():
    w = WordOfTheDay(word="cohort", language="en", ipa="KOH-hort")
    assert w.pronunciation == "KOH-hort"


def test_round_trippable_fields():
    w = WordOfTheDay(
        word="cohort", language="en", part_of_speech="noun",
        definition="a group", example="a cohort of students",
        ipa="KOH-hort", etymology="from Latin cohors",
        translation=None, source="merriam_webster",
        source_url="https://example.test", date="2026-05-29",
    )
    d = w.to_dict()
    for k in ("word", "language", "part_of_speech", "definition", "example",
              "ipa", "etymology", "source", "source_url", "date"):
        assert k in d
    assert "translation" not in d
