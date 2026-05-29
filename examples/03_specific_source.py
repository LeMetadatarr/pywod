"""Address each provider explicitly with get_from."""
import pywod


def main() -> None:
    for source in ("merriam_webster", "wiktionary", "free_dictionary",
                   "urban_dictionary"):
        w = pywod.get_from(source, "en")
        print(f"== {source}")
        print(f"   {w.word}: {w.definition}")
        if w.etymology:
            print(f"   etymology: {w.etymology}")


if __name__ == "__main__":
    main()
