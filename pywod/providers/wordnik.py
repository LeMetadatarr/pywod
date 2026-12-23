"""Wordnik Word of the Day (English) — key-gated.

Source: the JSON API ``https://api.wordnik.com/v4/words.json/wordOfTheDay``,
which requires a free API key. The key is read from ``WORDNIK_API_KEY`` (or
passed explicitly); when unset the provider reports itself unavailable and is
skipped by the aggregator rather than raising.

The JSON carries ``word``, a ``definitions[]`` list (each ``{text, partOfSpeech,
source}``), ``examples[]`` (each ``{text}``), ``note`` and ``publishDate``.
"""
from __future__ import annotations

import logging
import os
import re
from typing import Optional

import requests

from pywod._clean import first_or_none
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register

API_URL = "https://api.wordnik.com/v4/words.json/wordOfTheDay"
ENV_KEY = "WORDNIK_API_KEY"


def parse(data: dict) -> WordOfTheDay:
    """Parse the Wordnik WOTD JSON into a :class:`WordOfTheDay`."""
    word = (data.get("word") or "").strip()
    if not word:
        raise RuntimeError("the Wordnik reply has no word of the day")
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
        source_url=f"https://www.wordnik.com/words/{word}",
        date=date,
    )


def _mask(text: str) -> str:
    return re.sub(r"(api_key=)[^&#\s'\"]*", r"\1***", text)


class _HideKey(logging.Filter):
    """Masks the key in the lines of urllib3 about a Wordnik request, and no other line."""

    def filter(self, record):
        try:
            message = record.getMessage()
        except Exception:  # a foreign record with wrong arguments: logging reports it
            return True
        if "/wordOfTheDay?api_key=" in message:
            record.msg, record.args = _mask(message), None
        return True


for _name in ("urllib3.connectionpool", "urllib3.util.retry"):
    logging.getLogger(_name).addFilter(_HideKey())


def _remove_key(exc: Exception) -> None:
    """Mask the key in the text of *exc* and in everything that it holds."""
    exc.args = (_mask(str(exc)),)
    # the transport errors underneath quote the URL too
    exc.__cause__ = exc.__context__ = None
    if not isinstance(exc, requests.RequestException):
        return
    sent = [exc.request]
    if exc.response is not None:
        for response in [exc.response, *exc.response.history]:
            response.url = _mask(response.url or "")
            if "location" in response.headers:
                response.headers["location"] = _mask(response.headers["location"])
            sent.append(response.request)
    for request in sent:
        if request is not None:
            request.url = _mask(request.url or "")


@register
class Wordnik(Provider):
    id = "wordnik"
    name = "Wordnik"
    languages = ["en"]
    needs_key = True

    def __init__(self, transport=None, *, api_key: Optional[str] = None) -> None:
        super().__init__(transport)
        self.api_key = (api_key or os.environ.get(ENV_KEY, "")).strip() or None

    def available(self) -> bool:
        return bool(self.api_key)

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        if not self.api_key:
            raise RuntimeError(
                f"wordnik requires an API key; set ${ENV_KEY} or pass api_key=")
        try:
            data = self.transport.get_json(API_URL, params={"api_key": self.api_key})
        except Exception as exc:  # the URL in the error holds the key
            _remove_key(exc)
            raise
        return parse(data)
