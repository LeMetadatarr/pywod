# Quickstart

`pywod` fetches *today's* word of the day for a language from a pluggable set
of public sources and normalizes each result into one `WordOfTheDay` object.

## Install

```bash
pip install pywod
pip install pywod[stealth]      # adds curl-cffi TLS impersonation
pip install pywod[wiktionary]   # richer wikitext cleaning via pywiktionary
pip install pywod[test]         # adds pytest
```

## Today's word for a language

```python
import pywod

en = pywod.word_of_the_day("en")     # auto-picks Merriam-Webster
print(en.word)                        # 'cohort'
print(en.part_of_speech)              # 'noun'
print(en.ipa)                         # 'KOH-hort'
print(en.definition)
```

`word_of_the_day(lang, source=None)` auto-selects the first provider, in
preference order, that covers `lang` and is available. It tries the next
provider on failure. Pass `source=` to force one provider.

## A non-English language

```python
es = pywod.word_of_the_day("es")     # auto-picks Transparent Language
print(es.word, "=", es.translation)  # 'asistir a' = 'to attend'
print(es.example)                     # 'Mi hijo asiste a la universidad.'
print(es.date)                        # '2026-05-29'
```

Transparent Language is the multilingual backbone. It covers 100+ languages
and pairs the foreign `word` with its English `translation` and an `example`
sentence.

## A specific source

```python
pywod.get_from("wiktionary", "en")        # word + etymology
pywod.get_from("urban_dictionary", "en")  # English slang
pywod.get_from("free_dictionary", "en")   # definition + usage example
```

## Discovery

```python
pywod.list_sources()          # registered provider ids, preference order
pywod.available_languages()   # every covered language code
pywod.sources_for("fr")       # providers that cover French -> ['transparent']
```

## Next

- [api.md](api.md): every function signature and model field
- [providers.md](providers.md): each source and the fields it populates
- [transport.md](transport.md): transport modes, anti-bot handling, and Wayback
- [dataset.md](dataset.md): the accumulating multilingual corpus
- [extending.md](extending.md): add a new provider

---
[Home](../README.md) · [API →](api.md)
