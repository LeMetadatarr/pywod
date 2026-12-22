"""Offline provider tests — each parser is fed a recorded fixture."""
import json
import sys
import types

from pywod.providers import (
    free_dictionary,
    merriam_webster,
    transparent,
    urban_dictionary,
    wiktionary,
    wordnik,
)

NEW_YEAR = (
    "(informal) Used to indicate a person's intention to adopt significant personal "
    "changes or improvements at the start of a new calendar year."
)

CATCH_ON = (
    "(transitive (reflexive), Ireland (especially Northern Ireland), informal) "
    "Chiefly in the form catch oneself on: to cause (oneself) to get or regain a "
    "proper appreciation of a situation; to behave in the expected, sensible way; "
    "to stop fooling around or being silly. "
    "# (intransitive) "
    "## Chiefly followed by to: to cling or hold on to something; to get stuck on "
    "something; to take hold. "
    "### (New England, cooking, dated) Of food being cooked: to become stuck to the "
    "cooking vessel and brown or burn slightly. "
    "## Of an idea, a thing, etc.: to become fashionable or popular; also, to become "
    "established as standard; to become commonplace. "
    "## Followed by to: to recognize the potential of something; also, to take "
    "advantage of or use something (especially an idea, a trend, etc.). "
    "## (originally, US, informal) Chiefly followed by to: to (begin to) understand; "
    "to realize."
)


def test_merriam_webster(merriam_rss):
    w = merriam_webster.parse(merriam_rss)
    assert w.word
    assert w.language == "en"
    assert w.source == "merriam_webster"
    assert w.ipa  # respelling between backslashes
    assert w.part_of_speech  # an <em>pos</em>
    assert w.definition == (
        "Cohort refers to a group or band of individuals, as in \u201ca cohort of "
        "supporters.\u201d It can also be used for a group of individuals who have a "
        "statistical factor (such as age) in common in a demographic study, as in "
        "\u201ca cohort of people born in the 1980s.\u201d Cohort can be used for "
        "individuals too, as for a friend, companion, or colleague, but it is almost "
        "always used in its plural form."
    )
    # the bullet header (word / respelling / pos) is stripped from the gloss
    assert not w.definition.startswith(w.word)
    assert "\\" not in w.definition
    assert w.source_url and w.source_url.startswith("https://")
    # the RSS item's <pubDate> is parsed into an ISO date (regression: used to
    # be left None, breaking the dataset's (source, lang, date, word) id)
    assert w.date == "2026-05-29"


def test_free_dictionary(free_dictionary_rss):
    w = free_dictionary.parse(free_dictionary_rss, "en")
    assert w.word
    assert w.language == "en"
    assert w.source == "free_dictionary"
    assert w.definition == "The art of writing and producing plays."
    # description carries "Definition: (pos) ..." and "Usage: ..."
    assert w.part_of_speech
    assert w.example
    # the RSS item's <pubDate> is parsed into an ISO date (regression: used to
    # be left None, breaking the dataset's (source, lang, date, word) id)
    assert w.date == "2026-05-29"


def test_transparent(transparent_es_xml):
    w = transparent.parse(transparent_es_xml, "es")
    assert w.word == "asistir a"
    assert w.language == "es"
    assert w.source == "transparent"
    assert w.part_of_speech == "verb"
    assert w.definition == "My son attends the university."
    assert w.translation == "to attend"
    assert w.example  # the foreign-language phrase
    assert w.date == "2026-05-29"  # MM-DD-YYYY normalised to ISO


def test_wiktionary(wiktionary_wikitext):
    w = wiktionary.parse(wiktionary_wikitext)
    assert w.word
    assert w.language == "en"
    assert w.source == "wiktionary"
    assert w.definition == CATCH_ON


def test_urban_dictionary(urban_dictionary_html):
    w = urban_dictionary.parse(urban_dictionary_html)
    assert w.word == "Pitpig"
    assert w.language == "en"
    assert w.source == "urban_dictionary"
    assert w.definition == (
        "An armpit enthusiast \u2014 typically of the scent, appearance, and touch of "
        "hairy underarms."
    )
    assert "defid=" in w.source_url


def test_wiktionary_nongloss_definition_kept(wiktionary_nongloss_wikitext):
    # {{non-gloss|...}} wraps free-text glosses (idioms, phrases, taxonomic
    # names); its content is the definition itself and must survive cleanup
    # (regression: the fallback template-stripper used to delete it wholesale,
    # leaving definition=None).
    w = wiktionary.parse(wiktionary_nongloss_wikitext)
    assert w.word == "new year, new me"
    assert w.part_of_speech == "phrase"
    assert w.definition == NEW_YEAR


def test_wiktionary_ignores_module_named_pywiktionary(wiktionary_nongloss_wikitext, monkeypatch):
    # the PyPI name "pywiktionary" belongs to another project
    stub = types.ModuleType("pywiktionary")
    stub._clean = types.ModuleType("pywiktionary._clean")
    stub._clean.clean_wikitext = lambda text: "stub"
    monkeypatch.setitem(sys.modules, "pywiktionary", stub)
    monkeypatch.setitem(sys.modules, "pywiktionary._clean", stub._clean)
    w = wiktionary.parse(wiktionary_nongloss_wikitext)
    assert w.definition == NEW_YEAR


def test_wordnik(wordnik_json):
    w = wordnik.parse(json.loads(wordnik_json))
    assert w.word == "ebullient"
    assert w.language == "en"
    assert w.source == "wordnik"
    assert w.part_of_speech == "adjective"
    assert w.definition == "Overflowing with enthusiasm or excitement."
    assert w.example
    assert w.etymology
    assert w.date == "2026-05-29"


def test_wiktionary_definition_with_numbered_parameter():
    w = wiktionary.parse("{{WOTD|bank|n|A {{gloss|1=river edge}}.|May|30}}")
    assert w.definition == "A (river edge)."
