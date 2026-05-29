"""Discover the registered providers and the languages they cover."""
import pywod
from pywod.providers import registry


def main() -> None:
    print("sources (preference order):", pywod.list_sources())
    print("available languages:", pywod.available_languages())
    print()
    for source in pywod.list_sources():
        cls = registry()[source]
        key = " (needs key)" if cls.needs_key else ""
        print(f"{source:18s} {len(cls.languages):>3} langs{key}")
    print()
    print("sources_for('es'):", pywod.sources_for("es"))
    print("sources_for('en'):", pywod.sources_for("en"))


if __name__ == "__main__":
    main()
