"""Stable identity helpers for a Word-of-the-Day record.

A WOD has no opaque numeric id — it is identified by the **(source, language,
date, word)** tuple. :func:`wod_id` renders the canonical anchor
``"<source>:<lang>:<date>:<word>"`` used as the dataset's primary key, and
:func:`wod_to_extra` flattens a :class:`~pywod.models.WordOfTheDay` into a
namespaced ``extra`` dict for metadatarr-style pipelines.
"""
from __future__ import annotations

from typing import Optional

from pywod.models import WordOfTheDay


def wod_id(source: str, lang: str, date: Optional[str], word: str) -> str:
    """Canonical WOD anchor ``"<source>:<lang>:<date>:<word>"``."""
    return f"{source}:{lang}:{date or ''}:{word}"


def id_from_wod(wod: WordOfTheDay) -> str:
    """Canonical anchor for a :class:`WordOfTheDay`."""
    return wod_id(wod.source or "", wod.language, wod.date, wod.word)


def wod_to_extra(wod: WordOfTheDay) -> dict:
    """Flatten a :class:`WordOfTheDay` into a ``wod_``-namespaced extra dict."""
    extra = {
        "wod_id": id_from_wod(wod),
        "wod_word": wod.word,
        "wod_lang": wod.language,
        "wod_source": wod.source,
    }
    if wod.part_of_speech:
        extra["wod_pos"] = wod.part_of_speech
    if wod.definition:
        extra["wod_definition"] = wod.definition
    if wod.translation:
        extra["wod_translation"] = wod.translation
    if wod.ipa:
        extra["wod_ipa"] = wod.ipa
    if wod.source_url:
        extra["wod_url"] = wod.source_url
    if wod.date:
        extra["wod_date"] = wod.date
    return extra
