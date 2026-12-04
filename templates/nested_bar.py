# -*- coding: utf-8 -*-
"""Self-contained case: nested bar chart with error bars (yuankong-plot skill).

Three samples, each with three concentric bars of decreasing width for
532 nm / 800 nm / 1064 nm, plus SD error bars and significance letters
(a/b/c). All skill modules are reused instead of hand-written rcParams or
unregistered colors:
- color_palette: register the reference fills and error-bar colors, then
  get_colors with the exact number of categories;
- journal_formats: rc params, figure size, 300 dpi RGB JPG export.

Data are embedded (values read from the source xlsx); the scripts/ directory
is located relative to this file, so the script runs unchanged inside
templates/. Output goes to the system temp directory by default.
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
from matplotlib.ticker import MultipleLocator
import pandas as pd

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# ---- embedded data (means and SD read from the source xlsx) ----
SAMPLES = ["Sample A", "Sample B", "Sample C"]
WAVELENGTHS = ["532nm", "800nm", "1064nm"]
# rows = samples, columns = wavelengths in WAVELENGTHS order
MEANS = [
    [6.5, 2.2, 1.3],
    [4.7, 3.4, 2.3],
    [5.2, 3.5, 1.7],
]
SDS = [
    [0.2, 0.2, 0.2],
    [0.2, 0.2, 0.2],
    [0.2, 0.2, 0.2],
]
LETTERS = [
    ["a", "b", "c"],
    ["a", "b", "c"],
    ["a", "b", "c"],
]

# Concentric bars: the widest bar is drawn first, the narrowest on top.
BAR_WIDTHS = (0.70, 0.50, 0.30)

# Register the three fills and the error-bar colors (one shade lighter than
# the corresponding bar; the lightest bar reuses its own fill).
FILL_COLORS = ("#eadaf0", "#d9b7e3", "#bb91d7")
ERROR_COLORS = ("#eadaf0", "#eadaf0", "#d9b7e3")
register_palette(Palette("nested-bar-fill", FILL_COLORS,
                         "reference 532/800/1064 bar fills", False))
register_palette(Palette("nested-bar-error", ERROR_COLORS,
                         "one-shade-lighter error bars", False))


def make_figure():
    apply_rc_params("default")  # English Times New Roman, CJK fallback
    fig, ax = plt.subplots(figsize=get_figsize("default", "double"))

    fills = get_colors("nested-bar-fill", n=3)
    errors = get_colors("nested-bar-error", n=3)
    x = list(range(len(SAMPLES)))
    legend_handles = []

    # Wide -> narrow so each narrower bar overlays the wider one.
    for wi in range(3):
        means = [MEANS[si][wi] for si in range(len(SAMPLES))]
        sds = [SDS[si][wi] for si in range(len(SAMPLES))]
        bars = ax.bar(x, means, width=BAR_WIDTHS[wi], color=fills[wi],
                      edgecolor="none", zorder=2)
        legend_handles.append(bars[0])  # one representative bar per wavelength
        ax.errorbar(x, means, yerr=sds, fmt="none", ecolor=errors[wi],
                    capsize=4, capthick=1.2, elinewidth=1.2, zorder=3)
        for si in range(len(SAMPLES)):
            ax.text(x[si], means[si] + sds[si] + 0.09, LETTERS[si][wi],
                    ha="center", va="bottom", zorder=4)

    ax.set_xlim(-0.5, len(SAMPLES) - 0.5)
    ax.set_ylim(0, 8)
    ax.set_xticks(x, SAMPLES)
    ax.yaxis.set_major_locator(MultipleLocator(2))

    # Reference style: y ticks point inward, all four spines retained.
    ax.tick_params(axis="y", direction="in")
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)

    ax.set_xlabel("Wavelength (nm)")
    ax.set_ylabel("Beam Diameter (\u03bcm)")
    ax.legend(legend_handles, WAVELENGTHS, frameon=False, loc="upper right")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "nested_bar"),
        help="output path without extension (system temp by default)",
    )
    args = parser.parse_args()

    # 契约门：样本×波长两个分类 + 非负测量值。
    rows = []
    for si, sample in enumerate(SAMPLES):
        for wi, wavelength in enumerate(WAVELENGTHS):
            rows.append({
                "Sample": sample,
                "Wavelength": wavelength,
                "Value": float(MEANS[si][wi]),
            })
    result = validate_input(pd.DataFrame(rows), get_contract("nested_bar"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    print("exported:", path)


if __name__ == "__main__":
    main()
