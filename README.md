# pywod

`pywod` is a multi-language Word-of-the-Day client. One call returns today's featured word for a language. The word comes from one of several public, no-key sources. Each source is a pluggable **provider**, and every result normalizes to one `WordOfTheDay` dataclass.

## Providers

| id | coverage | fields |
| --- | --- | --- |
| `merriam_webster` | English | word, pronunciation (respelling), part of speech, definition |
| `wiktionary` | English | word, part of speech, definition, etymology |
| `transparent` | 100+ languages (the multilingual backbone) | word, part of speech, translation, example |
| `free_dictionary` | English | word, part of speech, definition, example |
| `urban_dictionary` | English slang | word, definition, example |
| `wordnik` | English, **key-gated** (`WORDNIK_API_KEY`) | word, part of speech, definition, example, etymology |

## Install

```bash
pip install pywod
pip install pywod[stealth]      # adds curl-cffi TLS impersonation
pip install pywod[wiktionary]   # richer wikitext cleaning via pywiktionary
pip install pywod[test]         # adds pytest
```

## 30-second tour

```python
import pywod

# auto-select a provider that covers the language
en = pywod.word_of_the_day("en")          # -> Merriam-Webster
print(en.word, en.part_of_speech, en.ipa)
print(en.definition)

es = pywod.word_of_the_day("es")          # -> Transparent Language
print(es.word, "=", es.translation)       # 'asistir a' = 'to attend'
print(es.example)                          # 'Mi hijo asiste a la universidad.'

# address a provider explicitly
wk = pywod.get_from("wiktionary", "en")
print(wk.word, wk.etymology)

# what is available
pywod.list_sources()         # ['merriam_webster', 'wiktionary', 'transparent', ...]
pywod.available_languages()  # ['ar', 'cs', 'da', 'de', 'el', 'en', 'es', 'fr', ...]
pywod.sources_for("es")      # ['transparent']
```

Every record is a [`WordOfTheDay`](docs/api.md) with a `to_dict()` method.

## Accumulating a corpus

Run `pywod` daily over a set of languages to grow a multilingual
Word-of-the-Day corpus. One row per `(source, lang, date, word)`, de-duplicated
and loadable directly by Hugging Face `datasets`:

```python
from pywod import dataset
dataset.build_corpus("wod.jsonl", ["en", "es", "fr", "pt"])
```

See [docs/dataset.md](docs/dataset.md).

## Transport

All HTTP requests go through `pywod.Transport`, a wrapper over the org
[`unblock_requests`](https://github.com/LeMetadatarr/unblock_requests) package's
`CloudflareSession` (curl_cffi TLS impersonation, FlareSolverr, or Wayback
fallback). Configure it with constructor arguments or `PYWOD_*` environment
variables. See [docs/transport.md](docs/transport.md).

## Related projects

- [LeMetadatarr/unblock_requests](https://github.com/LeMetadatarr/unblock_requests): the anti-bot HTTP session `pywod.Transport` wraps.
- [LeMetadatarr/pywiktionary](https://github.com/LeMetadatarr/pywiktionary): optional wikitext cleaner used by the `wiktionary` provider.

## Docs

- [docs/quickstart.md](docs/quickstart.md)
- [docs/api.md](docs/api.md): exact signatures and model fields
- [docs/providers.md](docs/providers.md): each source and what it returns
- [docs/transport.md](docs/transport.md)
- [docs/dataset.md](docs/dataset.md)
- [docs/extending.md](docs/extending.md): write a new provider

## License

Apache License 2.0. See [LICENSE](LICENSE).
