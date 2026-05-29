"""Wordnik is key-gated: it is skipped by auto-selection without a key.

Set WORDNIK_API_KEY (a free key) to enable it, then call it explicitly.
"""
import os

import pywod


def main() -> None:
    if not os.environ.get("WORDNIK_API_KEY"):
        print("WORDNIK_API_KEY not set — wordnik is skipped by auto-selection.")
        print("word_of_the_day('en') will use Merriam-Webster instead:")
        print("  ", pywod.word_of_the_day("en").word)
        return

    w = pywod.get_from("wordnik", "en")
    print("wordnik:", w.word, "-", w.definition)
    print("etymology:", w.etymology)


if __name__ == "__main__":
    main()
