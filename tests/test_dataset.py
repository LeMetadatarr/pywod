import json

from pywod import WordOfTheDay
from pywod import dataset


def _wods():
    return [
        WordOfTheDay(word="cohort", language="en", source="merriam_webster",
                     date="2026-05-29", definition="a group"),
        WordOfTheDay(word="agua", language="es", source="transparent",
                     date="2026-05-29", translation="water"),
    ]


def test_to_row_has_id():
    row = dataset.to_row(_wods()[0])
    assert row["id"] == "merriam_webster:en:2026-05-29:cohort"
    assert row["word"] == "cohort"


def test_export_jsonl_writes_rows(tmp_path):
    out = tmp_path / "wod.jsonl"
    n = dataset.export_jsonl(_wods(), str(out))
    assert n == 2
    lines = out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    first = json.loads(lines[0])
    assert first["id"] == "merriam_webster:en:2026-05-29:cohort"


def test_export_jsonl_dedupes_on_append(tmp_path):
    out = tmp_path / "wod.jsonl"
    assert dataset.export_jsonl(_wods(), str(out)) == 2
    # re-exporting the same words appends nothing new
    assert dataset.export_jsonl(_wods(), str(out), append=True) == 0
    assert len(out.read_text(encoding="utf-8").strip().splitlines()) == 2


def test_export_jsonl_overwrite(tmp_path):
    out = tmp_path / "wod.jsonl"
    dataset.export_jsonl(_wods(), str(out))
    one = _wods()[:1]
    assert dataset.export_jsonl(one, str(out), append=False) == 1
    assert len(out.read_text(encoding="utf-8").strip().splitlines()) == 1
