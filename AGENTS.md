# AGENTS.md

pywod gets the word of the day of public sites.

| Path | Content |
| :--- | :--- |
| `pywod/aggregator.py` | Choice of the source |
| `pywod/providers/` | One module for each source |
| `pywod/transport.py` | The HTTP session |
| `pywod/dataset.py` | The JSONL file |
| `tests/fixtures/` | Saved replies |

Setup and tests:

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest
```

The default run leaves out the tests with the marker `live`, which call the sources.

Rules:

- Never edit `pywod/version.py`.
- Keep the request and the parser apart.
