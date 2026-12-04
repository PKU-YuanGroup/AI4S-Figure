# -*- coding: utf-8 -*-
"""Self-contained broken-axis diverging bar chart (yuankong-plot).

Chart type
----------
A diverging column chart with a broken (two-segment) Y axis. The two series
grow from a shared zero line in opposite directions: TFB-Bth columns rise
above zero (low rotation energy barrier, upper segment 0-2.0 eV) while
Tp-Bth columns hang below zero (high rotation energy barrier, lower segment
0-2.8 eV). Each segment is independently scaled, so the figure is built from
two stacked axes sharing the X axis, with no gap at the zero line.

Every column is a "cylinder" fill with a symmetric horizontal gradient (deep
color at both edges, pale at the center), which plain ``ax.bar`` cannot do;
each bar is therefore rendered with an ``AxesImage`` inside the exact bar
rectangle. The same gradient is used for the legend swatches.

Data provenance
---------------
Values are read from the published figure (Nat. Commun. 2026, 17, 3272,
Fig. 5d). Six dihedral-angle positions (-60, -36, -12, 12, 36, 60 degrees)
each carry one column per series. The plotting table is validated before
rendering; no external file is needed.

Usage
-----
    python broken_bar.py [--output path_without_ext]
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from matplotlib.image import AxesImage
from matplotlib.colors import LinearSegmentedColormap

from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "broken_bar"

# ---------------------------------------------------------------------------
# Embedded data: dihedral angle (deg) and rotation energy (eV) per series.
# ---------------------------------------------------------------------------
ANGLES = [-60.0, -36.0, -12.0, 12.0, 36.0, 60.0]
TFB_BTH = [1.29, 0.77, 0.07, 0.08, 0.29, 0.78]   # upper, low barrier
TP_BTH = [1.84, 0.85, 0.23, 0.13, 1.25, 1.66]     # lower, high barrier

# Gradient endpoint pairs (edge color, center color), sampled from the
# reference figure; registered as palettes before any color is used.
BLUE_ENDS = ("#78BAFF", "#DEEEFF")
CYAN_ENDS = ("#70D1D1", "#C4ECEC")
register_palette(Palette("broken-blue", BLUE_ENDS,
                         "TFB-Bth cylinder gradient endpoints", False))
register_palette(Palette("broken-cyan", CYAN_ENDS,
                         "Tp-Bth cylinder gradient endpoints", False))

BAR_WIDTH = 12.0          # degrees, matches the reference column width
GRADIENT_STEPS = 256
ZERO_LINEWIDTH = 2.6
FRAME_LINEWIDTH = 1.1


def _cylinder_array():
    """Symmetric horizontal gradient: edge (0) -> center (1) -> edge (0)."""
    half = GRADIENT_STEPS // 2
    left = np.linspace(0.0, 1.0, half)
    right = np.linspace(1.0, 0.0, GRADIENT_STEPS - half)
    return np.concatenate([left, right]).reshape(1, -1)


def _cylinder_image(ax, x_center, height, cmap, width=BAR_WIDTH):
    """Render one horizontal-gradient column from y=0 to y=height."""
    image = AxesImage(
        ax, cmap=cmap, origin="lower",
        extent=(x_center - width / 2.0, x_center + width / 2.0, 0.0, height),
    )
    image.set_array(_cylinder_array())
    ax.add_image(image)
    return image


def build_table():
    """Long validation table: angle, series label, energy."""
    rows = []
    for x, value in zip(ANGLES, TFB_BTH):
        rows.append({"Angle": float(x), "Series": "TFB-Bth", "Energy": float(value)})
    for x, value in zip(ANGLES, TP_BTH):
        rows.append({"Angle": float(x), "Series": "Tp-Bth", "Energy": float(value)})
    return pd.DataFrame(rows)


def validate(df):
    """Register and enforce the case InputContract before rendering.

    The angle is the X coordinate but is forced to a categorical role so the
    uniqueness check covers the angle/series combination (each carries one
    column), not the series label alone.
    """
    contract = InputContract(
        name=CASE_NAME,
        n_numeric=1,
        n_categorical=2,
        n_temporal=0,
        allow_negative=True,
        require_finite=True,
        allow_missing=False,
        require_unique_combinations=True,
        min_rows=len(df),
        min_category_levels=2,
        table_shape="long",
        notes="Angle (categorical X, may be negative) + series category + "
              "positive energy; each angle/series combination must be unique",
    )
    register_contract(contract)
    result = validate_input(df, contract, categorical_names={"Angle"})
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    return df


def make_figure():
    blue_ends = get_colors("broken-blue", n=2)
    cyan_ends = get_colors("broken-cyan", n=2)
    cmap_blue = LinearSegmentedColormap.from_list("blue", blue_ends)
    cmap_cyan = LinearSegmentedColormap.from_list("cyan", cyan_ends)

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(7.0, 5.8), sharex=True,
        gridspec_kw={"height_ratios": [1.0, 1.0], "hspace": 0.0},
    )

    # columns
    for x, value in zip(ANGLES, TFB_BTH):
        _cylinder_image(ax_top, x, value, cmap_blue)
    for x, value in zip(ANGLES, TP_BTH):
        _cylinder_image(ax_bot, x, value, cmap_cyan)

    # upper segment: 0 at the shared line, rising to ~2.2
    ax_top.set_ylim(0.0, 2.19)
    ax_top.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0])
    # lower segment: inverted, 0 at the shared line, hanging to ~3.3
    ax_bot.set_ylim(3.305, 0.0)
    ax_bot.set_yticks([0.7, 1.4, 2.1, 2.8])

    # shared X axis
    ax_bot.set_xlim(-72.0, 72.0)
    ax_bot.set_xticks([-60, -40, -20, 20, 40, 60])
    ax_bot.set_xlabel(r"$\Delta$Dihedral angle (°)", fontsize=15)

    # value labels: above each upper column, below each lower column
    label_offset = 0.07
    for x, value in zip(ANGLES, TFB_BTH):
        ax_top.text(x, value + label_offset, f"{value:.2f}",
                    ha="center", va="bottom", fontsize=14, color="#111111")
    for x, value in zip(ANGLES, TP_BTH):
        ax_bot.text(x, value + label_offset, f"{value:.2f}",
                    ha="center", va="top", fontsize=14, color="#111111")

    # legend swatches (same cylinder gradient) and labels
    _cylinder_image(ax_top, 31.2, 0.29, cmap_blue, width=15.1)
    ax_top.text(40.5, 0.145, "TFB-Bth", ha="left", va="center", fontsize=14)
    _cylinder_image(ax_bot, 21.0, 0.45, cmap_cyan, width=15.2)
    ax_bot.text(30.5, 0.225, "Tp-Bth", ha="left", va="center", fontsize=14)

    # shared zero line: thick black where the two axes meet
    ax_top.spines["bottom"].set_linewidth(ZERO_LINEWIDTH)
    ax_bot.spines["top"].set_linewidth(ZERO_LINEWIDTH)
    for ax in (ax_top, ax_bot):
        for spine in ("left", "right"):
            ax.spines[spine].set_linewidth(FRAME_LINEWIDTH)
    ax_top.spines["top"].set_linewidth(FRAME_LINEWIDTH)
    ax_bot.spines["bottom"].set_linewidth(FRAME_LINEWIDTH)

    # hide tick marks at the shared line; keep upper frame clean
    ax_top.tick_params(axis="x", length=0)
    ax_bot.tick_params(axis="x", length=4)
    for ax in (ax_top, ax_bot):
        ax.tick_params(axis="y", length=4)

    # shared vertical Y label, centered across both segments
    fig.text(0.065, 0.5, r"$\Delta$E (ev)",
             ha="center", va="center", rotation=90, fontsize=15)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.97, bottom=0.11)
    return fig, (ax_top, ax_bot)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",
                        default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without .jpg")
    args = parser.parse_args()

    validate(build_table())
    apply_rc_params("default", extra={"font.size": 13,
                                     "xtick.labelsize": 13,
                                     "ytick.labelsize": 13})
    fig, _axes = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    print("exported:", path)


if __name__ == "__main__":
    main()
