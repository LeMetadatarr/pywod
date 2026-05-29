"""A non-English word of the day via the Transparent Language backbone."""
import pywod


def main() -> None:
    for lang in ("es", "fr", "pt", "de", "it"):
        w = pywod.word_of_the_day(lang)
        print(f"[{lang}] {w.word} ({w.part_of_speech}) = {w.translation}")
        print(f"      e.g. {w.example}")


if __name__ == "__main__":
    main()
