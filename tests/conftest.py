import os

import pytest

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


def _read(name: str) -> str:
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as fh:
        return fh.read()


@pytest.fixture
def merriam_rss() -> str:
    return _read("merriam_webster.rss")


@pytest.fixture
def free_dictionary_rss() -> str:
    return _read("free_dictionary.rss")


@pytest.fixture
def transparent_es_xml() -> str:
    return _read("transparent_es.xml")


@pytest.fixture
def wiktionary_wikitext() -> str:
    return _read("wiktionary.wikitext")


@pytest.fixture
def wiktionary_nongloss_wikitext() -> str:
    return _read("wiktionary_nongloss.wikitext")


@pytest.fixture
def urban_dictionary_html() -> str:
    return _read("urban_dictionary.html")


@pytest.fixture
def wordnik_json() -> str:
    return _read("wordnik.json")
