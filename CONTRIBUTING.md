# Contributing

Thanks for your interest in improving this project — a CanvasXpress volcano-plot
webapp for Dataiku. Contributions of all sizes are welcome.

## Ways to contribute

- Report a bug or request a feature via the
  [issue templates](.github/ISSUE_TEMPLATE/).
- Improve the docs (`README.md`, `docs/SETUP.md`).
- Fix or extend the webapp panels or the transform logic.

## Project layout

```
webapp/        the four Dataiku standard-webapp panels (HTML/CSS/JS/Python)
tools/         transform.py (canonical DE -> payload) + make_sample.py (fixtures)
examples/      sample DE table, standalone preview, preview PNG
docs/          setup and deployment notes
```

`tools/transform.py` is the **single source of truth** for the volcano shaping
logic. `webapp/backend.py` inlines that logic so it can be pasted directly into
a Dataiku webapp panel (panels can't import sibling files). **If you change the
chart shaping, update both** and keep them equivalent.

## Development

Requirements: Python 3.8+, `pandas`, `numpy`.

```bash
# regenerate example fixtures deterministically (seed 1)
python3 -I tools/make_sample.py

# sanity-check the backend panel parses
python3 -I -m py_compile webapp/backend.py
```

Before opening a PR, please verify:

1. `python3 -I tools/make_sample.py` runs clean and the resulting
   `examples/standalone.html` renders a volcano plot in a browser.
2. `webapp/backend.py` compiles and still mirrors `tools/transform.py`.
3. ES-compatibility: `webapp/script.js` targets the browser CanvasXpress loads
   in — keep it plain, widely-supported JavaScript.
4. No secrets, credentials, or private data are committed.

## Coding style

- Python: standard, readable, dependency-light (pandas + numpy only).
- Keep the webapp panels copy-paste-ready — self-contained, no build step.
- Match the surrounding style; keep changes focused.

## Pull requests

- Branch from `main`, keep the PR scoped to one change.
- Describe what changed and how you verified it.
- Link any related issue.

## License

By contributing, you agree that your contributions are licensed under the
project's [MIT License](LICENSE). The CanvasXpress engine itself is distributed
separately under its own terms; see https://www.canvasxpress.org/.
