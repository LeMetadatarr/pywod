"""HTTP transport for the Word-of-the-Day providers.

``pywod`` aggregates several public surfaces: RSS/feed endpoints
(Merriam-Webster, TheFreeDictionary), small per-language widget XML
(Transparent Language), the Wiktionary MediaWiki API, an HTML homepage
(Urban Dictionary) and a JSON API (Wordnik). Every request travels through the
org transport :class:`unblock_requests.CloudflareSession`, a drop-in
``requests.Session`` subclass that handles anti-bot challenges (curl_cffi TLS
impersonation, a FlareSolverr proxy, or a Wayback fallback).

Transport is configurable two ways — **constructor kwargs** on
:class:`Transport`, or **environment variables** as fallback defaults (prefix
``PYWOD_``). Explicit kwargs always win over the environment.

Modes (passed straight to ``CloudflareSession``):

- ``curl_cffi`` *(default)* — live fetch with Chrome TLS impersonation when the
  ``stealth`` extra is installed, else plain ``requests``;
- ``requests`` — live fetch with plain ``requests``;
- ``wayback`` — fetch the latest Internet Archive snapshot;
- ``flaresolverr`` — fetch through a FlareSolverr proxy.

Environment fallbacks: ``PYWOD_TRANSPORT``, ``PYWOD_FLARESOLVERR_URL``,
``PYWOD_FLARESOLVERR_TIMEOUT`` (ms), ``PYWOD_WAYBACK_FALLBACK``.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from unblock_requests import CloudflareSession

from pywod.version import __version__

ENV_PREFIX = "PYWOD"

_USER_AGENT = (
    f"pywod/{__version__} (TigreGotico word-of-the-day client; "
    "https://github.com/TigreGotico/pywod)"
)

_VALID_MODES = {"requests", "curl_cffi", "wayback", "flaresolverr"}


class Transport:
    """Resolves *how* a provider endpoint is fetched, from explicit kwargs with
    environment fallbacks. Wraps a single :class:`CloudflareSession`.

    Args:
        mode:                 ``"requests"`` / ``"curl_cffi"`` / ``"wayback"`` /
                              ``"flaresolverr"``. ``None`` → resolve from the
                              environment, then auto.
        flaresolverr_url:     FlareSolverr base URL; setting this alone selects
                              the ``flaresolverr`` mode.
        flaresolverr_timeout_ms: per-request solve budget (default 60000).
        wayback_fallback:     fall back to the Wayback Machine on any live
                              failure. ``None`` → read the env flag.

    Example::

        from pywod import Transport
        t = Transport(mode="requests")
        t = Transport(mode="wayback")          # force the Internet Archive
    """

    def __init__(self, *, mode: Optional[str] = None,
                 flaresolverr_url: Optional[str] = None,
                 flaresolverr_timeout_ms: Optional[int] = None,
                 wayback_fallback: Optional[bool] = None) -> None:
        if mode is not None and mode.lower() not in _VALID_MODES:
            raise ValueError(
                f"mode must be one of {sorted(_VALID_MODES)} or None, got {mode!r}")
        self.mode = mode.lower() if mode else None
        self.flaresolverr_url = flaresolverr_url
        self.flaresolverr_timeout_ms = flaresolverr_timeout_ms
        self.wayback_fallback = wayback_fallback
        self._session: Optional[CloudflareSession] = None

    # -- session ----------------------------------------------------------

    @property
    def session(self) -> CloudflareSession:
        """The shared, lazily-built :class:`CloudflareSession`."""
        if self._session is None:
            self._session = CloudflareSession(
                mode=self.mode,
                flaresolverr_url=self.flaresolverr_url,
                flaresolverr_timeout_ms=self.flaresolverr_timeout_ms,
                wayback_fallback=self.wayback_fallback,
                env_prefix=ENV_PREFIX,
            )
            self._session.headers.update({"User-Agent": _USER_AGENT})
        return self._session

    def _resolved_mode(self) -> str:
        """The transport mode that will actually be used (for introspection)."""
        return self.session._resolved_mode()

    # -- fetch ------------------------------------------------------------

    def get_text(self, url: str, *, params: Optional[Dict[str, Any]] = None,
                 timeout: int = 30) -> str:
        """GET *url* and return the response body text (RSS / widget XML / HTML)."""
        r = self.session.get(url, params=params, timeout=timeout)
        r.raise_for_status()
        return r.text

    def get_json(self, url: str, *, params: Optional[Dict[str, Any]] = None,
                 timeout: int = 30) -> Dict[str, Any]:
        """GET *url* and return parsed JSON."""
        r = self.session.get(url, params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()


_DEFAULT_TRANSPORT: Optional[Transport] = None


def default_transport() -> Transport:
    """Return the shared, environment-driven :class:`Transport`."""
    global _DEFAULT_TRANSPORT
    if _DEFAULT_TRANSPORT is None:
        _DEFAULT_TRANSPORT = Transport()
    return _DEFAULT_TRANSPORT
