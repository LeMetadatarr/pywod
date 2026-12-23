# Transport
<!-- agent-hint
covers: modes, arguments, environment variables
source: pywod/transport.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: api.md
-->

`pywod.Transport` wraps one `CloudflareSession` of [unblock_requests](https://github.com/LeMetadatarr/unblock_requests). A direct request has a timeout of 30 seconds. A request through the FlareSolverr server has the time for one solve and 30 seconds more: 90 seconds at the start.

| Mode | How a request goes out |
| :--- | :--- |
| `curl_cffi` (default) | with the TLS fingerprint of a browser when `curl_cffi` is installed, else with `requests` |
| `requests` | with `requests` |
| `wayback` | the last copy of the Internet Archive, not the word of today |
| `flaresolverr` | through a FlareSolverr server |

```py
pywod.Transport(*, mode=None, flaresolverr_url=None, flaresolverr_timeout_ms=None, wayback_fallback=None)
```

Pass it as `transport=`. Without one, all calls share `default_transport()`.

| Variable | Meaning |
| :--- | :--- |
| `PYWOD_TRANSPORT` | Mode |
| `PYWOD_FLARESOLVERR_URL` | Server address, which also selects `flaresolverr` |
| `PYWOD_FLARESOLVERR_TIMEOUT` | Milliseconds, 60,000 by default |
| `PYWOD_WAYBACK_FALLBACK` | Use the archive when the live request fails |

An argument wins over a variable. A reply from the archive can be an old word.

---
[← Prev](api.md) · [Home](index.md) · [Next →](dataset.md)
