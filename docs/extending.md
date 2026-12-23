# Extending
<!-- agent-hint
covers: a new provider
source: pywod/providers/base.py, pywod/aggregator.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: providers.md
-->

```python
from pywod import Provider, WordOfTheDay, register, word_of_the_day


@register
class MySource(Provider):
    id = "my_source"
    languages = ["xx"]

    def fetch(self, lang="xx"):
        return WordOfTheDay(word="made up", language=lang, source=self.id)


print(word_of_the_day("xx").word)
```

```text
made up
```

- `languages = ["*"]` covers any language.
- Read pages with `self.transport.get_text()` or `get_json()`.
- Keep the parser a function of the text, and test it with a saved page in `tests/fixtures/`.
- Raise an error when the page has no word, so that `word_of_the_day` tries the next source.
- Set `source`, `source_url` and, when the source has one, `date`.
- For a source with a key, set `needs_key = True` and let `available()` say whether the key is there.

A source that is not in `pywod.aggregator._PREFERENCE` comes after the listed ones.

---
[← Prev](dataset.md) · [Home](index.md)
