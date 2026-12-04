# -*- coding: utf-8 -*-
"""Self-contained case: vertical-gradient frequency histogram (yuankong-plot).

Reproduces a particle diameter distribution histogram with smooth vertical
gradient fill (pale yellow-green at bar base, sky blue at bar top). No fitted
curve is drawn. Each bar is rendered with ``AxesImage`` in the exact bin
rectangle because plain ``ax.bar`` cannot do gradient fill.

All skill modules are reused:
- journal_formats: apply_rc_params, get_figsize and export_figure
  (300 dpi RGB JPG, skill default);
- color_palette: gradient endpoints are registered first, then retrieved
  with get_colors - no unregistered hex values at plot time.

Data are pixel-calibrated from the reference figure, embedded, so the script
needs no external file and runs unchanged anywhere. Output defaults to temp.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

# This script lives in templates/; skill modules live in ../scripts/.
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.image import AxesImage
from matplotlib.ticker import MultipleLocator

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# ---- pixel-calibrated embedded data ----
# Equal 0.625 nm center spacing, 2nd bar near 12, 5th near 14
BIN_CENTERS = np.array([
    11.4, 12.025, 12.65, 13.275,
    13.9, 14.525, 15.15, 15.775
])
FREQUENCIES = np.array([0.06, 0.12, 0.15, 0.30, 0.18, 0.12, 0.06, 0.03])
BAR_WIDTH = 0.58
GRADIENT_STEPS = 256

# Gradient endpoints: (base color at y=0, top color at bar height)
GRADIENT_ENDS = ("#e6f7b0", "#5ac0f5")
register_palette(
    Palette(
        "hist-gradient",
        GRADIENT_ENDS,
        "Diameter histogram vertical gradient endpoints",
        False,
    )
)


def _gradient_bar(ax, x_center, height, cmap):
    """Render one vertical-gradient bar at given center and height."""
    image = AxesImage(
        ax,
        cmap=cmap,
        origin="lower",
        extent=(
            x_center - BAR_WIDTH / 2.0,
            x_center + BAR_WIDTH / 2.0,
            0.0,
            height,
        ),
    )
    image.set_array(np.linspace(0.0, 1.0, GRADIENT_STEPS).reshape(-1, 1))
    ax.add_image(image)
    return image


def make_figure():
    apply_rc_params("default")
    fig, ax = plt.subplots(
        figsize=get_figsize("default", "double"),
        layout="constrained",
    )

    endpoint_colors = get_colors("hist-gradient", n=2)
    hist_cmap = LinearSegmentedColormap.from_list("hist_gradient", endpoint_colors)

    for x, h in zip(BIN_CENTERS, FREQUENCIES):
        _gradient_bar(ax, x, h, hist_cmap)

    # Axis limits and ticks calibrated to reference
    ax.set_xlim(10.9, 16.4)
    ax.set_ylim(0.0, 0.32)
    ax.set_xticks([11, 12, 13, 14, 15, 16])
    ax.yaxis.set_major_locator(MultipleLocator(0.1))

    # Bold axis labels matching reference
    ax.set_xlabel("Diameter (nm)", fontweight="bold")
    ax.set_ylabel("Frequency (%)", fontweight="bold")

    # Keep all four spines, no grid
    for spine in ax.spines.values():
        spine.set_linewidth(1.0)
    ax.grid(False)

    return fig, ax


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "hist"),
        help="output path without extension (system temp by default)",
    )
    args = parser.parse_args()

    # 契约门：bin 中心与频率均为正，无分类列。
    check_df = pd.DataFrame({
        "BinCenter": BIN_CENTERS.astype(float),
        "Frequency": FREQUENCIES.astype(float),
    })
    result = validate_input(check_df, get_contract("hist"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig, _ax = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    print("exported:", path)


if __name__ == "__main__":
    main()
