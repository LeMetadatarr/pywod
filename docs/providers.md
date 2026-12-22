# Providers

Each provider wraps one Word-of-the-Day source. A provider declares its `id`,
the `languages` it covers, and whether it `needs_key`, and implements
`fetch(lang) -> WordOfTheDay`. Importing `pywod` registers all built-ins.

## merriam_webster: English

RSS2 feed `https://www.merriam-webster.com/wotd/feed/rss2`. The newest
`<item>` is today's word. `<title>` gives the headword, and the
`<description>` HTML carries the respelling (`\KOH-hort\`, captured as `ipa`),
the part of speech (in an `<em>`), and the definition. The provider trims
trailing usage examples and "See the entry" apparatus from the gloss.

Populates: `word`, `part_of_speech`, `ipa`, `definition`, `source_url`.

## wiktionary: English

The English Wiktionary WOTD page, read through the MediaWiki API
(`action=parse`, page `Wiktionary:Word of the day/<YYYY>/<Month D>`). The page
is a single `{{WOTD|word|pos|definition|…|comment=etymology}}` template. The
positional arguments give the word, POS, and definition, and the named
`comment` gives the etymology. `pywod._clean` cleans the wikitext: it keeps the
text of label, gloss, link, etymology and
[non-gloss](https://en.wiktionary.org/wiki/Template:non-gloss) templates and
drops the other templates.

Populates: `word`, `part_of_speech`, `definition`, `etymology`, `date`,
`source_url`.

## transparent: 100+ languages, the backbone

Per-language widget XML at `https://wotd.transparent.com/rss/<lang>-widget.xml`.
The document has `<word>` (foreign), `<wordtype>` (POS), `<translation>`
(English), `<fnphrase>` (foreign example), `<enphrase>` (its English
translation), and `<date>` (`MM-DD-YYYY`, normalized to ISO). This is a
language-learning source: `word` is the foreign word, and `translation` is its
meaning.

Populates: `word`, `part_of_speech`, `translation`, `example`, `definition`
(English phrase), `date`, `source_url`. Verified language codes are listed in
`pywod.providers.transparent.SLUGS`. Unknown codes pass through as-is.

## free_dictionary: English

RSS feed `https://www.thefreedictionary.com/_/WoD/rss.aspx`. The
`<description>` reads `Definition: (pos) gloss.<br/> Synonyms: …<br/> Usage:
example`, split into `part_of_speech`, `definition`, and `example`.
TheFreeDictionary also publishes the feed on language subdomains (`es.`,
`de.`, …), but every subdomain serves the *same* English word, so this
provider covers English only.

Populates: `word`, `part_of_speech`, `definition`, `example`, `source_url`.

## urban_dictionary: English slang

The homepage `https://www.urbandictionary.com/`. The featured word of the day
sits in a purchase form whose hidden inputs expose it directly:
`name="word"`, `name="meaning"`, `name="defid"`. The provider unwraps
cross-referenced terms wrapped in `[brackets]`.

Populates: `word`, `definition`, `example`, `source_url` (a
`define.php?defid=` link).

## wordnik: English, key-gated

JSON API `https://api.wordnik.com/v4/words.json/wordOfTheDay`, which requires
a free API key. The provider reads the key from `WORDNIK_API_KEY`, or accepts
it as `api_key=`. When the key is unset, the provider reports
`available() == False` and `word_of_the_day` auto-selection skips it. Calling
`get_from("wordnik", …)` without a key raises. The JSON carries `word`,
`definitions[]`, `examples[]`, `note` (etymology), and `publishDate`.

Populates: `word`, `part_of_speech`, `definition`, `example`, `etymology`,
`date`, `source_url`.

## Selection

`word_of_the_day(lang)` walks `sources_for(lang)` in preference order
(`merriam_webster`, `wiktionary`, `transparent`, `free_dictionary`,
`urban_dictionary`, `wordnik`). It skips unavailable providers and falls
through on failure. `available_languages()` is the union of every provider's
coverage.

---
[← API](api.md) · [Home](../README.md) · [Transport →](transport.md)
