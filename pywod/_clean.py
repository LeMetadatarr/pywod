"""Internal text-cleaning helpers shared by the providers.

Each source publishes its word/definition with its own markup: HTML entities
and tags (Merriam-Webster, TheFreeDictionary), wikitext templates and wikilinks
(Wiktionary), or bracketed ``[term]`` cross-links (Urban Dictionary). These
pure-string helpers reduce those to readable plain text.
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

# Wiktionary templates that carry reader text, with their redirects. Each is
# documented at https://en.wiktionary.org/wiki/Template:<name>
_NON_GLOSS = {"non-gloss", "non-gloss definition", "n-g", "ng", "ngd"}
_LABELS = {"lb", "lbl", "label", "tlb", "term-label"}
_LABEL_JOINERS = {"and", "or", "_", "also", "by", "with", "in", "of", "the"}
_GLOSS = {"gloss", "gl", "sense"}
_LINKS = {"l", "link", "m", "mention"}  # lang | term | display
_ETYMOLOGY = {  # target lang | source lang | term | display
    "inh", "inh+", "der", "der+", "bor", "bor+", "lbor", "slbor",
    "cog", "cognate", "noncog", "ncog", "uder", "calque", "cal", "clq",
}
_FIRST_ARG = {"vern", "taxlink", "w"}

_COMMENT_OR_REF = re.compile(r"<!--.*?-->|<ref[^>]*/>|<ref[^>]*>.*?</ref>", re.S | re.I)
# innermost template; a piped wikilink inside it stays one argument
_TEMPLATE = re.compile(r"\{\{([^{}]*)\}\}")
_ARG_PIPE = re.compile(r"\|(?![^\[\]]*\]\])")
_WIKILINK = re.compile(r"\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]")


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


def _render_template(match: "re.Match[str]") -> str:
    name, *args = (part.strip() for part in _ARG_PIPE.split(match.group(1)))
    name = name.lower()
    args = [re.sub(r"^1=", "", a) if name in _NON_GLOSS else a for a in args]
    args = [a for a in args if name in _NON_GLOSS or "=" not in a]
    if name in _NON_GLOSS or name in _FIRST_ARG or name in _GLOSS:
        text = args[0] if args else ""
        return f"({text})" if name in _GLOSS and text else text
    if name in _LABELS:
        labels = [a for a in args[1:] if a and a.lower() not in _LABEL_JOINERS]
        return f"({', '.join(labels)})" if labels else ""
    if name in _LINKS:
        return args[2] if len(args) > 2 and args[2] else "".join(args[1:2])
    if name in _ETYMOLOGY:
        return args[3] if len(args) > 3 and args[3] else "".join(args[2:3])
    return ""


def clean_wikitext(text: str) -> str:
    """Reduce a wikitext fragment to readable plain text.

    Wikilinks become their display text. Label, gloss, link, etymology and
    non-gloss templates keep their text; other templates are dropped.
    """
    if not text:
        return ""
    text = _COMMENT_OR_REF.sub("", text)
    found = 1
    while found:
        text, found = _TEMPLATE.subn(_render_template, text)
    # a bare target loses its section anchor and namespace prefix
    text = _WIKILINK.sub(
        lambda m: m.group(1) if "|" in m.group(0)
        else m.group(1).split("#")[0].split(":", 1)[-1],
        text,
    )
    text = text.replace("[[", "").replace("]]", "")
    text = re.sub(r"'{2,5}", "", text)
    text = _HTML_TAG.sub("", text)
    return normalize(text)


def first_or_none(text: Optional[str]) -> Optional[str]:
    """Return *text* normalised, or ``None`` when empty/blank."""
    if not text:
        return None
    val = normalize(text)
    return val or None
