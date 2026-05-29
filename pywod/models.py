"""Typed dataclass model for pywod.

A :class:`WordOfTheDay` is the single record every provider returns: today's
featured word for one language, with whatever lexical detail that source
publishes. Sources differ in what they carry — Transparent Language gives a
word plus its English translation and an example sentence; Merriam-Webster
gives a definition, pronunciation and part of speech; Wiktionary adds
etymology. Absent fields stay ``None``.

``to_dict()`` returns a JSON-serialisable plain ``dict`` (dropping ``None``
values), suitable for feeds, caches and the dataset export.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class WordOfTheDay:
    """One source's word of the day for one language.

    Attributes:
        word:           the featured headword (in ``language``).
        language:       BCP-47-ish language code the word is in (``"en"``,
                        ``"es"``, ``"pt"``, …).
        part_of_speech: normalised part of speech (``"noun"``, ``"verb"``, …)
                        when the source publishes one.
        definition:     the gloss / meaning, as plain text.
        example:        an example sentence using the word.
        ipa:            pronunciation (IPA or a respelling) when available.
        etymology:      origin note when the source publishes one.
        translation:    English (or target-language) translation, for the
                        language-learning sources that pair a foreign word with
                        a translation.
        source:         provider id (``"merriam_webster"``, ``"transparent"``…).
        source_url:     canonical URL for this word on the source.
        date:           the day this word was featured, ``"YYYY-MM-DD"``.
    """

    word: str
    language: str
    part_of_speech: Optional[str] = None
    definition: Optional[str] = None
    example: Optional[str] = None
    ipa: Optional[str] = None
    etymology: Optional[str] = None
    translation: Optional[str] = None
    source: Optional[str] = None
    source_url: Optional[str] = None
    date: Optional[str] = None

    # accepted alias for the pronunciation field
    @property
    def pronunciation(self) -> Optional[str]:
        """Alias for :attr:`ipa` (pronunciation / respelling)."""
        return self.ipa

    def to_dict(self) -> Dict[str, Any]:
        """JSON-serialisable dict, dropping ``None`` values."""
        return {k: v for k, v in dataclasses.asdict(self).items() if v is not None}


__all__ = ["WordOfTheDay"]
