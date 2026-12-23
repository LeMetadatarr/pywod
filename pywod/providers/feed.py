"""Tiny RSS/XML helpers shared by the feed-based providers.

Kept deliberately small and dependency-free: the feeds in use are simple
single-namespace RSS2 or a flat widget ``<xml>`` document, so regex extraction
of named child elements (with ``<![CDATA[...]]>`` unwrapping) is enough and
avoids pulling a full XML parser into the dependency set.
"""
from __future__ import annotations

import re
from email.utils import parsedate_to_datetime
from typing import Optional

_ITEM = re.compile(r"<item\b[^>]*>(.*?)</item>", re.S | re.I)
_CDATA = re.compile(r"^\s*<!\[CDATA\[(.*?)\]\]>\s*$", re.S)


def first_item(xml: str) -> str:
    """Return the inner XML of the first ``<item>`` element."""
    m = _ITEM.search(xml or "")
    return m.group(1) if m else ""


def _unwrap_cdata(text: str) -> str:
    m = _CDATA.match(text or "")
    return m.group(1) if m else (text or "")


def item_text(fragment: str, tag: str) -> str:
    """Return the (CDATA-unwrapped) text of ``<tag>`` inside *fragment*.

    Handles both namespaced and plain tags; returns ``""`` when absent.
    """
    pat = re.compile(
        rf"<{re.escape(tag)}\b[^>]*>(.*?)</{re.escape(tag)}>", re.S | re.I)
    m = pat.search(fragment or "")
    if not m:
        return ""
    return _unwrap_cdata(m.group(1)).strip()


def doc_text(xml: str, tag: str) -> Optional[str]:
    """Return the text of the first ``<tag>`` anywhere in *xml*, or ``None``."""
    val = item_text(xml, tag)
    return val or None


def pub_date(fragment: str) -> Optional[str]:
    """Return the RSS ``<pubDate>`` of *fragment* as an ISO ``YYYY-MM-DD`` date.

    RSS2 ``pubDate`` is RFC 2822 (e.g. ``"Fri, 29 May 2026 01:00:01 -0400"``).
    Returns ``None`` when the tag is missing or unparseable.
    """
    raw = item_text(fragment, "pubDate")
    if not raw:
        return None
    try:
        return parsedate_to_datetime(raw).date().isoformat()
    except (TypeError, ValueError):
        return None
