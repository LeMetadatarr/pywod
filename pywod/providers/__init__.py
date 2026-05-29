"""Word-of-the-Day providers.

Importing this package registers every built-in provider (each module calls
:func:`pywod.providers.base.register` on its class). The aggregator
(:mod:`pywod.aggregator`) drives selection over the registry.
"""
from pywod.providers.base import (
    Provider,
    get_provider_class,
    register,
    registry,
)
# import side effects register the providers
from pywod.providers import (  # noqa: F401
    free_dictionary,
    merriam_webster,
    transparent,
    urban_dictionary,
    wiktionary,
    wordnik,
)

__all__ = ["Provider", "register", "registry", "get_provider_class"]
