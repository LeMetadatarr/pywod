# API

## Functions

```python
word_of_the_day(lang: str = "en", source: str | None = None, *,
                transport: Transport | None = None) -> WordOfTheDay
```
Today's word for `lang`. With `source` set, defers to that provider; otherwise
auto-selects the first covering, available provider (preference order), trying
the next on failure. Raises `LookupError` if no provider covers `lang`, or
`RuntimeError` if every covering provider failed.

```python
get_from(source: str, lang: str = "en", *,
         transport: Transport | None = None) -> WordOfTheDay
```
Today's word from the named `source`. Raises `KeyError` for an unknown source;
propagates the provider's own errors.

```python
list_sources() -> list[str]            # registered provider ids, preference order
available_languages() -> list[str]     # sorted union of covered language codes
sources_for(lang: str) -> list[str]    # providers covering lang, preference order
```

## Model: `WordOfTheDay`

A dataclass; `to_dict()` returns a JSON-serialisable dict with `None` fields
dropped.

| field | type | notes |
| --- | --- | --- |
| `word` | `str` | the featured headword (in `language`) |
| `language` | `str` | language code (`"en"`, `"es"`, `"pt"`, …) |
| `part_of_speech` | `str \| None` | normalised POS (`"noun"`, `"verb"`, …) |
| `definition` | `str \| None` | the gloss / meaning, plain text |
| `example` | `str \| None` | an example sentence |
| `ipa` | `str \| None` | pronunciation (IPA or respelling) |
| `etymology` | `str \| None` | origin note |
| `translation` | `str \| None` | English translation (language-learning sources) |
| `source` | `str \| None` | provider id |
| `source_url` | `str \| None` | canonical URL for this word |
| `date` | `str \| None` | featured date, `"YYYY-MM-DD"` |

`wod.pronunciation` is a read-only alias for `wod.ipa`.

## Identity (`pywod.ids`)

```python
wod_id(source, lang, date, word) -> str   # "<source>:<lang>:<date>:<word>"
id_from_wod(wod: WordOfTheDay) -> str
wod_to_extra(wod: WordOfTheDay) -> dict    # wod_*-namespaced flat dict
```

## Transport

```python
Transport(*, mode=None, flaresolverr_url=None,
          flaresolverr_timeout_ms=None, wayback_fallback=None)
default_transport() -> Transport          # shared, env-driven
```
See [transport.md](transport.md).

## Providers (`pywod.providers`)

```python
Provider                       # base class: id, name, languages, needs_key,
                               #   covers(lang), available(), fetch(lang)
register(cls)                  # class decorator, registers by id
registry() -> dict[str, type]  # {id: class}
get_provider_class(id) -> type
```
See [extending.md](extending.md).
