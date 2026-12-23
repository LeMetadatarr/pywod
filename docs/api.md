# Reference
<!-- agent-hint
covers: functions, WordOfTheDay, ids, errors
source: pywod/aggregator.py, pywod/models.py, pywod/ids.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: providers.md
-->

## Functions

| Call | Result |
| :--- | :--- |
| `word_of_the_day(lang="en", source=None, *, transport=None)` | `WordOfTheDay` |
| `get_from(source, lang="en", *, transport=None)` | `WordOfTheDay` of one source. Its errors pass through |
| `list_sources()` | source ids in the order of choice |
| `sources_for(lang)` | ids that cover a language |
| `available_languages()` | all language codes |

## Errors

| Case | Error |
| :--- | :--- |
| No source covers the language | `LookupError` |
| All sources of the language failed | `RuntimeError` |
| `get_from`, or `word_of_the_day` with `source`: the page has no word | `RuntimeError` |
| Unknown source id | `KeyError` |

Without `source`, `word_of_the_day` logs a warning for a source that fails and tries the next one.

## `WordOfTheDay`

| Field | Content |
| :--- | :--- |
| `word`, `language` | The word and its language code |
| `part_of_speech`, `definition`, `example`, `etymology` | Text or `None` |
| `ipa` | Pronunciation, IPA or a respelling. `pronunciation` is the same value |
| `translation` | English meaning |
| `source`, `source_url` | Source id and address |
| `date` | `YYYY-MM-DD` |

`to_dict()` leaves out the fields that are `None`.

## Ids

`wod_id(source, lang, date, word)` gives `source:lang:date:word`. `id_from_wod(record)` does that for a record. `wod_to_extra(record)` gives a flat `dict` with keys that start with `wod_`.

---
[← Prev](quickstart.md) · [Home](index.md) · [Next →](providers.md)
