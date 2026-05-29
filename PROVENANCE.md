# Provenance

## Sources

`pywod` reads each source through its own public surface, no key (except
Wordnik):

| provider | endpoint | shape |
| --- | --- | --- |
| `merriam_webster` | `https://www.merriam-webster.com/wotd/feed/rss2` | RSS2; newest `<item>` |
| `wiktionary` | `https://en.wiktionary.org/w/api.php` (`action=parse&prop=wikitext`) | `{{WOTD|…}}` page wikitext |
| `transparent` | `https://wotd.transparent.com/rss/<lang>-widget.xml` | per-language widget XML |
| `free_dictionary` | `https://www.thefreedictionary.com/_/WoD/rss.aspx` | RSS; structured `<description>` |
| `urban_dictionary` | `https://www.urbandictionary.com/` | homepage; hidden form inputs |
| `wordnik` | `https://api.wordnik.com/v4/words.json/wordOfTheDay` | JSON (requires a free API key) |

All endpoints returned HTTP 200 on probe. No private endpoint and no scraping of
rendered article HTML beyond the Urban Dictionary homepage, where the featured
word is read from the page's own embedded hidden form fields.

## Licensing

Each source's text is owned by that source and carries its own terms —
Merriam-Webster, Wiktionary (CC BY-SA 4.0 / GFDL), Transparent Language,
TheFreeDictionary/Farlex, Urban Dictionary, and Wordnik. A corpus exported with
`pywod.dataset` is a derivative of those texts; attribute each source and
observe its license before redistributing. Every row carries `source` and
`source_url` for attribution. This client stores text only — no audio bytes (the
Transparent `<wordsound>` MP3 links are not retained).

## Coverage and limits

- `transparent` is the multilingual backbone (100+ languages); the verified
  language codes are in `providers.transparent.SLUGS`. It is a language-learning
  source: `word` is the foreign word, `translation` its English meaning,
  `example` the foreign-language sentence and `definition` the English sentence.
- `free_dictionary` covers English only: its language subdomains all serve the
  same English word of the day.
- `merriam_webster` definitions are trimmed at the usage-examples / "See the
  entry" apparatus; the captured `ipa` is Merriam-Webster's respelling
  (e.g. `KOH-hort`), not strict IPA.
- `wiktionary` definitions/etymology are cleaned from wikitext to plain text via
  `pywod._clean` (which defers to `pywiktionary` when installed).
- `urban_dictionary` cross-link `[brackets]` are unwrapped from the meaning.

## Reproducing

The offline fixtures under `tests/fixtures/` are verbatim captures of each
source's response (the Urban Dictionary fixture is reduced to the relevant
hidden-input block; the Wordnik fixture is a synthetic payload modelled on the
documented JSON schema, since no key is available in this environment). Refresh
a feed fixture by re-fetching its endpoint through `default_transport()`.

## Politeness

Each `Transport` reuses one session and sets a descriptive `User-Agent`.
`dataset.build_corpus` issues one request per (source, language). Keep bulk
collection to a daily cadence and prefer running it as a homelab job.
