"""Today's English word of the day, auto-selecting a provider."""
import pywod


def main() -> None:
    w = pywod.word_of_the_day("en")
    print("word:", w.word)
    print("source:", w.source)
    print("part of speech:", w.part_of_speech)
    print("pronunciation:", w.ipa)
    print("definition:", w.definition)
    print("url:", w.source_url)


if __name__ == "__main__":
    main()
