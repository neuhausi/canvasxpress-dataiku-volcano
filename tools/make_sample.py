"""Generate example fixtures for the repo (run with: python3 tools/make_sample.py).

Produces, deterministically (seed 1):
  examples/de_results.csv     -- a synthetic differential-expression table
  examples/standalone.html    -- a no-Dataiku preview of the volcano plot

The standalone page inlines the computed payload so a reviewer can just open
it in a browser (no backend, no build step) to see exactly what the Dataiku
webapp renders.
"""

import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys
sys.path.insert(0, HERE)
from transform import de_table_to_volcano  # noqa: E402


def make_de_table(n=800, seed=1):
    rng = np.random.default_rng(seed)
    logfc = rng.normal(0.0, 0.8, n)
    # Inject a set of genuinely regulated genes.
    idx = rng.choice(n, size=90, replace=False)
    logfc[idx] += rng.normal(0.0, 2.2, size=idx.size)
    # p-values smaller where |logFC| is larger, plus noise.
    base = rng.uniform(0, 1, n)
    pval = np.clip(base * np.exp(-np.abs(logfc)) + rng.uniform(0, 0.05, n), 1e-12, 1.0)
    avg = rng.normal(6.0, 2.0, n)
    return pd.DataFrame({
        "gene": ["Gene%d" % (i + 1) for i in range(n)],
        "AveExpr": np.round(avg, 3),
        "logFC": np.round(logfc, 3),
        "pvalue": pval,
    })


def build_standalone(payload, out_path):
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>CanvasXpress volcano — standalone preview</title>
<link rel="stylesheet" href="https://www.canvasxpress.org/dist/canvasXpress.css"/>
<script src="https://www.canvasxpress.org/dist/canvasXpress.min.js"></script>
<style>
  body { font-family: system-ui, sans-serif; margin: 24px; }
  p    { color: #555; max-width: 720px; }
  #cx  { width: 100%; max-width: 960px; height: auto; }
</style>
</head>
<body>
<h2>CanvasXpress volcano plot — standalone preview</h2>
<p>This is the exact payload the Dataiku webapp backend produces, inlined so it
renders with no backend. Right-click the chart for the context menu; Save
embeds the full data + config in the PNG (drag it back onto any CanvasXpress
canvas to reopen it live).</p>
<canvas id="cx" width="900" height="560" aria-label="Volcano plot"></canvas>
<script>
  var PAYLOAD = __PAYLOAD__;
  new CanvasXpress('cx', PAYLOAD.data, PAYLOAD.config);
</script>
</body>
</html>
""".replace("__PAYLOAD__", json.dumps(payload))
    with open(out_path, "w") as fh:
        fh.write(html)


def main():
    ex_dir = os.path.join(ROOT, "examples")
    os.makedirs(ex_dir, exist_ok=True)

    df = make_de_table()
    df.to_csv(os.path.join(ex_dir, "de_results.csv"), index=False)

    payload = de_table_to_volcano(df)
    build_standalone(payload, os.path.join(ex_dir, "standalone.html"))

    n = payload["nrows"]
    groups = {}
    for g in payload["data"]["z"]["Group"]:
        groups[g] = groups.get(g, 0) + 1
    print("Wrote examples/de_results.csv (%d genes)" % n)
    print("Wrote examples/standalone.html")
    print("Group counts:", groups)


if __name__ == "__main__":
    main()
