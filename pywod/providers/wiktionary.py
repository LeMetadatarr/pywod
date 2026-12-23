"""Wiktionary Word of the day.

Source: the English Wiktionary WOTD page via the MediaWiki API
(``action=parse``, page ``Wiktionary:Word of the day/<YYYY>/<Month D>``). The
page wikitext is a single ``{{WOTD|word|pos|definition|...|comment=etymology}}``
template; we split its positional args and named ``comment`` out. Definition and
comment are wikitext, cleaned via :mod:`pywod._clean`.
"""
from __future__ import annotations

import datetime as _dt
import re
from typing import Optional

from pywod._clean import clean_wikitext, first_or_none
from pywod.models import WordOfTheDay
from pywod.providers.base import Provider, register

API_ENDPOINT = "https://en.wiktionary.org/w/api.php"

# Wiktionary's level-2 POS codes used in the {{WOTD}} template.
_POS = {
    "n": "noun", "v": "verb", "adj": "adjective", "adv": "adverb",
    "prep": "preposition", "conj": "conjunction", "interj": "interjection",
    "pron": "pronoun", "phrase": "phrase", "prov": "proverb",
    "num": "numeral", "particle": "particle", "det": "determiner",
}

# "name=value": the name holds no markup, so "{{gloss|1=x}}" is not named
_NAMED = re.compile(r"[^=\[\]<>{}|]*=")


def page_title(date: Optional[_dt.date] = None) -> str:
    """WOTD page title for *date* (default today)."""
    d = date or _dt.date.today()
    return f"Wiktionary:Word of the day/{d.year}/{d.strftime('%B')} {d.day}"


def _split_template_args(body: str):
    """Split a ``{{WOTD|...}}`` body on top-level ``|`` (respecting nesting)."""
    args, depth_t, depth_l, cur, i = [], 0, 0, [], 0
    while i < len(body):
        two = body[i:i + 2]
        if two in ("{{", "[["):
            (depth_t, depth_l) = (depth_t + (two == "{{"), depth_l + (two == "[["))
            cur.append(two); i += 2; continue
        if two in ("}}", "]]"):
            (depth_t, depth_l) = (depth_t - (two == "}}"), depth_l - (two == "]]"))
            cur.append(two); i += 2; continue
        ch = body[i]
        if ch == "|" and depth_t == 0 and depth_l == 0:
            args.append("".join(cur)); cur = []
        else:
            cur.append(ch)
        i += 1
    args.append("".join(cur))
    return args


def parse(wikitext: str, *, date: Optional[_dt.date] = None) -> WordOfTheDay:
    """Parse the WOTD page wikitext into a :class:`WordOfTheDay`."""
    start = wikitext.find("{{WOTD")
    body = wikitext[start + 2: wikitext.rfind("}}")] if start >= 0 else ""
    args = _split_template_args(body)
    positional = [a for a in args[1:] if not _NAMED.match(a)]  # 0 is the template name
    named = {a.split("=", 1)[0].strip(): a.split("=", 1)[1]
             for a in args if _NAMED.match(a)}

    word = clean_wikitext(positional[0]) if positional else ""
    if not word:
        raise RuntimeError("could not locate the Wiktionary word of the day")
    pos_code = positional[1].strip().lower() if len(positional) > 1 else ""
    definition = clean_wikitext(positional[2]) if len(positional) > 2 else None
    etymology = first_or_none(clean_wikitext(named.get("comment", "")))

    d = date or _dt.date.today()
    return WordOfTheDay(
        word=word,
        language="en",
        part_of_speech=_POS.get(pos_code, pos_code or None),
        definition=first_or_none(definition or ""),
        etymology=etymology,
        source=Wiktionary.id,
        source_url=f"https://en.wiktionary.org/wiki/{page_title(d).replace(' ', '_')}",
        date=d.isoformat(),
    )


@register
class Wiktionary(Provider):
    id = "wiktionary"
    name = "Wiktionary"
    languages = ["en"]

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        title = page_title()
        data = self.transport.get_json(API_ENDPOINT, params={
            "action": "parse", "page": title, "prop": "wikitext",
            "format": "json", "formatversion": "2", "redirects": "1",
        })
        if "error" in data:
            raise RuntimeError(f"Wiktionary WOTD page missing: {title}")
        wikitext = (data.get("parse") or {}).get("wikitext") or ""
        return parse(wikitext)
