# Dataset
<!-- agent-hint
covers: collect, export_jsonl, build_corpus, row id
source: pywod/dataset.py, pywod/ids.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: api.md
-->

`pywod.dataset` keeps the words of many days in one JSONL file.

```py
from pywod import dataset

records = dataset.collect(["en", "es"], sources=["merriam_webster", "transparent"])
dataset.export_jsonl(records, "wod.jsonl")
dataset.build_corpus("wod.jsonl", ["en", "es"])
```

| Call | Effect |
| :--- | :--- |
| `collect(langs, *, sources=None, transport=None, skip_errors=True)` | One request for each language and source. A failed one is left out, with a warning. A source without its key is left out without one |
| `export_jsonl(records, path, *, append=True)` | Adds the rows with a new id and returns their number. `append=False` overwrites the file |
| `build_corpus(path, langs, *, sources=None, transport=None)` | Both, and returns `{"collected": n, "written": m}` |

A row is `to_dict()` plus `id`. A second run for the same words adds nothing. Urban Dictionary gives no date, so a word of it is kept one time.

A record without a word gets no row, and a warning gives their number. A row without a word that is already in the file stays, and it does not stop a row with a word. Each source has its own licence, see [PROVENANCE.md](../PROVENANCE.md).

---
[← Prev](transport.md) · [Home](index.md) · [Next →](extending.md)
