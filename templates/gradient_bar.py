# -*- coding: utf-8 -*-
"""Self-contained case: vertical-gradient grouped bar chart (yuankong-plot).

Reproduces a grouped column plot of India / Pakistan GDP across four years. Every bar is filled with a smooth vertical gradient (deep color at
the base, pale color at the top), which plain ``ax.bar`` cannot do; each bar is
therefore rendered with ``AxesImage`` inside the exact bar rectangle.

All skill modules are reused instead of hand-written rcParams / colors:
- journal_formats: apply_rc_params (Times New Roman), get_figsize,
  and export_figure (300 dpi RGB JPG, the skill default);
- color_palette: the two gradient endpoint pairs are registered first,
  then retrieved with get_colors - no unregistered hex values at plot time.

Data are embedded (read from the reference worksheet), so the script needs no
external file and runs unchanged anywhere. The output defaults to the system
temp directory; no image is left inside templates/.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

# This script lives in templates/; the skill modules live in ../scripts/.
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.image import AxesImage
from matplotlib.legend_handler import HandlerBase
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# ---- embedded data (reference worksheet A(X)/B(Y)/C(Y)) ----
YEARS = ["2001", "2003", "2006", "2010"]
SERIES = ["India GDP", "Pakistan GDP"]
INDIA_GDP = [460, 558, 820, 1375]
PAKISTAN_GDP = [490, 544, 789, 1019]

# Gradient endpoint pairs (base color, top color), pixel-sampled from the
# reference figure. Registered as palettes before any color is used.
INDIA_ENDS = ("#B396C7", "#E3D8EA")
PAKISTAN_ENDS = ("#8FD7F4", "#C9EAF9")
register_palette(Palette("gradient-india", INDIA_ENDS,
                         "India GDP purple gradient endpoints", False))
register_palette(Palette("gradient-pakistan", PAKISTAN_ENDS,
                         "Pakistan GDP blue gradient endpoints", False))

# Bar geometry in data coordinates: group centers on integer x positions,
# the two bars touch each other and share one group width of ~0.646.
BAR_WIDTH = 31.0 / 96.0
BAR_OFFSET = BAR_WIDTH / 2.0
GRADIENT_STEPS = 256


class GradientHandler(HandlerBase):
    """Legend handler that draws a gradient swatch matching the bars."""

    def __init__(self, ax, cmap, **kwargs):
        super().__init__(**kwargs)
        self._ax = ax
        self._cmap = cmap

    def legend_artist(self, legend, orig_handle, fontsize, handlebox):
        x0 = handlebox.xdescent
        y0 = handlebox.ydescent
        width, height = handlebox.width, handlebox.height
        image = AxesImage(
            self._ax, cmap=self._cmap, origin="lower",
            extent=(x0, x0 + width, y0, y0 + height),
            transform=handlebox.get_transform(),
        )
        image.set_array(np.linspace(0.0, 1.0, GRADIENT_STEPS).reshape(-1, 1))
        handlebox.add_artist(image)
        return image


def _gradient_bar(ax, x_center, height, cmap):
    """Render one vertical-gradient bar at x_center with the given height."""
    image = AxesImage(
        ax, cmap=cmap, origin="lower",
        extent=(x_center - BAR_WIDTH / 2.0, x_center + BAR_WIDTH / 2.0,
                0.0, height),
    )
    image.set_array(np.linspace(0.0, 1.0, GRADIENT_STEPS).reshape(-1, 1))
    ax.add_image(image)
    return image


def make_figure():
    apply_rc_params("default")  # English Times New Roman, CJK fallback included
    fig, ax = plt.subplots(figsize=get_figsize("default", "double"))

    india_ends = get_colors("gradient-india", n=2)
    pakistan_ends = get_colors("gradient-pakistan", n=2)
    cmap_india = LinearSegmentedColormap.from_list("india", india_ends)
    cmap_pakistan = LinearSegmentedColormap.from_list("pakistan", pakistan_ends)

    x_positions = np.arange(len(YEARS))
    for i, x in enumerate(x_positions):
        _gradient_bar(ax, x - BAR_OFFSET, INDIA_GDP[i], cmap_india)
        _gradient_bar(ax, x + BAR_OFFSET, PAKISTAN_GDP[i], cmap_pakistan)

    # Axes: four spines, no grid / minor ticks, y range 0-1500 in steps of 200.
    ax.set_xlim(-0.5, len(YEARS) - 0.5)
    ax.set_ylim(0, 1500)
    ax.set_xticks(x_positions, YEARS)
    ax.yaxis.set_major_locator(MultipleLocator(200))
    for spine in ax.spines.values():
        spine.set_linewidth(1.0)

    ax.set_xlabel("Year")
    ax.set_ylabel("India GDP")

    handles = [
        Patch(facecolor=india_ends[0], label="India GDP"),
        Patch(facecolor=pakistan_ends[0], label="Pakistan GDP"),
    ]
    ax.legend(
        handles=handles,
        handler_map={
            handles[0]: GradientHandler(ax, cmap_india),
            handles[1]: GradientHandler(ax, cmap_pakistan),
        },
        loc="upper left", frameon=False,
        handlelength=1.6, borderpad=0.6,
    )
    return fig, ax


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "gradient_bar"),
        help="output path without extension (system temp by default)",
    )
    args = parser.parse_args()

    # 契约门：年份×国家两个分类 + 正值 GDP。
    rows = []
    for year, india, pakistan in zip(YEARS, INDIA_GDP, PAKISTAN_GDP):
        rows.append({"Year": year, "Country": SERIES[0], "GDP": float(india)})
        rows.append({"Year": year, "Country": SERIES[1], "GDP": float(pakistan)})
    result = validate_input(pd.DataFrame(rows), get_contract("gradient_bar"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig, _ax = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    print("exported:", path)


if __name__ == "__main__":
    main()
