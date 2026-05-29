"""Wordnik Word of the Day (English) — key-gated.

Source: the JSON API ``https://api.wordnik.com/v4/words.json/wordOfTheDay``,
which requires a free API key. The key is read from ``WORDNIK_API_KEY`` (or
passed explicitly); when unset the provider reports itself unavailable and is
skipped by the aggregator rather than raising.

The JSON carries ``word``, a ``definitions[]`` list (each ``{text, partOfSpeech,
source}``), ``examples[]`` (each ``{text}``), ``note`` and ``publishDate``.
"""
from __future__ import annotations

import os
from typing import Optional

from pywod._clean import first_or_none
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register

API_URL = "https://api.wordnik.com/v4/words.json/wordOfTheDay"
ENV_KEY = "WORDNIK_API_KEY"


def parse(data: dict) -> WordOfTheDay:
    """Parse the Wordnik WOTD JSON into a :class:`WordOfTheDay`."""
    word = (data.get("word") or "").strip()
    defs = data.get("definitions") or []
    examples = data.get("examples") or []
    first_def = defs[0] if defs else {}
    pub = data.get("publishDate") or ""
    date = pub[:10] if len(pub) >= 10 else None
    return WordOfTheDay(
        word=word,
        language="en",
        part_of_speech=first_or_none((first_def.get("partOfSpeech") or "")),
        definition=first_or_none(first_def.get("text") or ""),
        example=first_or_none((examples[0].get("text") if examples else "") or ""),
        etymology=first_or_none(data.get("note") or ""),
        source=Wordnik.id,
        source_url=f"https://www.wordnik.com/words/{word}" if word else None,
        date=date,
    )


@register
class Wordnik(Provider):
    id = "wordnik"
    name = "Wordnik"
    languages = ["en"]
    needs_key = True

    def __init__(self, transport=None, *, api_key: Optional[str] = None) -> None:
        super().__init__(transport)
        self.api_key = api_key or os.environ.get(ENV_KEY)

    def available(self) -> bool:
        return bool(self.api_key)

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        if not self.api_key:
            raise RuntimeError(
                f"wordnik requires an API key; set ${ENV_KEY} or pass api_key=")
        data = self.transport.get_json(API_URL, params={"api_key": self.api_key})
        return parse(data)
