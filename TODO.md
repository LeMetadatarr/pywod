# TODO — pywod

## Gaps

- [ ] No CI workflows — `.github/workflows/` is intentionally absent. Add the
  standard gh-automations reusable workflows (build-tests, coverage,
  license-check, release_workflow, publish_stable), referencing
  `OpenVoiceOS/gh-automations` at `@dev`.
- [ ] No lint/typecheck config — no ruff/mypy despite full type-hint usage.
- [ ] Repo is **private**. A Word-of-the-Day package for the OVOS ecosystem
  would normally be public; left private per policy — make public only on
  explicit go-ahead.

## Provider ideas

- [ ] Per-language Wiktionaries that run their own WOTD (e.g. some non-English
  wiktionaries) — extend the `wiktionary` provider beyond English.
- [ ] Expose Transparent's audio links (`<wordsound>`, `<phrasesound>`) on the
  model for TTS/pronunciation consumers.
- [ ] Additional no-key sources: Dictionary.com, Vocabulary.com, Le Robert (fr),
  Duden (de) word-of-the-day feeds where they exist.

## Code TODOs

None found.
