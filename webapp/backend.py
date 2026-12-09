# ======================================================================
# Dataiku standard-webapp Python backend
# Paste this into the webapp's "Python backend" editor panel.
#
# It reads a differential-expression dataset from the project flow and
# returns a CanvasXpress volcano-plot payload as JSON.
#
# The volcano shaping logic is duplicated inline from tools/transform.py so
# this panel is fully self-contained (Dataiku webapp panels cannot import
# sibling repo files unless you add them to the project libraries). If you DO
# add transform.py to the project's python-lib, delete the inline block below
# and `from transform import de_table_to_volcano` instead.
# ======================================================================

import json
import math

import numpy as np
import pandas as pd
import dataiku
from flask import request

# ------------------- webapp configuration -----------------------------
DATASET_NAME = "de_results"   # <-- change to your DE results dataset
GENE_COL = "gene"
LOGFC_COL = "logFC"
PVAL_COL = "pvalue"
AVGEXPR_COL = "AveExpr"       # optional; ignored if absent
DEFAULT_FC_THRESHOLD = 1.0    # log2 fold-change cutoff
DEFAULT_P_THRESHOLD = 0.05    # raw p-value cutoff
MAX_ROWS = 20000
# ----------------------------------------------------------------------


def _neg_log10(p):
    p = max(float(p), 1e-300)
    return round(-math.log10(p), 4)


def _classify(logfc, pval, fc_thr, p_thr):
    if pval <= p_thr and logfc >= fc_thr:
        return "Increased"
    if pval <= p_thr and logfc <= -fc_thr:
        return "Decreased"
    return "NoChange"


def _fc_magnitude(logfc):
    fc = 2.0 ** abs(float(logfc))
    return str(float(min(round(fc), 6)))


def de_table_to_volcano(df, fc_threshold, p_threshold):
    missing = [c for c in (GENE_COL, LOGFC_COL, PVAL_COL) if c not in df.columns]
    if missing:
        raise ValueError(
            "DE table is missing column(s): %s. Present: %s"
            % (", ".join(missing), ", ".join(map(str, df.columns)))
        )

    df = df.head(MAX_ROWS).copy()
    df[LOGFC_COL] = pd.to_numeric(df[LOGFC_COL], errors="coerce")
    df[PVAL_COL] = pd.to_numeric(df[PVAL_COL], errors="coerce")
    df = df.dropna(subset=[LOGFC_COL, PVAL_COL])

    if AVGEXPR_COL in df.columns:
        avg = pd.to_numeric(df[AVGEXPR_COL], errors="coerce").fillna(0.0)
    else:
        avg = pd.Series(np.zeros(len(df)), index=df.index)

    vars_ = df[GENE_COL].astype(str).tolist()
    neg_log_p = [_neg_log10(p) for p in df[PVAL_COL].tolist()]
    data_matrix = [
        [round(float(a), 4), round(float(lfc), 4), nlp]
        for a, lfc, nlp in zip(avg.tolist(), df[LOGFC_COL].tolist(), neg_log_p)
    ]
    group = [
        _classify(lfc, p, fc_threshold, p_threshold)
        for lfc, p in zip(df[LOGFC_COL].tolist(), df[PVAL_COL].tolist())
    ]
    fc = [_fc_magnitude(lfc) for lfc in df[LOGFC_COL].tolist()]

    p_line = _neg_log10(p_threshold)
    data = {
        "y": {"vars": vars_, "smps": ["AveExpr", "logFC", "-log-pVal"], "data": data_matrix},
        "z": {"FC": fc, "Group": group},
    }
    config = {
        "graphType": "Scatter2D",
        "title": "Volcano plot",
        "subtitle": "Differential expression: %d genes" % len(vars_),
        "xAxis": ["logFC"],
        "yAxis": ["-log-pVal"],
        "xAxisTitle": "log2 fold change",
        "yAxisTitle": "-log10 p-value",
        "colorBy": "Group",
        "colorKey": {"Group": {
            "Increased": "rgba(197,27,38,0.75)",
            "Decreased": "rgba(33,102,172,0.75)",
            "NoChange": "rgba(150,150,150,0.35)",
        }},
        "sizeBy": "FC",
        "sizes": [3, 6, 9, 12, 15],
        "backgroundType": "panel",
        "panelBackgroundColor": "rgb(245,245,245)",
        "xAxisGridMajorColor": "rgb(255,255,255)",
        "yAxisGridMajorColor": "rgb(255,255,255)",
        "legendBox": True,
        "legendBackgroundColor": "rgb(255,255,255)",
        "showDecorations": True,
        "decorations": {"line": [
            {"color": "rgba(120,120,120,0.8)", "width": 1, "x": fc_threshold},
            {"color": "rgba(120,120,120,0.8)", "width": 1, "x": -fc_threshold},
            {"color": "rgba(120,120,120,0.8)", "width": 1, "y": p_line},
        ]},
        "hoverTemplate": (
            "Gene: {vars}<br/>log2FC: {logFC}<br/>-log10 p: {-log-pVal}"
            "<br/>Regulation: {Group}<br/>Fold change: {FC}"
        ),
        "labelBy": "vars",
        "labelSelect": ["AND",
                        ["y", ">", max(2.0, p_line + 0.7)],
                        ["OR", ["x", "<", -fc_threshold], ["x", ">", fc_threshold]]],
        "labelSize": 11,
    }
    return {"data": data, "config": config, "nrows": len(vars_)}


@app.route("/chart-data")
def chart_data():
    try:
        fc_thr = float(request.args.get("fc", DEFAULT_FC_THRESHOLD))
        p_thr = float(request.args.get("p", DEFAULT_P_THRESHOLD))
        df = dataiku.Dataset(DATASET_NAME).get_dataframe()
        payload = de_table_to_volcano(df, fc_thr, p_thr)
        return app.response_class(json.dumps(payload), mimetype="application/json")
    except Exception as e:  # surface to the browser instead of a silent 500
        return app.response_class(
            json.dumps({"error": str(e)}), mimetype="application/json"
        )
