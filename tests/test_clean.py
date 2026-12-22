import pytest

from pywod._clean import (
    clean_wikitext,
    first_or_none,
    normalize,
    strip_html,
    strip_ud_brackets,
)


def test_normalize_collapses_whitespace():
    assert normalize("  a\t b\n c ") == "a b c"


def test_strip_html_unescapes_and_drops_tags():
    assert strip_html("<p>a &amp; <em>b</em></p>") == "a & b"


def test_strip_ud_brackets():
    assert strip_ud_brackets("An [armpit] [enthusiast].") == "An armpit enthusiast."


def test_clean_wikitext_links_and_templates():
    out = clean_wikitext("An [[extensive]] {{lb|en|informal}} [[list#Noun|list]].")
    assert "[[" not in out and "{{" not in out
    assert "extensive" in out and "list" in out


def test_clean_wikitext_keeps_nongloss_content():
    # {{non-gloss|...}} carries the actual gloss text for senses that aren't a
    # normal dictionary definition (idioms, phrases); it must not be dropped
    # like the other (label/qualifier) templates.
    out = clean_wikitext("{{lb|en|informal}} {{non-gloss|to [[cause]] a thing}}")
    assert out == "(informal) to cause a thing"


@pytest.mark.parametrize("name", ["non-gloss", "non-gloss definition", "n-g", "ng", "ngd"])
def test_clean_wikitext_nongloss_names(name):
    assert clean_wikitext("{{%s|[[indicates]] relation}}" % name) == "indicates relation"


@pytest.mark.parametrize("wikitext, plain", [
    ("{{lb|en|uncountable|or|in the plural}} Water.", "(uncountable, in the plural) Water."),
    ("A {{gloss|[[river]] edge}}.", "A (river edge)."),
    ("From {{inh|en|enm|water}}, see {{m|en|wet}}.", "From water, see wet."),
    ("[[open#Adjective|open]] [[w:Sea]]<ref>x</ref><!-- y --> {{chemf|H2O}}", "open Sea"),
])
def test_clean_wikitext_plain_text(wikitext, plain):
    assert clean_wikitext(wikitext) == plain


def test_first_or_none():
    assert first_or_none("  ") is None
    assert first_or_none("x") == "x"
