import time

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


@pytest.mark.parametrize("wikitext, plain", [
    # <<x>> links inside labels: https://en.wiktionary.org/wiki/Template:label
    ("{{lb|en|<<Ireland>> (especially <<Northern Ireland>>)}} To go.",
     "(Ireland (especially Northern Ireland)) To go."),
    # numbered parameters are positional: https://www.mediawiki.org/wiki/Help:Templates
    ("{{gloss|1=river edge}}", "(river edge)"),
    ("{{m|1=en|2=wet}}", "wet"),
    ("{{lb|en|2=dated}} Old.", "(dated) Old."),
    ('<ref name="x"/> text <ref>source</ref>', "text"),
    ("[[a|{{m|en|wet}}]] {{unclosed| [[open", "wet {{unclosed| open"),
])
def test_clean_wikitext_markup(wikitext, plain):
    assert clean_wikitext(wikitext) == plain


N = 100_000


@pytest.mark.parametrize("wikitext", [
    "[[" * (N // 2),
    "{{" * (N // 2),
    "{{a|" * (N // 4) + "}}" * (N // 4),
    "{{ng|a " * (N // 7) + "}}" * (N // 7),
    "[[a|" * (N // 4) + "]]" * (N // 4),
    "{{" + "[[a " * (N // 4) + "}}",
    "{{lb|" + "a|" * (N // 2) + "}}",
    "<" * N,
    "<ref>" * (N // 5),
    "<ref " * (N // 5),
    "<!--" * (N // 4),
], ids=lambda t: t[:8])
def test_clean_wikitext_is_linear(wikitext):
    start = time.process_time()
    clean_wikitext(wikitext)
    # linear code needs well under a second here; quadratic code needs many
    assert time.process_time() - start < 3


def test_clean_wikitext_very_long_parameter_number():
    # int() refuses more than 4300 digits
    assert clean_wikitext("{{gloss|%s=x|edge}}" % ("1" * 5000)) == "(edge)"
