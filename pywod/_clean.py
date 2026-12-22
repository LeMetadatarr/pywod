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

_HTML_TAG = re.compile(r"<[^<>]+>")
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


_COMMENT_END = "-->"
_REF = re.compile(r"<ref\b[^<>]*>|</ref\s*>", re.I)
_ANGLE_LINK = re.compile(r"<<([^<>]*)>>")  # link inside a label argument
_TOKEN = re.compile(r"(\{\{|\}\}|\[\[|\]\]|\||=)")


def _drop_comments_and_refs(text: str) -> str:
    """Remove HTML comments and ``<ref>`` elements in one pass each."""
    kept, pos = [], 0
    while (start := text.find("<!--", pos)) >= 0:
        end = text.find(_COMMENT_END, start + 4)
        if end < 0:
            break
        kept.append(text[pos:start])
        pos = end + len(_COMMENT_END)
    text = "".join(kept) + text[pos:]

    kept, pos, opened = [], 0, None
    for tag in _REF.finditer(text):
        if opened is None and tag.group().endswith("/>"):
            kept.append(text[pos:tag.start()])
            pos = tag.end()
        elif opened is None and not tag.group().startswith("</"):
            opened = tag.start()
        elif opened is not None and tag.group().startswith("</"):
            kept.append(text[pos:opened])
            pos, opened = tag.end(), None
    return "".join(kept) + text[pos:]


class _Frame:
    """An open ``{{`` or ``[[``, split at its own ``|`` while it is read."""

    def __init__(self, opener: str) -> None:
        self.opener = opener
        self.args = [[]]
        self.names = [None]  # parameter name of each argument, if it has one
        self.nameable = True  # no markup yet, so a "=" ends a parameter name

    def add(self, text: str) -> None:
        self.args[-1].append(text)
        if "<" in text or "[" in text or "{" in text:
            self.nameable = False

    def pipe(self) -> None:
        self.args.append([])
        self.names.append(None)
        self.nameable = True

    def equals(self) -> None:
        if self.opener == "{{" and self.nameable:
            self.names[-1] = "".join(self.args[-1]).strip()
            self.args[-1] = []
            self.nameable = False
        else:
            self.args[-1].append("=")

    def source(self) -> str:
        """The text of a frame that never closed."""
        args = (
            ("" if name is None else name + "=") + "".join(parts)
            for name, parts in zip(self.names, self.args)
        )
        # a link loses its stray brackets, a template keeps its braces
        return ("{{" if self.opener == "{{" else "") + "|".join(args)

    def render(self) -> str:
        values = ["".join(parts) for parts in self.args]
        if self.opener == "[[":
            if len(values) == 1:  # a bare target loses anchor and namespace
                return values[0].split("#")[0].split(":", 1)[-1]
            return "|".join(values[1:])
        return _render_template(values, self.names)


def _render_template(values: list, names: list) -> str:
    name = values[0].strip().lower()
    params, position = {}, 0
    for key, value in zip(names[1:], values[1:]):
        if key is None:
            position += 1
            params[position] = value.strip()
        elif key.isdecimal() and len(key) < 10:  # int() has a limit
            params[int(key)] = value.strip()
    first = params.get(1, "")
    if name in _NON_GLOSS or name in _FIRST_ARG:
        return first
    if name in _GLOSS:
        return f"({first})" if first else ""
    if name in _LABELS:  # 1 is the language code
        labels = [
            params[i] for i in sorted(params)
            if i > 1 and params[i] and params[i].lower() not in _LABEL_JOINERS
        ]
        return f"({', '.join(labels)})" if labels else ""
    if name in _LINKS:
        return params.get(3) or params.get(2, "")
    if name in _ETYMOLOGY:
        return params.get(4) or params.get(3, "")
    return ""


def _resolve_markup(text: str) -> str:
    """Render templates and wikilinks, innermost first, in one pass."""
    out: list = []
    stack: list = []
    templates = 0

    def emit(piece: str) -> None:
        if stack:
            stack[-1].add(piece)
        else:
            out.append(piece)

    def close(frame: _Frame) -> None:
        if stack:  # rendered markup: no name can start after it
            stack[-1].args[-1].append(frame.render())
            stack[-1].nameable = False
        else:
            out.append(frame.render())

    for token in _TOKEN.split(text):
        if token in ("{{", "[["):
            stack.append(_Frame(token))
            templates += token == "{{"
        elif token == "}}" and templates:
            strays = []  # links left open in the template
            while stack[-1].opener == "[[":
                strays.append(stack.pop().source())
            if strays:
                emit("".join(reversed(strays)))
            frame = stack.pop()
            templates -= 1
            close(frame)
        elif token == "]]":
            if stack and stack[-1].opener == "[[":
                close(stack.pop())
        elif token == "|" and stack:
            stack[-1].pipe()
        elif token == "=" and stack:
            stack[-1].equals()
        elif token:
            emit(token)
    return "".join(out) + "".join(frame.source() for frame in stack)


def clean_wikitext(text: str) -> str:
    """Reduce a wikitext fragment to readable plain text.

    Wikilinks become their display text. Label, gloss, link, etymology and
    non-gloss templates keep their text; other templates are dropped. The run
    time grows linearly with the input.
    """
    if not text:
        return ""
    text = _ANGLE_LINK.sub(r"\1", _drop_comments_and_refs(text))
    text = _resolve_markup(text)
    text = re.sub(r"'{2,5}", "", text)
    text = _HTML_TAG.sub("", text)
    return normalize(text)


def first_or_none(text: Optional[str]) -> Optional[str]:
    """Return *text* normalised, or ``None`` when empty/blank."""
    if not text:
        return None
    val = normalize(text)
    return val or None
