# CanvasXpress volcano plot — Dataiku standard webapp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CanvasXpress](https://img.shields.io/badge/powered%20by-CanvasXpress-0a7cff.svg)](https://www.canvasxpress.org/)
[![Platform: Dataiku](https://img.shields.io/badge/platform-Dataiku-1b2a4a.svg)](https://www.dataiku.com/)

A drop-in [Dataiku](https://www.dataiku.com/) standard webapp that renders an
interactive, publication-ready **volcano plot** from a differential-expression
dataset in your project flow, powered by the
[CanvasXpress](https://www.canvasxpress.org/) JavaScript engine.

It reads a DE results table (gene / log2 fold change / p-value), computes
`-log10(p)` and up/down/no-change classification in a small Python backend, and
renders a fully interactive chart — zoom, hover, context menu, and a **Save**
that embeds the complete data + config in the PNG so the figure is
reproducible outside the platform.

## Screenshot

![Volcano plot rendered by the CanvasXpress engine: down-regulated genes in blue
and up-regulated genes in red, sized by fold change, with dashed log2FC and
p-value threshold guides and the most significant genes labelled](examples/preview.png)

*A native CanvasXpress render ([`examples/preview.png`](examples/preview.png)) of
the included 800-gene sample. Down-regulated genes are blue, up-regulated red,
no-change grey; point size encodes fold-change magnitude and the dashed guides
mark the ±log2FC and p-value cutoffs.*

> No DE table handy? Open [`examples/standalone.html`](examples/standalone.html)
> in any browser — it inlines a synthetic 800-gene payload and renders the exact
> chart the webapp produces, with no backend and no build step.

## What's in here

```
webapp/
  html.html      # paste into the webapp "HTML" panel
  style.css      # paste into the webapp "CSS" panel
  script.js      # paste into the webapp "JavaScript" panel
  backend.py     # paste into the webapp "Python backend" panel (self-contained)
tools/
  transform.py   # canonical DE-table -> CanvasXpress payload (reused by tests/fixtures)
  make_sample.py # regenerates examples/ deterministically (seed 1)
examples/
  de_results.csv # synthetic DE table (create a dataset from this to try it)
  standalone.html# no-Dataiku preview of the rendered chart
docs/
  SETUP.md       # step-by-step install in Dataiku + reproducibility notes
```

## Quick start in Dataiku

1. Load `examples/de_results.csv` as a dataset named **`de_results`** (or point
   `DATASET_NAME` in `webapp/backend.py` at your own DE table).
2. **Webapps → + New Webapp → Standard (HTML/JS)**, enable the **Python backend**.
3. Paste the four `webapp/*` panels into their matching editor tabs.
4. Save and run. Adjust the log2FC / p-value cutoffs in the toolbar.
5. Add the webapp to a dashboard as a tile to share it.

Full instructions, column mapping, version pinning, and self-hosting the engine
behind a firewall are in [`docs/SETUP.md`](docs/SETUP.md).

## Expected input

| column    | meaning                        | required |
|-----------|--------------------------------|----------|
| `gene`    | gene / feature identifier      | yes      |
| `logFC`   | log2 fold change               | yes      |
| `pvalue`  | raw p-value (not -log10)       | yes      |
| `AveExpr` | average expression (tooltip)   | optional |

Column names are configurable at the top of `webapp/backend.py`.

## How the chart is built

The plot is a CanvasXpress `Scatter2D` styled as a volcano — the engine's
proven publication recipe:

- `xAxis: ["logFC"]`, `yAxis: ["-log-pVal"]`
- `colorBy: "Group"` (Increased / Decreased / NoChange) with a fixed color key
- `sizeBy: "FC"` (fold-change magnitude)
- dashed `decorations.line` guides at ±log2FC and the p-value cutoff
- the most significant genes auto-labelled via `labelSelect`

See `tools/transform.py` for the single source of truth.

## Licenses

- The glue code in this repo (webapp panels + tools) is **MIT** — see
  [`LICENSE`](LICENSE).
- The **CanvasXpress** engine loaded at runtime is distributed by its authors
  under its own Community/Attribution terms — see https://www.canvasxpress.org/.
  This repo does not vendor the engine; it loads it from the official site (or a
  copy you self-host).

Not affiliated with or endorsed by Dataiku. "Dataiku" is a trademark of its owner.
