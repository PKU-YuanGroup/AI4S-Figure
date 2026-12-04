# -*- coding: utf-8 -*-
"""Self-contained case: grouped mean bars with jittered individual points.

Chart type
----------
Grouped bar chart for three X categories (CL / AL5 / AL10) and four levels
(A1-A4). Bar height is the mean of the embedded replicate values; individual
observations are overlaid as jittered points. No significance annotation
(P values, brackets, asterisks) is drawn. All four axis spines are visible and
the legend sits inside the upper-right corner.

Built-in palettes (each level = fill color + edge color, light to dark)
----------------------------------------------------------------------
    blue       (default)
    purple     digitized from reference panel F
    terracotta digitized from reference panel G
    all        render every palette once

Data provenance
---------------
The embedded values approximate the reference image and are not raw
measurements; replace them with measured data before quantitative analysis.

Usage
-----
    python scatter_bar.py [palette] [--output path_without_extension]
    python scatter_bar.py              # default blue, exports to temp dir
    python scatter_bar.py purple
    python scatter_bar.py all --output out/scatter_bar
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.patches import Rectangle, Circle
from matplotlib.legend_handler import HandlerBase
from matplotlib.font_manager import FontProperties

# ---------- Global font and style ----------
rcParams["font.family"] = "Times New Roman"
rcParams["mathtext.fontset"] = "stix"
rcParams["axes.unicode_minus"] = False

# ---------- Palettes: (fill, edge) per level, light to dark ----------
PALETTES = {
    "blue": [
        ("#f4f9fc", "#c5d9ec"),
        ("#e3f0fa", "#94b8dd"),
        ("#c5d9f0", "#6f95c4"),
        ("#9aa7cc", "#454e7a"),
    ],
    "purple": [
        ("#f3e8f2", "#d6bddb"),
        ("#e4c7e1", "#c09cc9"),
        ("#cc9fc7", "#a370ab"),
        ("#af7aa9", "#835386"),
    ],
    "terracotta": [
        ("#fae5e3", "#e0bfb9"),
        ("#f1c2b9", "#d6978b"),
        ("#e39a8e", "#bf6c5f"),
        ("#cc766b", "#a65146"),
    ],
}

# ---------- Embedded replicate data (10-12 observations per level) ----------
data = {
    "CL": {
        "A1": [64, 79, 80, 82, 83, 85, 87, 89, 91, 94],
        "A2": [84, 103, 110, 116, 119, 121, 122, 124, 128, 134, 136, 139],
        "A3": [105, 108, 112, 114, 115, 116, 117, 121, 128, 136, 138],
        "A4": [68, 70, 72, 74, 78, 80, 84, 88, 90, 96],
    },
    "AL5": {
        "A1": [20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
        "A2": [35, 36, 38, 40, 42, 44, 46, 48, 49, 51, 53],
        "A3": [27, 28, 30, 31, 33, 35, 37, 39, 41, 43, 46],
        "A4": [16, 17, 19, 20, 21, 22, 23, 25, 26, 30],
    },
    "AL10": {
        "A1": [38, 40, 42, 44, 46, 48, 50, 52, 56, 62],
        "A2": [61, 63, 65, 67, 69, 71, 73, 75, 77, 83, 90, 103],
        "A3": [44, 55, 57, 59, 61, 63, 65, 67, 69, 78, 84],
        "A4": [39, 40, 42, 45, 47, 49, 50, 51, 53, 55],
    },
}

groups = ["A1", "A2", "A3", "A4"]
categories = list(data.keys())
CASE_NAME = "scatter_bar"


# Legend: square box with a centered hollow circle, aligned to the text.
class BoxCircleHandler(HandlerBase):
    def __init__(self, face, edge, **kwargs):
        super().__init__(**kwargs)
        self.face, self.edge = face, edge

    def create_artists(self, legend, orig_handle, xdescent, ydescent,
                       width, height, fontsize, trans):
        side = min(width, height)
        y_shift = -0.42 * fontsize  # align with the visual center of capitals
        x0 = xdescent
        y0 = ydescent + (height - side) / 2 + y_shift
        rect = Rectangle((x0, y0), side, side, facecolor=self.face,
                         edgecolor=self.edge, linewidth=1.4,
                         alpha=0.88, transform=trans)
        circ = Circle((x0 + side / 2, ydescent + height / 2 + y_shift),
                      side * 0.25, facecolor="white", edgecolor=self.edge,
                      linewidth=1.3, transform=trans)
        return [rect, circ]


def make_figure(colors):
    """Build the figure for one palette; return editable objects."""
    fig, ax = plt.subplots(figsize=(9.6, 7.2), dpi=300)
    rng = np.random.default_rng(20261202)
    x = np.arange(len(categories))
    bar_w = 0.19

    for gi, gname in enumerate(groups):
        face, edge = colors[gi]
        offsets, means = [], []
        for ci, cat in enumerate(categories):
            vals = np.asarray(data[cat][gname], dtype=float)
            center = x[ci] + (gi - 1.5) * bar_w
            offsets.append(center)
            means.append(vals.mean())
            jitter = rng.uniform(-0.07, 0.07, size=vals.size)
            ax.scatter(center + jitter, vals, s=65, facecolor=face,
                       edgecolor=edge, linewidth=1.25, alpha=0.9, zorder=3)
        ax.bar(offsets, means, width=bar_w, color=face, edgecolor=edge,
               linewidth=1.4, alpha=0.88, zorder=2)

    # Axes
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=15, fontweight="bold")
    ax.set_ylabel("Soil organic carbon (g/kg)", fontsize=15,
                  fontweight="bold")
    ax.set_ylim(0, 260)
    ax.set_yticks([0, 50, 100, 150, 200, 250])
    ax.tick_params(axis="y", labelsize=15)
    for lbl in ax.get_yticklabels():
        lbl.set_fontweight("bold")
    ax.set_xlim(-0.6, len(categories) - 0.4)

    # Full four-sided frame
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(1.4)
    ax.tick_params(axis="both", direction="out", width=1.2, length=6)
    ax.tick_params(axis="x", pad=9)

    # Legend inside the upper-right corner
    handles = [object() for _ in groups]
    handler_map = {h: BoxCircleHandler(face, edge)
                   for h, (face, edge) in zip(handles, colors)}
    legend_prop = FontProperties(family="Times New Roman",
                                 weight="bold", size=17.5)
    ax.legend(handles=handles, labels=groups, loc="upper right",
              handler_map=handler_map, prop=legend_prop,
              frameon=False, handlelength=1.18, handleheight=1.3,
              handletextpad=0.32, borderpad=0.6, labelspacing=0.55)

    fig.tight_layout()
    return fig, ax


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("palette", nargs="?", default="blue",
                        choices=list(PALETTES.keys()) + ["all"],
                        help="palette name; default blue")
    parser.add_argument("--output",
                        default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without extension")
    args = parser.parse_args()

    if args.palette == "all":
        jobs = list(PALETTES.keys())
    else:
        jobs = [args.palette]

    for name in jobs:
        out = args.output if len(jobs) == 1 else f"{args.output}_{name}"
        fig, _ = make_figure(PALETTES[name])
        path = f"{out}.png"
        fig.savefig(path, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print("Palette:", name, "| exported:", path)


if __name__ == "__main__":
    main()
