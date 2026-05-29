"""Provider base class and the provider registry.

A **provider** wraps one Word-of-the-Day source. Each subclass declares:

- ``id`` — the stable source identifier used by the public API
  (``word_of_the_day(source=...)``, ``get_from(source, ...)``);
- ``languages`` — the language codes it covers (``"*"`` may appear for sources
  whose coverage is open-ended / per-subdomain);
- ``needs_key`` — whether it requires credentials (gated, skipped when unset);
- ``fetch(lang, transport)`` — returns today's :class:`WordOfTheDay` for *lang*,
  or raises.

Providers parse offline-testable text: each ``fetch`` is split into a network
call (the transport) and a pure ``parse_*`` function that takes raw text, so the
tests can feed recorded fixtures without the network.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Type

from pywod.models import WordOfTheDay
from pywod.transport import Transport, default_transport


class Provider:
    """Base class for a Word-of-the-Day source."""

    id: str = ""
    name: str = ""
    languages: List[str] = []
    needs_key: bool = False

    def __init__(self, transport: Optional[Transport] = None) -> None:
        self.transport = transport or default_transport()

    def covers(self, lang: str) -> bool:
        """Whether this provider can serve *lang*."""
        lang = (lang or "").lower()
        return "*" in self.languages or lang in self.languages

    def available(self) -> bool:
        """Whether the provider is usable now (e.g. its API key is set)."""
        return True

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        """Return today's :class:`WordOfTheDay` for *lang*. Override."""
        raise NotImplementedError


_REGISTRY: Dict[str, Type[Provider]] = {}


def register(cls: Type[Provider]) -> Type[Provider]:
    """Class decorator — register a provider by its ``id``."""
    if not cls.id:
        raise ValueError(f"{cls.__name__} must define a non-empty id")
    _REGISTRY[cls.id] = cls
    return cls


def get_provider_class(source: str) -> Type[Provider]:
    """Look up a provider class by id, raising ``KeyError`` if unknown."""
    try:
        return _REGISTRY[source]
    except KeyError:
        raise KeyError(
            f"unknown source {source!r}; known: {sorted(_REGISTRY)}") from None


def registry() -> Dict[str, Type[Provider]]:
    """The ``{id: class}`` registry (live mapping; do not mutate)."""
    return _REGISTRY
