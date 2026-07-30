# Dataset

Word of the Day is a *daily* signal: one featured word per source, per
language, per day. Running `pywod` over a set of `(source, language)` pairs
each day accumulates a multilingual lexical corpus. This is useful for
vocabulary apps, TTS or phonemics seeding, and translation pairs. Transparent
gives word, English translation, and an example sentence in both languages.

## Schema

One JSON Lines row per **(source, lang, date, word)**. Each row is the
`WordOfTheDay.to_dict()` payload plus a canonical `id`:

```json
{"id": "transparent:es:2026-05-29:asistir a", "word": "asistir a",
 "language": "es", "part_of_speech": "verb", "translation": "to attend",
 "example": "Mi hijo asiste a la universidad.",
 "definition": "My son attends the university.",
 "source": "transparent", "source_url": "https://wotd.transparent.com/rss/es-widget.xml",
 "date": "2026-05-29"}
```

`None` fields are omitted. The `id` (`pywod.ids.wod_id`) is the primary key
and the de-duplication key.

## Build and grow

```python
from pywod import dataset

# fetch today's word for each (language, covering-source) pair
rows = dataset.collect(["en", "es", "fr", "pt"],
                       sources=["merriam_webster", "transparent"])

# append to a corpus, de-duplicating on id (idempotent within a day)
dataset.export_jsonl(rows, "wod.jsonl", append=True)

# collect + append in one call; returns {"collected": n, "written": new}
dataset.build_corpus("wod.jsonl", ["en", "es", "fr", "pt"])
```

A daily cron job that calls `build_corpus` grows a single file over time.
Runs on the same day add nothing, because the ids repeat.

## Load

```python
from datasets import load_dataset
ds = load_dataset("json", data_files="wod.jsonl", split="train")
```

The file is JSONL: append-only, streamable, and loadable directly by Hugging
Face `datasets`.

---
[← Transport](transport.md) · [Home](../README.md) · [Extending →](extending.md)
