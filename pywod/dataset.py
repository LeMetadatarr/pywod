"""HF-publishable accumulating multilingual Word-of-the-Day corpus.

Word of the Day is a *daily* signal: running ``pywod`` over a set of
(source, language) pairs each day accumulates a multilingual lexical corpus —
one row per **(source, lang, date, word)**. :func:`export_jsonl` appends such
rows to a JSON Lines file (de-duplicating on the WOD id), so a daily cron grows
one file over time; :func:`collect` fetches today's words across providers and
languages and returns the rows.

Each row is the :meth:`~pywod.models.WordOfTheDay.to_dict` payload plus an
``id`` key (the :func:`pywod.ids.wod_id` anchor). Load with
``datasets.load_dataset("json", data_files="wod.jsonl")``. See
``docs/dataset.md`` for the ML rationale.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from pywod.aggregator import get_from, sources_for
from pywod.ids import id_from_wod
from pywod.models import WordOfTheDay
from pywod.providers import get_provider_class
from pywod.transport import Transport

LOG = logging.getLogger(__name__)


def to_row(wod: WordOfTheDay) -> dict:
    """A dataset row: the WOD dict with its canonical ``id`` prepended."""
    row = {"id": id_from_wod(wod)}
    row.update(wod.to_dict())
    return row


def _read_ids(path: Path) -> set:
    ids: set = set()
    if path.exists():
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    ids.add(json.loads(line).get("id"))
                except json.JSONDecodeError:
                    continue
    return ids


def export_jsonl(words: Iterable[WordOfTheDay], path: str, *,
                 append: bool = True) -> int:
    """Write/append WOD rows to *path*, de-duplicating on the WOD id.

    A record without a word gets no row. Returns the number of *new* rows
    written. With ``append=False`` the file is
    truncated first.

    Args:
        words:  iterable of :class:`WordOfTheDay`.
        path:   output ``.jsonl`` path.
        append: append to an existing corpus (default) or overwrite.
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = _read_ids(out) if append else set()
    mode = "a" if append and out.exists() else "w"
    n = empty = 0
    with open(out, mode, encoding="utf-8") as fh:
        for wod in words:
            if not (wod.word or "").strip():
                empty += 1
                continue
            row = to_row(wod)
            if row["id"] in seen:
                continue
            seen.add(row["id"])
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    if empty:
        LOG.warning("left out %d records without a word", empty)
    return n


def collect(langs: Iterable[str], *, sources: Optional[Iterable[str]] = None,
            transport: Optional[Transport] = None,
            skip_errors: bool = True) -> List[WordOfTheDay]:
    """Fetch today's word for each (language, covering-source) pair.

    For each language, every provider that covers it (filtered by *sources* when
    given) is queried. A source that fails is skipped with a warning when
    *skip_errors* (the default). A source that is not available, such as one
    without its key, is skipped without a warning.

    Example::

        from pywod import dataset
        rows = dataset.collect(["en", "es", "fr"], sources=["transparent",
                                                            "merriam_webster"])
    """
    want = set(sources) if sources is not None else None
    out: List[WordOfTheDay] = []
    seen: set = set()
    for lang in langs:
        for src in sources_for(lang):
            if want is not None and src not in want:
                continue
            key: Tuple[str, str] = (src, lang)
            if key in seen:
                continue
            seen.add(key)
            try:
                wod = get_from(src, lang, transport=transport)
                if not (wod.word or "").strip():
                    raise RuntimeError(f"{src} gave no word for {lang!r}")
                out.append(wod)
            except Exception as exc:
                if not skip_errors:
                    raise
                error = exc
                try:
                    if not get_provider_class(src)(transport=transport).available():
                        continue
                except Exception as second:  # it cannot even be asked
                    error = second
                LOG.warning("no word of %s for %r: %s: %s",
                            src, lang, type(error).__name__, error)
    return out


def build_corpus(path: str, langs: Iterable[str], *,
                 sources: Optional[Iterable[str]] = None,
                 transport: Optional[Transport] = None) -> Dict[str, int]:
    """Collect today's words and append them to the corpus at *path*.

    Returns ``{"collected": n_fetched, "written": n_new}``.
    """
    words = collect(langs, sources=sources, transport=transport)
    written = export_jsonl(words, path, append=True)
    return {"collected": len(words), "written": written}
