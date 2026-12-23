"""TheFreeDictionary Word of the Day (English).

Source: the RSS feed ``https://www.thefreedictionary.com/_/WoD/rss.aspx``. The
newest ``<item>`` ``<title>`` is the headword; the CDATA ``<description>`` is
structured as ``Definition: (pos) gloss.<br/> Synonyms: ...<br/> Usage:
example`` — we split the part of speech, definition and usage example out of it.

TheFreeDictionary publishes the WoD feed on language subdomains too
(``es.``, ``de.``, ``fr.`` …), but every subdomain feed serves the *same*
English word of the day, so this provider covers English only. The multilingual
backbone is :mod:`pywod.providers.transparent`.
"""
from __future__ import annotations

import re

from pywod._clean import first_or_none, strip_html
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register
from pywod.providers.feed import first_item, item_text, pub_date

FEED_URL = "https://www.thefreedictionary.com/_/WoD/rss.aspx"

_POS = re.compile(r"\(([^)]+)\)")


def feed_url(lang: str = "en") -> str:
    """RSS URL for the English WoD feed."""
    return FEED_URL


def parse(xml: str, lang: str = "en") -> WordOfTheDay:
    """Parse the TFD RSS feed text into today's :class:`WordOfTheDay`."""
    item = first_item(xml)
    word = strip_html(item_text(item, "title"))
    if not word:
        raise RuntimeError("could not locate the TheFreeDictionary word of the day")
    link = first_or_none(item_text(item, "link"))
    raw_desc = item_text(item, "description")

    # split the HTML description into <br/>-delimited segments
    segments = re.split(r"<br\s*/?>", raw_desc, flags=re.I)
    definition = pos = example = None
    for seg in segments:
        plain = strip_html(seg)
        low = plain.lower()
        if low.startswith("definition:"):
            body = plain.split(":", 1)[1].strip()
            pm = _POS.match(body)
            if pm:
                pos = first_or_none(pm.group(1).strip().lower())
                body = body[pm.end():].strip()
            definition = first_or_none(body)
        elif low.startswith("usage:"):
            example = first_or_none(plain.split(":", 1)[1].strip())

    if definition is None:
        definition = first_or_none(strip_html(raw_desc))

    return WordOfTheDay(
        word=word,
        language=(lang or "en").lower(),
        part_of_speech=pos,
        definition=definition,
        example=example,
        source=FreeDictionary.id,
        source_url=link,
        date=pub_date(item),
    )


@register
class FreeDictionary(Provider):
    id = "free_dictionary"
    name = "TheFreeDictionary"
    languages = ["en"]

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        xml = self.transport.get_text(feed_url(lang))
        return parse(xml, lang)
