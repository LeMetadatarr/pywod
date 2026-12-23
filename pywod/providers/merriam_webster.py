"""Merriam-Webster Word of the Day (English).

Source: the public RSS2 feed ``https://www.merriam-webster.com/wotd/feed/rss2``.
The newest ``<item>`` is today's word: ``<title>`` is the headword, and the
``<description>`` HTML carries the pronunciation respelling (``\\KOH-hort\\``),
the part of speech (in an ``<em>``) and the definition paragraphs.
"""
from __future__ import annotations

import re

from pywod._clean import first_or_none, strip_html
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register
from pywod.providers.feed import first_item, item_text, pub_date

FEED_URL = "https://www.merriam-webster.com/wotd/feed/rss2"

# respelling between backslashes:  \KOH-hort\
_RESPELL = re.compile(r"\\([^\\]+)\\")
# "... for May 29, 2026 is:" header — drop it from the definition
_HEADER = re.compile(r"Merriam-Webster's Word of the Day for [^:]+:\s*", re.I)


def parse(xml: str) -> WordOfTheDay:
    """Parse the MW RSS feed text into today's :class:`WordOfTheDay`."""
    item = first_item(xml)
    word = strip_html(item_text(item, "title"))
    if not word:
        raise RuntimeError("could not locate the Merriam-Webster word of the day")
    link = first_or_none(item_text(item, "link"))
    raw_desc = item_text(item, "description")

    ipa = None
    m = _RESPELL.search(raw_desc)
    if m:
        ipa = first_or_none(m.group(1))

    # part of speech: an <em>noun</em> sitting after the respelling
    pos = None
    pm = re.search(r"<em>([a-z ]+)</em>", raw_desc, re.I)
    if pm:
        pos = first_or_none(pm.group(1).strip().lower())

    text = strip_html(raw_desc)
    text = _HEADER.sub("", text)

    # the plain text reads "<word> • \respell\ • <pos> <definition...>".
    # drop the bullet-separated header (word / respelling / pos), keep the rest.
    definition = text
    parts = re.split(r"\s*•\s*", text, maxsplit=2)
    if len(parts) == 3:
        definition = parts[2]
        # strip a leading part-of-speech token if it duplicates `pos`
        if pos and definition.lower().startswith(pos):
            definition = definition[len(pos):].lstrip(" :—-").strip()
    # trim trailing usage examples / "See the entry" apparatus
    definition = re.split(r"\s*//|\s*See the entry", definition, maxsplit=1)[0].strip()

    return WordOfTheDay(
        word=word,
        language="en",
        part_of_speech=pos,
        definition=first_or_none(definition),
        ipa=ipa,
        source=MerriamWebster.id,
        source_url=link,
        date=pub_date(item),
    )


@register
class MerriamWebster(Provider):
    id = "merriam_webster"
    name = "Merriam-Webster"
    languages = ["en"]

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        xml = self.transport.get_text(FEED_URL)
        return parse(xml)
