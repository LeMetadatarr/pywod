# Quickstart
<!-- agent-hint
covers: word_of_the_day, get_from, discovery
source: pywod/aggregator.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: api.md
-->

The calls on this page that return a word send requests to the sources.

```py
import pywod
```

## By language

```py
word = pywod.word_of_the_day("en")
print(word.word, word.part_of_speech, word.definition)
```

The sources of a language are asked in a fixed order, and the first answer wins. A source that raises an error, or has no key, is passed over.

## By source

```py
pywod.get_from("wiktionary", "en")
pywod.word_of_the_day("en", source="urban_dictionary")
```

## What there is

```python
import pywod

print(pywod.list_sources())
print(pywod.sources_for("fr"), len(pywod.available_languages()))
```

```text
['merriam_webster', 'wiktionary', 'transparent', 'free_dictionary', 'urban_dictionary', 'wordnik']
['transparent'] 31
```

## Check the result

A source raises `RuntimeError` for a page without a word, such as a block page or a changed page. `word_of_the_day` then tries the next source of the language, with a warning. A source that you write must raise too.

---
[← Prev](index.md) · [Home](index.md) · [Next →](api.md)
