# pywod
<!-- agent-hint
covers: what the package does, install, one example, links
source: pywod/__init__.py, pywod/aggregator.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pywod gets the word of the day of public sites, as one `WordOfTheDay` record for each source. English has five sources without a key and one with a key. 30 other language codes use Transparent Language.

## Install

Python 3.11 or later. The package is not on PyPI.

```bash
git clone https://github.com/LeMetadatarr/pywod
cd pywod
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

The extra `stealth` adds `curl_cffi`, for the TLS fingerprint of a browser.

## Use

This code sends a request to the source of each language.

```py
import pywod

print(pywod.word_of_the_day("en").word)
print(pywod.word_of_the_day("es").translation)
```

## Without the network

A transport of its own gives the page. This page is made up, and nothing goes to the site.

```python
import pywod

PAGE = "<xml><word>casa</word><wordtype>Noun</wordtype><translation>house</translation><date>01-02-2030</date></xml>"


class MadeUp(pywod.Transport):
    def get_text(self, url, **kwargs):
        return PAGE


word = pywod.word_of_the_day("es", transport=MadeUp())
print(word.word, "/", word.translation, "/", word.part_of_speech, "/", word.date)
print(pywod.wod_id(word.source, word.language, word.date, word.word))
```

```text
casa / house / noun / 2030-01-02
transparent:es:2030-01-02:casa
```

## Documentation

| Page | Content |
| :--- | :--- |
| [Index](docs/index.md) | The reading order |
| [Quickstart](docs/quickstart.md) | Words by language and by source |
| [Reference](docs/api.md) | Functions and the record |
| [Providers](docs/providers.md) | Each source and its fields |
| [Transport](docs/transport.md) | Modes and variables |
| [Dataset](docs/dataset.md) | A file that grows each day |
| [Extending](docs/extending.md) | A new source |

[`examples/`](examples/) has numbered scripts. [PROVENANCE.md](PROVENANCE.md) lists the addresses and the licences of the texts.

## Terms

You are responsible for the terms of each source.

## Licence

Apache-2.0.
