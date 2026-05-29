"""Offline aggregator/selection tests — providers are monkeypatched."""
import pytest

import pywod
from pywod import WordOfTheDay
from pywod.providers.base import Provider, register, registry


def test_list_sources_preference_order():
    sources = pywod.list_sources()
    # English curated sources lead
    assert sources[0] == "merriam_webster"
    assert "transparent" in sources


def test_available_languages_includes_multilingual():
    langs = pywod.available_languages()
    for code in ("en", "es", "fr", "pt", "de"):
        assert code in langs


def test_sources_for_english_and_spanish():
    en = pywod.sources_for("en")
    assert "merriam_webster" in en
    assert "transparent" not in en  # transparent does not list 'en'
    es = pywod.sources_for("es")
    assert es == ["transparent"]  # only multilingual backbone covers es


def test_word_of_the_day_unknown_language():
    with pytest.raises(LookupError):
        pywod.word_of_the_day("xx-nonexistent")


def test_get_from_unknown_source():
    with pytest.raises(KeyError):
        pywod.get_from("does_not_exist", "en")


def test_auto_select_falls_through_failures(monkeypatch):
    """When the first covering provider raises, the next is tried."""
    calls = []

    class FakeMW(Provider):
        id = "merriam_webster"
        languages = ["en"]

        def fetch(self, lang="en"):
            calls.append("mw")
            raise RuntimeError("boom")

    class FakeWikt(Provider):
        id = "wiktionary"
        languages = ["en"]

        def fetch(self, lang="en"):
            calls.append("wikt")
            return WordOfTheDay(word="ok", language="en", source="wiktionary")

    monkeypatch.setitem(registry(), "merriam_webster", FakeMW)
    monkeypatch.setitem(registry(), "wiktionary", FakeWikt)

    w = pywod.word_of_the_day("en")
    assert w.word == "ok"
    assert calls == ["mw", "wikt"]


def test_keyless_provider_skipped_in_auto(monkeypatch):
    """A provider reporting unavailable() is skipped, not fetched."""
    class FakeWordnik(Provider):
        id = "wordnik"
        languages = ["en"]
        needs_key = True

        def available(self):
            return False

        def fetch(self, lang="en"):  # pragma: no cover - must not run
            raise AssertionError("should be skipped")

    class FakeMW(Provider):
        id = "merriam_webster"
        languages = ["en"]

        def fetch(self, lang="en"):
            return WordOfTheDay(word="hi", language="en", source="merriam_webster")

    monkeypatch.setitem(registry(), "wordnik", FakeWordnik)
    monkeypatch.setitem(registry(), "merriam_webster", FakeMW)
    w = pywod.word_of_the_day("en")
    assert w.word == "hi"
