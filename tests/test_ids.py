from pywod import WordOfTheDay, id_from_wod, wod_id, wod_to_extra


def test_wod_id_shape():
    assert wod_id("transparent", "es", "2026-05-29", "agua") == \
        "transparent:es:2026-05-29:agua"


def test_id_from_wod():
    w = WordOfTheDay(word="agua", language="es", source="transparent",
                     date="2026-05-29")
    assert id_from_wod(w) == "transparent:es:2026-05-29:agua"


def test_id_handles_missing_date():
    w = WordOfTheDay(word="cohort", language="en", source="merriam_webster")
    assert id_from_wod(w) == "merriam_webster:en::cohort"


def test_wod_to_extra_namespaced():
    w = WordOfTheDay(word="agua", language="es", translation="water",
                     part_of_speech="noun", source="transparent",
                     source_url="https://example.test", date="2026-05-29")
    extra = wod_to_extra(w)
    assert extra["wod_id"] == "transparent:es:2026-05-29:agua"
    assert extra["wod_word"] == "agua"
    assert extra["wod_lang"] == "es"
    assert extra["wod_translation"] == "water"
    assert extra["wod_pos"] == "noun"
    assert extra["wod_source"] == "transparent"
    assert all(k.startswith("wod_") for k in extra)
