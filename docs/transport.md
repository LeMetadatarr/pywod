# Transport

Every HTTP request `pywod` makes travels through `pywod.Transport`. This
includes RSS feeds, the Transparent widget XML, the Wiktionary API, the Urban
Dictionary homepage, and the Wordnik JSON API. `Transport` is a thin wrapper
over the org `unblock_requests.CloudflareSession`, a drop-in
`requests.Session` subclass that handles anti-bot challenges.

## Modes

| mode | behavior |
| --- | --- |
| `curl_cffi` *(default)* | live fetch with Chrome TLS impersonation when the `stealth` extra is installed, else plain `requests` |
| `requests` | live fetch with plain `requests` |
| `wayback` | fetch the latest Internet Archive snapshot |
| `flaresolverr` | fetch through a FlareSolverr proxy |

## Configure

Constructor arguments win over environment variables:

```python
from pywod import Transport, word_of_the_day

t = Transport(mode="requests")
word_of_the_day("en", transport=t)

t = Transport(mode="wayback")                     # Internet Archive
t = Transport(flaresolverr_url="http://host:8191")  # selects flaresolverr
```

Environment fallbacks (prefix `PYWOD_`):

| variable | meaning |
| --- | --- |
| `PYWOD_TRANSPORT` | `requests` / `curl_cffi` / `wayback` / `flaresolverr` |
| `PYWOD_FLARESOLVERR_URL` | FlareSolverr base URL |
| `PYWOD_FLARESOLVERR_TIMEOUT` | per-request solve budget (ms) |
| `PYWOD_WAYBACK_FALLBACK` | fall back to the archive on any live failure |

```bash
PYWOD_TRANSPORT=requests python -c "import pywod; print(pywod.word_of_the_day('es').word)"
```

`default_transport()` returns a shared transport when no `transport=` argument
is passed.

---
[← Providers](providers.md) · [Home](../README.md) · [Dataset →](dataset.md)
