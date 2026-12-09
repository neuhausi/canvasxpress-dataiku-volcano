# Setup & deployment

## 1. Create the input dataset

Either upload `examples/de_results.csv` and name the dataset **`de_results`**,
or point the webapp at your own differential-expression results by editing the
config block at the top of `webapp/backend.py`:

```python
DATASET_NAME = "de_results"   # your DE results dataset
GENE_COL     = "gene"
LOGFC_COL    = "logFC"
PVAL_COL     = "pvalue"
AVGEXPR_COL  = "AveExpr"      # optional; ignored if the column is absent
```

The table needs one row per gene/feature with a log2 fold change and a **raw**
p-value (the backend computes `-log10(p)` itself).

## 2. Create the webapp

1. In your project: **Webapps → + New Webapp → Standard (HTML / JS)**.
2. Enable the **Python backend** for the webapp.
3. Copy each file into the matching editor panel:
   - `webapp/html.html`  → **HTML**
   - `webapp/style.css`  → **CSS**
   - `webapp/script.js`  → **JavaScript**
   - `webapp/backend.py` → **Python backend**
4. **Save**, then start the backend. The chart renders on load; the toolbar
   inputs re-query the backend with new log2FC / p-value cutoffs.

The backend exposes one route, `GET /chart-data?fc=<log2fc>&p=<pvalue>`, and
returns `{ data, config, nrows }` (or `{ error }` on failure, surfaced in the
toolbar status text).

## 3. Put it on a dashboard

Open a dashboard → add a tile → **Webapp** → select this webapp. The tile is
fully interactive (zoom, hover, context menu, Save).

## Pinning the engine version (recommended)

`webapp/html.html` loads the engine from the public CDN:

```html
<link rel="stylesheet" href="https://www.canvasxpress.org/dist/canvasXpress.css"/>
<script src="https://www.canvasxpress.org/dist/canvasXpress.min.js"></script>
```

For reproducible rendering across redeploys, pin a specific version instead of
the rolling `dist/` path — check https://www.canvasxpress.org/ (or cdnjs:
`https://cdnjs.cloudflare.com/ajax/libs/canvasXpress/<version>/canvasXpress.min.js`)
for the exact current URL, and update both the `.css` and `.min.js` lines.

## Self-hosting the engine (air-gapped / firewalled)

If the Dataiku instance can't reach an external CDN:

1. Download `canvasXpress.min.js` and `canvasXpress.css`.
2. Upload both to the webapp's **static files** (or a project managed folder).
3. Replace the two CDN URLs in `webapp/html.html` with the served paths
   (e.g. the managed-folder URL, or a `/local/static/...` path).

## Reproducibility

Every CanvasXpress chart's **Save** (context menu → Save) writes a PNG with the
full data + config embedded in the file. Dragging that PNG back onto any
CanvasXpress canvas reopens the figure live — so a volcano plot exported from a
Dataiku dashboard can be reconstructed exactly later, independent of the
platform.

## Regenerating the examples

```bash
python3 -I tools/make_sample.py
```

Deterministic (seed 1): rewrites `examples/de_results.csv` and
`examples/standalone.html`.

## Things to confirm for your Dataiku version

The webapp uses the standard Dataiku standard-webapp conventions:
`getWebAppBackendUrl(...)` (JS), the Flask-style `@app.route` on an injected
`app` (Python backend), and `dataiku.Dataset(name).get_dataframe()`. Exact names
can differ by Dataiku version/edition — confirm against your platform's webapp
documentation if a panel errors on first run.
