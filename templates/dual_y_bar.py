# -*- coding: utf-8 -*-
"""Self-contained dual-Y grouped bar template (two series on twin axes).

Chart type
----------
A grouped bar chart with two metric series on a left and a right Y axis (twinx).
Each category has one bar per series with an error bar drawn from the standard
deviation (SD). The combined frameless legend sits inside the upper-right.

The only structural difference between uses is the NUMBER of X categories, so
one template covers both: select the X set (``n5`` = five categories,
``n7`` = seven categories) and the color/metric extension (``base``/``extend``).

How to plug in YOUR data (the only part you normally edit)
----------------------------------------------------------
Below, every series is defined by three fields: ``name`` (legend label),
``Y`` (the means, one per category) and ``SD`` (the standard deviations, one
per category). Replace the numbers in ``Y`` and ``SD`` with your own, keeping
one number per category and the same order as ``categories``. The error bars,
axes and legend then update automatically -- no plotting code needs changing.
If your category count differs, also edit ``categories`` and the axis config
(``ylabel`` / ``ylim`` / ``yticks``).

Data provenance
---------------
The current Y and SD values are digitized from a reference composite image and
are placeholders, not raw measurements. Replace them with measured data before
any quantitative analysis.

Usage
-----
    python dual_y_bar.py [n5|n7] [base|extend] [--output path_without_ext]
    python dual_y_bar.py                 # n5 base, exports to temp dir
    python dual_y_bar.py n7 base
    python dual_y_bar.py all             # render all four combinations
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
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "dual_y_bar"

# Color indices inside the registered four-color case palette.
CYAN, PURPLE, APRICOT, PINK = 0, 1, 2, 3

# Shared axis labels (bilingual, as in the reference figure).
MWD_YLABEL = "平均重量直径\nMean Weight Diameter(mm)"
GMD_YLABEL = "几何平均直径\nGeometric mean diameter(mm)"
MWSSA_YLABEL = ("平均重量比表面积\n"
                "Mean weight specific surface area(cm$^2$·g$^{-1}$)")
D_YLABEL = "分形维数\nFractal Dimension"

# ===========================================================================
# DATA + STYLE BLOCK
# Replace the Y / SD numbers to use your own data; leave the rest untouched.
# Each series: name (legend), Y (means), SD (standard deviations), color (index),
# ylabel, ylim, yticks.
# ===========================================================================
DATASETS = {
    "n5": {
        "categories": ["R1", "R3", "R10", "R20", "CK"],
        "xlabel": "恢复阶段\nRestoration stage",
        "base": {
            "left": dict(name="MWD",
                         Y=[2.5542, 2.4848, 2.8909, 2.3858, 2.7622],
                         SD=[0.0495, 0.0396, 0.0693, 0.0594, 0.0792],
                         color=CYAN, ylabel=MWD_YLABEL, ylim=(0, 3.50),
                         yticks=[0, 0.55, 1.10, 1.65, 2.20, 2.75, 3.30]),
            "right": dict(name="GMD",
                          Y=[1.4023, 1.2755, 1.7474, 1.2121, 1.6065],
                          SD=[0.0634, 0.0634, 0.0704, 0.0564, 0.0564],
                          color=PURPLE, ylabel=GMD_YLABEL, ylim=(0, 2.50),
                          yticks=[0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4]),
        },
        "extend": {
            "left": dict(name="MWSSA",
                         Y=[79.4986, 83.5352, 69.5622, 92.8505, 69.5622],
                         SD=[3.1051, 3.4156, 4.3472, 3.4156, 3.1051],
                         color=APRICOT, ylabel=MWSSA_YLABEL, ylim=(0, 110),
                         yticks=[0, 20, 40, 60, 80, 100]),
            "right": dict(name="D",
                          Y=[2.3959, 2.4161, 2.3485, 2.4424, 2.3626],
                          SD=[0.0071, 0.0071, 0.0081, 0.0071, 0.0081],
                          color=PINK, ylabel=D_YLABEL, ylim=(2.20, 2.56),
                          yticks=[2.20, 2.25, 2.30, 2.35, 2.40, 2.45,
                                  2.50, 2.55]),
        },
    },
    "n7": {
        "categories": ["0-4", "4-8", "8-12", "12-16", "16-20", "20-24",
                       "24-28"],
        "xlabel": "土壤深度\nSoil depth (cm)",
        "base": {
            "left": dict(name="MWSSA",
                         Y=[90.1848, 96.2857, 100.8178, 98.7261, 100.4692,
                            98.0288, 100.8178],
                         SD=[0.8716, 1.0459, 1.3945, 1.0459, 1.7431, 1.0459,
                             1.0459],
                         color=APRICOT, ylabel=MWSSA_YLABEL, ylim=(50, 112),
                         yticks=[50, 60, 70, 80, 90, 100, 110]),
            "right": dict(name="D",
                          Y=[2.4186, 2.4340, 2.4419, 2.4352, 2.4379, 2.4344,
                             2.4553],
                          SD=[0.0032, 0.0036, 0.0043, 0.0039, 0.0036, 0.0039,
                              0.0036],
                          color=PINK, ylabel=D_YLABEL, ylim=(2.34, 2.49),
                          yticks=[2.34, 2.36, 2.38, 2.40, 2.42, 2.44, 2.46,
                                  2.48]),
        },
        "extend": {
            "left": dict(name="MWD",
                         Y=[2.4512, 2.5088, 2.4813, 2.4672, 2.4685, 2.4781,
                            2.4416],
                         SD=[0.0058, 0.0070, 0.0051, 0.0051, 0.0064, 0.0058,
                             0.0064],
                         color=CYAN, ylabel=MWD_YLABEL, ylim=(2.30, 2.52),
                         yticks=[2.32, 2.36, 2.40, 2.44, 2.48, 2.52]),
            "right": dict(name="GMD",
                          Y=[1.2812, 1.2907, 1.2544, 1.2579, 1.2528, 1.2473,
                             1.1853],
                          SD=[0.0063, 0.0079, 0.0087, 0.0075, 0.0103, 0.0071,
                              0.0067],
                          color=PURPLE, ylabel=GMD_YLABEL, ylim=(1.16, 1.31),
                          yticks=[1.16, 1.18, 1.20, 1.22, 1.24, 1.26, 1.28,
                                  1.30]),
        },
    },
}


def build_table(categories, left, right):
    """Wide validation table: category + Y/SD for each of the two series."""
    return pd.DataFrame({
        "Category": categories,
        "LeftY": left["Y"],
        "LeftSD": left["SD"],
        "RightY": right["Y"],
        "RightSD": right["SD"],
    })


def validate(df, tag):
    """Register and enforce the case InputContract before rendering."""
    contract = InputContract(
        name=CASE_NAME + "_" + tag,
        n_numeric=4,
        n_categorical=1,
        allow_negative=False,
        require_finite=True,
        allow_missing=False,
        min_rows=len(df),
        table_shape="wide",
        notes="Means (Y) and standard deviations (SD); validate before rendering",
    )
    register_contract(contract)
    result = validate_input(df, contract)
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    return df


def make_figure(xset, scheme, colors):
    """Build one dual-Y grouped bar figure and return it for export."""
    group = DATASETS[xset]
    categories = group["categories"]
    left, right = group[scheme]["left"], group[scheme]["right"]
    validate(build_table(categories, left, right), f"{xset}_{scheme}")

    if not (len(left["Y"]) == len(left["SD"]) == len(categories) and
            len(right["Y"]) == len(right["SD"]) == len(categories)):
        raise ValueError("Y and SD must each have exactly one number per category")

    x = np.arange(len(categories))
    width = 0.38
    error_kw = {"elinewidth": 1.0, "ecolor": "#333333"}

    fig, ax = plt.subplots(figsize=(6.0, 4.6))
    ax.bar(x - width / 2, left["Y"], width=width,
           color=colors[left["color"]], yerr=left["SD"], capsize=3.5,
           error_kw=error_kw, label=left["name"])
    ax.set_ylabel(left["ylabel"])
    ax.set_ylim(*left["ylim"])
    ax.set_yticks(left["yticks"])
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_xlabel(group["xlabel"])

    ax2 = ax.twinx()
    ax2.bar(x + width / 2, right["Y"], width=width,
            color=colors[right["color"]], yerr=right["SD"], capsize=3.5,
            error_kw=error_kw, label=right["name"])
    ax2.set_ylabel(right["ylabel"])
    ax2.set_ylim(*right["ylim"])
    ax2.set_yticks(right["yticks"])

    # combined frameless legend inside the upper-right corner
    handles = ax.patches[:1] + ax2.patches[:1]
    names = [left["name"], right["name"]]
    ax.legend(handles, names, loc="upper right", frameon=False)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xset", nargs="?", default="n5",
                        choices=["n5", "n7", "all"])
    parser.add_argument("scheme", nargs="?", default="base",
                        choices=["base", "extend"])
    parser.add_argument("--output",
                        default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without .jpg")
    args = parser.parse_args()

    register_palette(Palette(
        CASE_NAME + "_colors",
        ("#CAF0F6", "#D8CCE7", "#FEE2CA", "#FECCCD"),
        "双Y柱状图案例配色", colorblind_safe=False))
    colors = get_colors(CASE_NAME + "_colors")
    apply_rc_params("default", extra={"font.size": 10, "axes.labelsize": 11,
                                      "xtick.labelsize": 10,
                                      "ytick.labelsize": 10,
                                      "legend.fontsize": 10})

    if args.xset == "all":
        jobs = [(xset, scheme) for xset in ("n5", "n7")
                for scheme in ("base", "extend")]
    else:
        jobs = [(args.xset, args.scheme)]

    for xset, scheme in jobs:
        fig = make_figure(xset, scheme, colors)
        stem = args.output if len(jobs) == 1 else \
            f"{args.output}_{xset}_{scheme}"
        path = export_figure(fig, "default", stem)[0]
        plt.close(fig)
        print(f"{xset} {scheme} | exported: {path}")


if __name__ == "__main__":
    main()
