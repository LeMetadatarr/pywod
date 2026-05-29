"""Collect today's words across languages and append to a JSONL corpus."""
from pywod import dataset


def main() -> None:
    summary = dataset.build_corpus(
        "wod.jsonl",
        ["en", "es", "fr", "pt", "de", "it"],
        sources=["merriam_webster", "transparent"],
    )
    print("collected:", summary["collected"], "written:", summary["written"])
    print("corpus -> wod.jsonl")


if __name__ == "__main__":
    main()
