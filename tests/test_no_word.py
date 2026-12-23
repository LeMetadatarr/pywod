"""A page with no word is a failure of the source, not an empty record."""
import json
import logging

import pytest

import pywod
from pywod import WordOfTheDay, dataset
from pywod.providers import (
    free_dictionary,
    merriam_webster,
    transparent,
    urban_dictionary,
    wiktionary,
    wordnik,
)
from pywod.providers.base import Provider, register, registry

BLOCK = ("<!DOCTYPE html><html><head><title>Just a moment...</title></head>"
         "<body><form id='challenge-form' action='/?a=1|b=2'></form></body></html>")


class Page:
    """A transport that answers every request with one page."""

    def __init__(self, text="", data=None):
        self.text, self.data = text, data

    def get_text(self, url, **kwargs):
        return self.text

    def get_json(self, url, **kwargs):
        return self.data


@pytest.mark.parametrize("parse", [
    merriam_webster.parse,
    free_dictionary.parse,
    lambda text: transparent.parse(text, "es"),
    wiktionary.parse,
    urban_dictionary.parse,
], ids=["merriam_webster", "free_dictionary", "transparent", "wiktionary", "urban"])
@pytest.mark.parametrize("text", ["", BLOCK], ids=["empty", "block"])
def test_a_page_with_no_word_raises(parse, text):
    with pytest.raises(RuntimeError):
        parse(text)


@pytest.mark.parametrize("parse, text", [
    (merriam_webster.parse, "<item><title> </title></item>"),
    (free_dictionary.parse, "<item><title><![CDATA[]]></title></item>"),
    (lambda text: transparent.parse(text, "es"), "<xml><word></word></xml>"),
    (wiktionary.parse, "{{WOTD||n|A thing.}}"),
    (urban_dictionary.parse, '<input name="word" value="">'),
    (wordnik.parse, {"word": "  "}),
], ids=["merriam_webster", "free_dictionary", "transparent", "wiktionary",
        "urban", "wordnik"])
def test_an_empty_word_raises(parse, text):
    with pytest.raises(RuntimeError):
        parse(text)


@pytest.mark.parametrize("source, lang, page", [
    ("merriam_webster", "en", Page(BLOCK)),
    ("free_dictionary", "en", Page(BLOCK)),
    ("transparent", "es", Page(BLOCK)),
    ("wiktionary", "en", Page(data={"parse": {"wikitext": ""}})),
])
def test_get_from_raises(source, lang, page):
    with pytest.raises(RuntimeError):
        pywod.get_from(source, lang, transport=page)


def test_the_next_source_is_tried_with_a_warning(caplog, free_dictionary_rss):
    class Feeds(Page):
        def get_text(self, url, **kwargs):
            return free_dictionary_rss if "thefreedictionary" in url else BLOCK

        def get_json(self, url, **kwargs):
            raise ValueError("not JSON")

    with caplog.at_level(logging.WARNING):
        found = pywod.word_of_the_day("en", transport=Feeds())
    assert found.source == "free_dictionary" and found.word
    assert "merriam_webster" in caplog.text and "wiktionary" in caplog.text


def test_no_source_has_a_word():
    with pytest.raises(RuntimeError):
        pywod.word_of_the_day("es", transport=Page(BLOCK))


def test_no_row_without_a_word_from_a_block_page(tmp_path):
    out = tmp_path / "wod.jsonl"
    result = dataset.build_corpus(str(out), ["es"], transport=Page(BLOCK))
    assert result == {"collected": 0, "written": 0}
    assert out.read_text(encoding="utf-8") == ""


@pytest.mark.parametrize("word", ["", "   "])
def test_an_extra_source_cannot_put_an_empty_row_in_the_corpus(tmp_path, monkeypatch, word):
    class Empty(Provider):
        id = "empty"
        languages = ["xx"]

        def fetch(self, lang="xx"):
            return WordOfTheDay(word=word, language="xx", source="empty")

    monkeypatch.setitem(registry(), "empty", Empty)
    out = tmp_path / "wod.jsonl"
    assert dataset.build_corpus(str(out), ["xx"]) == {"collected": 0, "written": 0}
    assert dataset.export_jsonl([Empty(transport=Page()).fetch()], str(out)) == 0


def test_a_row_without_a_word_does_not_block_the_word(tmp_path):
    out = tmp_path / "wod.jsonl"
    good = WordOfTheDay(word="agua", language="es", source="transparent", date="2026-05-29")
    old = {"id": "transparent:es:2026-05-29:", "word": "", "source": "transparent"}
    out.write_text(json.dumps(old) + "\n", encoding="utf-8")
    assert dataset.export_jsonl([good], str(out)) == 1
    lines = out.read_text(encoding="utf-8").splitlines()
    assert json.loads(lines[0]) == old  # what the user has stays
    assert json.loads(lines[1])["word"] == "agua"


def test_collect_warns_for_each_source_that_fails(caplog, monkeypatch):
    monkeypatch.delenv("WORDNIK_API_KEY", raising=False)
    with caplog.at_level(logging.WARNING, logger="pywod"):
        assert dataset.collect(["en", "es"], transport=Page(BLOCK)) == []
    text = caplog.text
    for source, lang in [("merriam_webster", "en"), ("free_dictionary", "en"),
                         ("urban_dictionary", "en"), ("transparent", "es")]:
        line, = [r.getMessage() for r in caplog.records
                 if source in r.getMessage() and repr(lang) in r.getMessage()]
        assert "RuntimeError" in line or "ValueError" in line or "AttributeError" in line
    assert "wordnik" not in text  # no key: not a failure


def test_export_warns_with_the_number_of_records_without_a_word(tmp_path, caplog):
    records = [WordOfTheDay(word=word, language="xx", source="empty")
               for word in ("", None, "  ", "casa")]
    with caplog.at_level(logging.WARNING, logger="pywod"):
        assert dataset.export_jsonl(records, str(tmp_path / "wod.jsonl")) == 1
    line, = [r.getMessage() for r in caplog.records]
    assert "3" in line


def test_a_source_that_gives_none_as_the_word_is_left_out(tmp_path, caplog, monkeypatch):
    class Nothing(Provider):
        id = "nothing"
        languages = ["xx"]

        def fetch(self, lang="xx"):
            return WordOfTheDay(word=None, language="xx", source="nothing")

    monkeypatch.setitem(registry(), "nothing", Nothing)
    with caplog.at_level(logging.WARNING, logger="pywod"):
        result = dataset.build_corpus(str(tmp_path / "wod.jsonl"), ["xx"])
    assert result == {"collected": 0, "written": 0}
    assert "nothing" in caplog.text and "AttributeError" not in caplog.text


@pytest.mark.parametrize("breaks, error", [("__init__", RuntimeError), ("available", OSError)])
def test_a_source_that_cannot_be_asked_does_not_lose_the_others(caplog, monkeypatch, breaks, error):
    class Good(Provider):
        id = "a_good"
        languages = ["xx"]

        def fetch(self, lang="xx"):
            return WordOfTheDay(word="casa", language="xx", source="a_good")

    class Broken(Provider):
        id = "b_broken"
        languages = ["xx"]

        def fetch(self, lang="xx"):
            raise RuntimeError("down")

    def fail(self, *args, **kwargs):
        raise error("no config")

    monkeypatch.setattr(Broken, breaks, fail)
    monkeypatch.setitem(registry(), "a_good", Good)
    monkeypatch.setitem(registry(), "b_broken", Broken)
    with caplog.at_level(logging.WARNING, logger="pywod"):
        assert [wod.word for wod in dataset.collect(["xx"])] == ["casa"]
    line, = [r.getMessage() for r in caplog.records]
    assert "b_broken" in line and "no config" in line
