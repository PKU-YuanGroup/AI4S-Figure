# -*- coding: utf-8 -*-
"""Self-contained case: multi-factor grouped bar chart (yuankong-plot skill).

Four genes x three treatments, no error bars and no significance letters.
All skill modules are reused instead of hand-written rcParams / colors:
- color_palette: register the three reference colors, then get_colors;
- journal_formats: rc params, figure size, 300 dpi RGB JPG export.
Data are embedded; the scripts/ directory is located relative to this file,
so the script runs unchanged after being moved into templates/.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# ---- embedded data (means read from the reference figure) ----
GENES = ["FAS", "SREBP-1c", "CPT-1a", "PPAR-a"]
TREATMENTS = ["ND", "AXOS", "HFD"]
MEANS = {
    "FAS":      [1.23, 2.33, 0.84],
    "SREBP-1c": [1.95, 1.26, 1.07],
    "CPT-1a":   [2.98, 1.86, 0.94],
    "PPAR-a":   [2.33, 2.63, 1.95],
}

# register the three bar fills and the dashed separator color
BAR_COLORS = ("#99D7F3", "#07AEE0", "#E6A9C2")
SEP_COLOR = "#7E4F62"
register_palette(Palette("multifactor-bar", BAR_COLORS,
                         "reference ND/AXOS/HFD fills", False))
register_palette(Palette("multifactor-sep", (SEP_COLOR,),
                         "between-group dashed line", False))
LINE_COLOR = "#404040"
register_palette(Palette("multifactor-line", (LINE_COLOR,),
                         "horizontal group line above gene name", False))

GROUP_GAP = 3.0
BAR_OFFSET = (-0.72, 0.0, 0.72)
BAR_WIDTH = 0.68


def make_figure():
    apply_rc_params("default")
    fig, ax = plt.subplots(figsize=get_figsize("default", "double"))
    fig.subplots_adjust(left=0.10, right=0.97, bottom=0.24, top=0.95)
    colors = get_colors("multifactor-bar", n=3)
    sep = get_colors("multifactor-sep", n=1)[0]
    line = get_colors("multifactor-line", n=1)[0]

    bar_x = {t: [] for t in TREATMENTS}
    first_bars = None
    for gi, gene in enumerate(GENES):
        center = gi * GROUP_GAP
        gene_bars = []
        for ti, t in enumerate(TREATMENTS):
            x = center + BAR_OFFSET[ti]
            bars = ax.bar(x, MEANS[gene][ti], width=BAR_WIDTH, color=colors[ti],
                          edgecolor="white", linewidth=0.8, zorder=2)
            gene_bars.append(bars[0])
            bar_x[t].append(x)
        if first_bars is None:
            first_bars = gene_bars

    # dashed red separators between genes
    for gi in range(1, len(GENES)):
        ax.axvline(gi * GROUP_GAP - GROUP_GAP / 2, color=sep,
                   linestyle="--", linewidth=1.4, zorder=1)

    ax.set_xlim(-1.5, (len(GENES) - 1) * GROUP_GAP + 1.5)
    ax.set_ylim(0, 3.5)
    ax.set_ylabel("Relative mRNA expression", fontweight="bold")

    # treatment labels under every bar (major), gene names as minor group headers
    all_x, all_lab = [], []
    for t in TREATMENTS:
        all_x.extend(bar_x[t])
        all_lab.extend([t] * len(bar_x[t]))
    ax.set_xticks(all_x, all_lab, rotation=45, ha="center", va="top",
                  rotation_mode="anchor")
    ax.tick_params(axis="x", pad=12)
    # horizontal group line spanning the three bars, then gene name close below
    half_span = abs(BAR_OFFSET[0]) + BAR_WIDTH / 2  # left edge -> right edge
    for gi, gene in enumerate(GENES):
        c = gi * GROUP_GAP
        ax.plot([c - half_span, c + half_span], [-0.165, -0.165], color=line,
                linewidth=1.6, transform=ax.get_xaxis_transform(),
                clip_on=False, zorder=3)
        ax.text(c, -0.205, gene, ha="center", va="top",
                fontweight="bold", transform=ax.get_xaxis_transform())

    ax.legend(first_bars, TREATMENTS, frameon=False, loc="upper right",
              bbox_to_anchor=(0.995, 0.995), borderaxespad=0.2, handlelength=1.4)
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",
                        default=str(Path(tempfile.gettempdir()) / "multifactor_bar"),
                        help="output path without extension (system temp by default)")
    args = parser.parse_args()

    # 契约门：基因×处理两个分类 + 非负相对表达。
    rows = []
    for gene in GENES:
        for ti, treatment in enumerate(TREATMENTS):
            rows.append({
                "Gene": gene,
                "Treatment": treatment,
                "Value": float(MEANS[gene][ti]),
            })
    result = validate_input(pd.DataFrame(rows), get_contract("multifactor_bar"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    print("exported:", path)


if __name__ == "__main__":
    main()
