"""Serialise a WordOfTheDay to a JSON-ready dict."""
import json

import pywod


def main() -> None:
    w = pywod.word_of_the_day("es")
    print(json.dumps(w.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
