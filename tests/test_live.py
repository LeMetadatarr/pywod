"""Live smoke tests — hit real Word-of-the-Day sources.

Run explicitly with ``pytest -m live``; skipped by default selections that
exclude the ``live`` marker.
"""
import pytest

import pywod

pytestmark = pytest.mark.live


def test_live_english_merriam_webster():
    w = pywod.word_of_the_day("en")  # auto -> merriam_webster
    assert w.word
    assert w.language == "en"
    assert w.source == "merriam_webster"
    assert w.definition


def test_live_spanish_transparent():
    w = pywod.word_of_the_day("es")  # auto -> transparent
    assert w.word
    assert w.language == "es"
    assert w.source == "transparent"
    # the multilingual backbone pairs the foreign word with a translation
    assert w.translation


def test_live_wiktionary_explicit():
    w = pywod.get_from("wiktionary", "en")
    assert w.word
    assert w.definition
    assert w.date
