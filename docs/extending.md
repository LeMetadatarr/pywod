# Extending — writing a provider

A provider wraps one Word-of-the-Day source. Subclass `pywod.Provider`, declare
its identity and coverage, and implement `fetch`.

```python
from pywod import Provider, register, WordOfTheDay


@register
class MySource(Provider):
    id = "my_source"             # stable id used by get_from / source=
    name = "My Source"
    languages = ["en", "de"]     # codes covered; "*" for open-ended coverage
    needs_key = False            # True if it requires credentials

    def fetch(self, lang: str = "en") -> WordOfTheDay:
        text = self.transport.get_text("https://example.test/wotd.rss")
        return parse(text, lang)
```

The `@register` decorator adds the class to the registry, so `list_sources()`,
`sources_for()`, `available_languages()`, `get_from()` and the auto-selection in
`word_of_the_day()` all pick it up.

## Conventions

- **Split network from parsing.** Keep `fetch` to the transport call plus a pure
  `parse(text, lang) -> WordOfTheDay` function. The pure parser is what the
  offline tests feed a recorded fixture; record a fixture under
  `tests/fixtures/` and add a test that asserts the populated fields.
- **Use `self.transport`.** `Transport.get_text(url, params=...)` for
  RSS/XML/HTML, `Transport.get_json(url, params=...)` for JSON APIs. Never build
  your own session — the org transport handles anti-bot/Wayback.
- **Clean the text.** `pywod._clean` has `strip_html`, `strip_ud_brackets`,
  `clean_wikitext` and `first_or_none` (returns `None` for blank).
- **Key-gated sources.** Set `needs_key = True`, read the key in `__init__`, and
  override `available()` to return whether the key is set — auto-selection skips
  unavailable providers instead of failing.
- **Set `source` and `source_url`** on every returned `WordOfTheDay`, and `date`
  when the source publishes one (normalise to `YYYY-MM-DD`).

## Selection order

`word_of_the_day` honours the preference list in `pywod.aggregator._PREFERENCE`;
ids not listed there are appended alphabetically by `list_sources()`. A new
English provider is reachable immediately via `get_from`, and joins
auto-selection after the listed ones.
