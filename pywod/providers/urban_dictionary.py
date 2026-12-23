"""Urban Dictionary Word of the Day (English slang).

Source: the homepage ``https://www.urbandictionary.com/``. The featured WOD is
the first definition block; the page also embeds it in a "mug" purchase form
whose hidden inputs expose the fields cleanly: ``name="word"``,
``name="meaning"`` and ``name="defid"`` (the latter giving the canonical
``/define.php?defid=...`` URL). Urban Dictionary wraps cross-referenced terms in
``[brackets]``, which are stripped from the meaning.
"""
from __future__ import annotations

import re

from pywod._clean import first_or_none, strip_ud_brackets
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register

HOME_URL = "https://www.urbandictionary.com/"

_WORD = re.compile(r'name="word"\s+value="([^"]*)"', re.I)
_MEANING = re.compile(r'name="meaning"\s+value="([^"]*)"', re.I)
_DEFID = re.compile(r'name="defid"\s+value="([^"]*)"', re.I)
# example often sits in an <div class="example">...</div> after the meaning
_EXAMPLE = re.compile(
    r'<div class="example">(.*?)</div>', re.S | re.I)


def parse(html_text: str) -> WordOfTheDay:
    """Parse the Urban Dictionary homepage into today's :class:`WordOfTheDay`."""
    wm = _WORD.search(html_text)
    mm = _MEANING.search(html_text)
    word = strip_ud_brackets(wm.group(1)) if wm else ""
    if not word:
        raise RuntimeError("could not locate the Urban Dictionary word of the day")
    meaning = strip_ud_brackets(mm.group(1)) if mm else None

    defid = _DEFID.search(html_text)
    url = (f"https://www.urbandictionary.com/define.php?defid={defid.group(1)}"
           if defid else f"https://www.urbandictionary.com/define.php?term={word}")

    example = None
    em = _EXAMPLE.search(html_text)
    if em:
        example = first_or_none(strip_ud_brackets(re.sub(r"<[^>]+>", " ", em.group(1))))

    return WordOfTheDay(
        word=word,
        language="en",
        definition=first_or_none(meaning or ""),
        example=example,
        source=UrbanDictionary.id,
        source_url=url,
    )


@register
class UrbanDictionary(Provider):
    id = "urban_dictionary"
    name = "Urban Dictionary"
    languages = ["en"]

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        html_text = self.transport.get_text(HOME_URL)
        return parse(html_text)
