"""Transparent Language Word of the Day — the multilingual backbone.

Source: the per-language widget XML ``https://wotd.transparent.com/rss/
<lang>-widget.xml`` (100+ languages). The small ``<xml>`` document carries
``<word>`` (in the target language), ``<wordtype>`` (part of speech),
``<translation>`` (English), ``<fnphrase>`` (a foreign-language example),
``<enphrase>`` (its English translation), ``<wordsound>`` audio and ``<date>``
(``MM-DD-YYYY``). This is a language-learning source: ``word`` is the foreign
word, ``translation`` its English meaning.
"""
from __future__ import annotations

from pywod._clean import first_or_none
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register
from pywod.providers.feed import doc_text

# the widget slug per language code (100+ available; the verified core listed)
SLUGS = {
    "es": "es", "fr": "fr", "de": "de", "it": "it", "pt": "pt",
    "ru": "ru", "zh": "zh", "ja": "ja", "ar": "ar", "nl": "nl",
    "pl": "pl", "ko": "ko", "tr": "tr", "sv": "sv", "fi": "fi",
    "da": "da", "no": "no", "cs": "cs", "el": "el", "he": "he",
    "hi": "hi", "id": "id", "vi": "vi", "uk": "uk", "ro": "ro",
    "hu": "hu", "th": "th", "fa": "fa", "sw": "sw", "tl": "tl",
}


def widget_url(lang: str) -> str:
    """Widget XML URL for *lang*."""
    slug = SLUGS.get((lang or "").lower(), (lang or "").lower())
    return f"https://wotd.transparent.com/rss/{slug}-widget.xml"


def _iso_date(mdy: str) -> str:
    """``MM-DD-YYYY`` → ``YYYY-MM-DD``; pass through anything else."""
    parts = (mdy or "").split("-")
    if len(parts) == 3 and len(parts[2]) == 4:
        m, d, y = parts
        return f"{y}-{m}-{d}"
    return mdy


def parse(xml: str, lang: str) -> WordOfTheDay:
    """Parse the Transparent widget XML into today's :class:`WordOfTheDay`."""
    word = first_or_none(doc_text(xml, "word"))
    if not word:
        raise RuntimeError("could not locate the Transparent Language word of the day")
    raw_date = doc_text(xml, "date")
    return WordOfTheDay(
        word=word,
        language=(lang or "").lower(),
        part_of_speech=first_or_none((doc_text(xml, "wordtype") or "").lower()),
        translation=first_or_none(doc_text(xml, "translation")),
        example=first_or_none(doc_text(xml, "fnphrase")),
        definition=first_or_none(doc_text(xml, "enphrase")),
        ipa=first_or_none(doc_text(xml, "wotd:transliteratedWord")),
        source=Transparent.id,
        source_url=widget_url(lang),
        date=_iso_date(raw_date) if raw_date else None,
    )


@register
class Transparent(Provider):
    id = "transparent"
    name = "Transparent Language"
    languages = list(SLUGS.keys())

    def fetch(self, lang: str = "es") -> WordOfTheDay:
        xml = self.transport.get_text(widget_url(lang))
        return parse(xml, lang)
