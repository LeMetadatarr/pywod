# AGENTS.md — pywod

Multi-language Word-of-the-Day aggregator client. A pluggable set of
**providers** each return today's featured word for a language as a single
`WordOfTheDay` dataclass; the aggregator picks a provider that covers the
requested language. All sources are public and no-key (except `wordnik`, which
is key-gated and skipped without a key).

## Setup

```bash
pip install -e .
pip install -e ".[stealth]"      # adds curl-cffi TLS impersonation
pip install -e ".[wiktionary]"   # richer wikitext cleaning via pywiktionary
pip install -e ".[test]"         # adds pytest
```

Pure-Python, requires Python >= 3.8. Runtime deps: `requests`,
`unblock_requests`. `curl-cffi` is the optional stealth backend; `pywiktionary`
optionally sharpens the Wiktionary provider's wikitext cleaning.

## Test

```bash
pytest -m "not live"     # offline: fixture-driven, no network
pytest -m live           # live smoke (Merriam-Webster EN + Transparent ES + Wiktionary)
```

Offline tests feed each provider's pure `parse(...)` function a recorded fixture
under `tests/fixtures/` — no network. The live tests in `tests/test_live.py` are
the only ones that touch the network; excluded by `-m "not live"`.

## Layout

- `pywod/__init__.py` — public API surface.
- `pywod/aggregator.py` — `word_of_the_day`, `get_from`, `list_sources`,
  `available_languages`, `sources_for`; provider selection over the registry
  with a per-language preference order and fall-through on failure.
- `pywod/models.py` — the `WordOfTheDay` dataclass with `to_dict()`.
- `pywod/transport.py` — `Transport` wrapping one
  `unblock_requests.CloudflareSession`; `get_text(url, params=)` for feeds/HTML,
  `get_json(url, params=)` for JSON APIs. Modes: `curl_cffi` (default) /
  `requests` / `wayback` / `flaresolverr`. Env prefix `PYWOD_`.
- `pywod/_clean.py` — `strip_html`, `strip_ud_brackets`, `clean_wikitext`
  (defers to `pywiktionary._clean` when installed), `normalize`, `first_or_none`.
- `pywod/ids.py` — `wod_id` / `id_from_wod` / `wod_to_extra` (anchor
  `"<source>:<lang>:<date>:<word>"`, keys namespaced `wod_`).
- `pywod/dataset.py` — accumulating multilingual corpus: `collect`,
  `export_jsonl` (append + de-dup on id), `build_corpus`; one row per
  `(source, lang, date, word)`.
- `pywod/providers/` — one module per source, each a `Provider` subclass split
  into a `fetch` (transport call) and a pure `parse` (offline-testable):
  `merriam_webster`, `wiktionary`, `transparent`, `free_dictionary`,
  `urban_dictionary`, `wordnik`. `base.py` holds the registry + `@register`;
  `feed.py` holds the tiny RSS/XML extraction helpers.
- `examples/` — runnable numbered scripts; `docs/` — usage docs.

## Conventions (org hard rules)

- Branches: work on `dev`, stable on `master`; `dev` is the GitHub default.
  Never use `main`.
- Never edit `pywod/version.py`; gh-automations bumps semver from
  conventional-commit prefixes.
- New repos are private by default.
- Commit identity: JarbasAi <jarbasai@mailfence.com>.
- Reference `OpenVoiceOS/gh-automations` reusable workflows at `@dev`.
- No Neon / `neon-*` references.
- No meta-commentary in code/docs/commits/PRs.

## Gotchas

- `language` codes are short codes (`"en"`, `"es"`, `"pt"`), not full names.
  Transparent's verified codes live in `providers.transparent.SLUGS`; unknown
  codes pass through to the widget URL as-is.
- TheFreeDictionary publishes its WoD feed on language subdomains, but every
  subdomain serves the *same English word*, so `free_dictionary` covers `en`
  only. The genuine multilingual source is `transparent`.
- `wordnik` needs `WORDNIK_API_KEY`; without it `available()` is `False` and
  auto-selection skips it (`get_from("wordnik", ...)` without a key raises).
- A pytest plugin in some shared envs can fail to import; run with
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` if collection errors on an unrelated
  package.
- No `.github/workflows/` yet — see TODO.md.
