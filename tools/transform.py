"""Canonical DE-table -> CanvasXpress volcano payload transform.

This is the single source of truth for the volcano shaping logic. It is kept
dependency-light (only pandas + numpy) so it can be reused by:
  * webapp/backend.py (the Dataiku standard-webapp Python backend)
  * tools/make_sample.py (generates examples/ fixtures + standalone preview)

The output matches the proven CanvasXpress "Publication-ready volcano" recipe:
  data.y.vars  -> gene names
  data.y.smps  -> ["AveExpr", "logFC", "-log-pVal"]
  data.y.data  -> per-gene numeric matrix
  data.z.FC    -> fold-change magnitude (string, drives sizeBy)
  data.z.Group -> Increased / Decreased / NoChange (drives colorBy)
"""

from __future__ import annotations

import math
from typing import Optional

import numpy as np
import pandas as pd


def _neg_log10(p: float) -> float:
    # Guard against p == 0 so -log10 stays finite.
    p = max(float(p), 1e-300)
    return round(-math.log10(p), 4)


def classify(logfc: float, pval: float, fc_thr: float, p_thr: float) -> str:
    """Return the regulation group for one gene."""
    if pval <= p_thr and logfc >= fc_thr:
        return "Increased"
    if pval <= p_thr and logfc <= -fc_thr:
        return "Decreased"
    return "NoChange"


def fc_magnitude(logfc: float) -> str:
    """Linear fold change magnitude (>= 1), bucketed as a string for sizeBy."""
    fc = 2.0 ** abs(float(logfc))
    return str(float(min(round(fc), 6)))  # cap so sizes stay sensible


def de_table_to_volcano(
    df: pd.DataFrame,
    gene_col: str = "gene",
    logfc_col: str = "logFC",
    pval_col: str = "pvalue",
    avgexpr_col: Optional[str] = "AveExpr",
    fc_threshold: float = 1.0,       # log2 fold-change cutoff
    p_threshold: float = 0.05,       # raw p-value cutoff
    max_rows: int = 20000,
) -> dict:
    """Convert a differential-expression table to a CanvasXpress payload.

    Required columns: gene, logFC, pvalue. AveExpr is optional (filled from
    the row mean position if absent). Returns {"data": ..., "config": ...}.
    """
    missing = [c for c in (gene_col, logfc_col, pval_col) if c not in df.columns]
    if missing:
        raise ValueError(
            "DE table is missing required column(s): %s. Present: %s"
            % (", ".join(missing), ", ".join(map(str, df.columns)))
        )

    df = df.head(max_rows).copy()
    df[logfc_col] = pd.to_numeric(df[logfc_col], errors="coerce")
    df[pval_col] = pd.to_numeric(df[pval_col], errors="coerce")
    df = df.dropna(subset=[logfc_col, pval_col])

    if avgexpr_col and avgexpr_col in df.columns:
        avg = pd.to_numeric(df[avgexpr_col], errors="coerce").fillna(0.0)
    else:
        avg = pd.Series(np.zeros(len(df)), index=df.index)

    vars_ = df[gene_col].astype(str).tolist()
    neg_log_p = [_neg_log10(p) for p in df[pval_col].tolist()]

    data_matrix = [
        [round(float(a), 4), round(float(lfc), 4), nlp]
        for a, lfc, nlp in zip(avg.tolist(), df[logfc_col].tolist(), neg_log_p)
    ]

    group = [
        classify(lfc, p, fc_threshold, p_threshold)
        for lfc, p in zip(df[logfc_col].tolist(), df[pval_col].tolist())
    ]
    fc = [fc_magnitude(lfc) for lfc in df[logfc_col].tolist()]

    data = {
        "y": {
            "vars": vars_,
            "smps": ["AveExpr", "logFC", "-log-pVal"],
            "data": data_matrix,
        },
        "z": {"FC": fc, "Group": group},
    }

    p_line = round(_neg_log10(p_threshold), 4)
    config = {
        "graphType": "Scatter2D",
        "title": "Volcano plot",
        "subtitle": "Differential expression: %d genes" % len(vars_),
        "xAxis": ["logFC"],
        "yAxis": ["-log-pVal"],
        "xAxisTitle": "log2 fold change",
        "yAxisTitle": "-log10 p-value",
        "colorBy": "Group",
        "colorKey": {
            "Group": {
                "Increased": "rgba(197,27,38,0.75)",
                "Decreased": "rgba(33,102,172,0.75)",
                "NoChange": "rgba(150,150,150,0.35)",
            }
        },
        "sizeBy": "FC",
        "sizes": [3, 6, 9, 12, 15],
        "backgroundType": "panel",
        "panelBackgroundColor": "rgb(245,245,245)",
        "xAxisGridMajorColor": "rgb(255,255,255)",
        "yAxisGridMajorColor": "rgb(255,255,255)",
        "legendBox": True,
        "legendBackgroundColor": "rgb(255,255,255)",
        "showDecorations": True,
        "decorations": {
            "line": [
                {"color": "rgba(120,120,120,0.8)", "width": 1, "x": fc_threshold},
                {"color": "rgba(120,120,120,0.8)", "width": 1, "x": -fc_threshold},
                {"color": "rgba(120,120,120,0.8)", "width": 1, "y": p_line},
            ]
        },
        "hoverTemplate": (
            "Gene: {vars}<br/>log2FC: {logFC}<br/>-log10 p: {-log-pVal}"
            "<br/>Regulation: {Group}<br/>Fold change: {FC}"
        ),
        "labelBy": "vars",
        "labelSelect": [
            "AND",
            ["y", ">", max(2.0, p_line + 0.7)],
            ["OR", ["x", "<", -fc_threshold], ["x", ">", fc_threshold]],
        ],
        "labelSize": 11,
    }

    return {"data": data, "config": config, "nrows": len(vars_)}
