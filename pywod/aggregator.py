"""The public Word-of-the-Day API: source selection over the provider registry.

``pywod`` aggregates several sources, each covering some set of languages. The
top-level functions pick a provider that covers the requested language (honouring
a per-language preference order), or address one explicitly by id:

- :func:`word_of_the_day(lang, source)` — today's word for *lang*, auto-picking
  a provider (or using *source* when given);
- :func:`get_from(source, lang)` — today's word from a named provider;
- :func:`list_sources()` — the registered provider ids;
- :func:`available_languages()` — every language code some provider covers.

Providers that need a key and have none are skipped during auto-selection.
"""
from __future__ import annotations

import logging
from typing import Dict, List, Optional

from pywod.models import WordOfTheDay
from pywod.providers import get_provider_class, registry
from pywod.transport import Transport

LOG = logging.getLogger(__name__)

# Preference order when auto-selecting a provider for a language. English leans
# on the curated dictionaries first; everything else rides the multilingual
# backbone, then the localized dictionary.
_PREFERENCE = [
    "merriam_webster",   # en, curated
    "wiktionary",        # en, curated + etymology
    "transparent",       # multilingual backbone
    "free_dictionary",   # en + several languages
    "urban_dictionary",  # en slang
    "wordnik",           # en, key-gated (skipped without a key)
]


def list_sources() -> List[str]:
    """Registered provider ids, in preference order then any extras."""
    known = set(registry())
    ordered = [s for s in _PREFERENCE if s in known]
    ordered += sorted(known - set(ordered))
    return ordered


def _instantiate(source: str, transport: Optional[Transport]):
    cls = get_provider_class(source)
    return cls(transport=transport)


def available_languages() -> List[str]:
    """Sorted union of every language code covered by some provider.

    Open-ended (``"*"``) coverage is reported literally as ``"*"``.
    """
    langs: set = set()
    for cls in registry().values():
        langs.update(cls.languages)
    return sorted(langs)


def sources_for(lang: str) -> List[str]:
    """Provider ids that cover *lang*, in preference order."""
    lang = (lang or "").lower()
    out = []
    for source in list_sources():
        cls = registry()[source]
        if "*" in cls.languages or lang in cls.languages:
            out.append(source)
    return out


def get_from(source: str, lang: str = "en", *,
             transport: Optional[Transport] = None) -> WordOfTheDay:
    """Today's :class:`WordOfTheDay` from a named *source*.

    Raises ``KeyError`` for an unknown source and propagates the provider's own
    errors (network, missing key, unparseable page).

    Example::

        import pywod
        pywod.get_from("transparent", "fr")
    """
    provider = _instantiate(source, transport)
    return provider.fetch(lang)


def word_of_the_day(lang: str = "en", source: Optional[str] = None, *,
                    transport: Optional[Transport] = None) -> WordOfTheDay:
    """Today's :class:`WordOfTheDay` for *lang*.

    With *source* given, defers to that provider. Otherwise auto-selects the
    first provider (in preference order) that covers *lang* and is available;
    each candidate is tried in turn and the first success is returned.

    Raises ``LookupError`` when no provider covers *lang*, and
    :class:`RuntimeError` when every covering provider failed.

    Example::

        import pywod
        pywod.word_of_the_day("en")                       # Merriam-Webster
        pywod.word_of_the_day("es")                       # Transparent
        pywod.word_of_the_day("en", source="wiktionary")  # explicit
    """
    if source is not None:
        return get_from(source, lang, transport=transport)

    candidates = sources_for(lang)
    if not candidates:
        raise LookupError(
            f"no provider covers language {lang!r}; "
            f"available: {available_languages()}")

    errors: Dict[str, str] = {}
    for src in candidates:
        provider = _instantiate(src, transport)
        if not provider.available():
            errors[src] = "unavailable (missing key)"
            continue
        try:
            return provider.fetch(lang)
        except Exception as exc:  # try the next provider
            errors[src] = f"{type(exc).__name__}: {exc}"
            LOG.warning("%s failed: %s", src, errors[src])
    raise RuntimeError(
        f"all providers for {lang!r} failed: {errors}")
