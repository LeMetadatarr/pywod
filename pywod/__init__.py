"""pywod — a multi-language Word-of-the-Day aggregator client.

``pywod`` fetches *today's* featured word for a language from one of several
public, no-key sources, each wrapped as a pluggable **provider**:

- ``merriam_webster`` — English, curated (definition, pronunciation, POS);
- ``wiktionary`` — English, curated (definition + etymology);
- ``transparent`` — 100+ languages (word + English translation + example) — the
  multilingual backbone;
- ``free_dictionary`` — English plus several language subdomains;
- ``urban_dictionary`` — English slang;
- ``wordnik`` — English, key-gated (``WORDNIK_API_KEY``; skipped when unset).

Quick start::

    import pywod

    pywod.word_of_the_day("en")                 # auto-picks Merriam-Webster
    pywod.word_of_the_day("es")                 # auto-picks Transparent
    pywod.get_from("wiktionary", "en")          # a named source
    pywod.list_sources()                        # registered provider ids
    pywod.available_languages()                 # covered language codes

Every record is a :class:`WordOfTheDay`. Accumulate a multilingual corpus with
:mod:`pywod.dataset` (``export_jsonl`` / ``collect`` / ``build_corpus``).

All HTTP goes through :class:`pywod.Transport`, a wrapper over the org
:class:`unblock_requests.CloudflareSession`.
"""
from pywod.models import WordOfTheDay
from pywod.aggregator import (
    available_languages,
    get_from,
    list_sources,
    sources_for,
    word_of_the_day,
)
from pywod.providers import Provider, get_provider_class, register, registry
from pywod.transport import Transport, default_transport
from pywod.ids import id_from_wod, wod_id, wod_to_extra
from pywod.version import __version__

__all__ = [
    "WordOfTheDay",
    "word_of_the_day",
    "get_from",
    "list_sources",
    "available_languages",
    "sources_for",
    "Provider",
    "register",
    "registry",
    "get_provider_class",
    "Transport",
    "default_transport",
    "wod_id",
    "id_from_wod",
    "wod_to_extra",
    "__version__",
]
