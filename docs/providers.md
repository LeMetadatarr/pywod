# Providers
<!-- agent-hint
covers: the six sources, their languages and fields
source: pywod/providers/
generated: no
verify: python ../.github/scripts/check_examples.py
see: api.md
-->

| Id | Language | Reads | Fields besides `word` |
| :--- | :--- | :--- | :--- |
| `merriam_webster` | `en` | RSS feed | `part_of_speech`, `ipa` (respelling), `definition`, `date` |
| `wiktionary` | `en` | the page of the local date, through the MediaWiki API | `part_of_speech`, `definition`, `etymology`, `date` |
| `transparent` | 30 codes | XML for each language | `part_of_speech`, `translation`, `example`, `definition` (the example in English), `ipa` (a transliteration), `date` |
| `free_dictionary` | `en` | RSS feed | `part_of_speech`, `definition`, `example`, `date` |
| `urban_dictionary` | `en` | the home page | `definition`, `example` |
| `wordnik` | `en` | JSON API | `part_of_speech`, `definition`, `example`, `etymology`, `date` |

A field is there when the page has it. `source_url` is the address of the word on the site; for `transparent` it is the address of the XML.

The codes of `transparent` are in `pywod.providers.transparent.SLUGS`: `es fr de it pt ru zh ja ar nl pl ko tr sv fi da no cs el he hi id vi uk ro hu th fa sw tl`. `get_from("transparent", code)` also tries a code that is not in the list.

The other language addresses of TheFreeDictionary give the same English word, so pywod reads only the English one.

## Wordnik key

Set `WORDNIK_API_KEY`, or pass `api_key=` to `pywod.providers.wordnik.Wordnik`. Without a key, the choice by language passes over Wordnik, and `get_from("wordnik")` raises `RuntimeError`. The key is masked in the errors.

---
[← Prev](api.md) · [Home](index.md) · [Next →](transport.md)
