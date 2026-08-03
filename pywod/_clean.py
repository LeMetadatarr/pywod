"""Internal text-cleaning helpers shared by the providers.

Each source publishes its word/definition with its own markup: HTML entities
and tags (Merriam-Webster, TheFreeDictionary), wikitext templates and wikilinks
(Wiktionary), or bracketed ``[term]`` cross-links (Urban Dictionary). These
pure-string helpers reduce those to readable plain text. Wikitext cleaning is
delegated to :mod:`pywiktionary._clean` when that sibling is installed, with a
self-contained fallback otherwise.
"""
from __future__ import annotations

import html
import re
import unicodedata
from typing import Optional

_HTML_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")
# Urban Dictionary wraps cross-referenced terms in single square brackets.
_UD_BRACKET = re.compile(r"\[([^\]]+)\]")


def normalize(text: str) -> str:
    """Unicode-normalise (NFC) and collapse runs of whitespace."""
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text)
    return _WS.sub(" ", text).strip()


def strip_html(text: str) -> str:
    """Unescape HTML entities, drop tags, collapse whitespace."""
    if not text:
        return ""
    text = html.unescape(text)
    text = _HTML_TAG.sub(" ", text)
    return normalize(text)


def strip_ud_brackets(text: str) -> str:
    """Strip Urban Dictionary ``[cross-link]`` brackets, keeping the term."""
    if not text:
        return ""
    return normalize(_UD_BRACKET.sub(r"\1", html.unescape(text)))


def clean_wikitext(text: str) -> str:
    """Reduce a wikitext fragment to readable plain text.

    Uses :func:`pywiktionary._clean.clean_wikitext` when the sibling package is
    installed; otherwise applies a minimal fallback (wikilinks → display text,
    templates dropped, apostrophe markup removed).
    """
    if not text:
        return ""
    try:
        from pywiktionary._clean import clean_wikitext as _wt
        return _wt(text)
    except Exception:
        pass
    # minimal fallback
    # {{non-gloss|...}} (and its {{n-g|...}} alias) wraps free-text glosses that
    # aren't a normal dictionary sense (idioms, taxonomic names, interjections);
    # its content *is* the definition, so keep it instead of dropping it with
    # the other templates below.
    text = re.sub(r"\{\{(?:non-gloss|n-g)\|([^{}]*)\}\}", r"\1", text, flags=re.I)
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = text.split("#")[0] if text.startswith("[[") else text
    text = re.sub(r"'{2,5}", "", text)
    text = _HTML_TAG.sub("", text)
    return normalize(text)


def first_or_none(text: Optional[str]) -> Optional[str]:
    """Return *text* normalised, or ``None`` when empty/blank."""
    if not text:
        return None
    val = normalize(text)
    return val or None
