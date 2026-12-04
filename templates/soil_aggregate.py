"""Self-contained 2x2 dual-axis grouped bar case: soil aggregate stability.

Data provenance: values digitized from the reference composite image; they are
approximate pixel-derived readings, not raw measurements. Replace the embedded
tables with measured data before any quantitative analysis. Each plotting table
is validated against an InputContract before rendering; no external file is
needed. Error bars are symmetric two-sided (caps on both ends); the mean is the
midpoint between the two caps.

Usage: python soil_aggregate.py [--output output_stem]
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

CASE_NAME = "soil_aggregate"

# ---------------------------------------------------------------------------
# Digitized data: each tuple = (mean, symmetric error = half the cap span)
# ---------------------------------------------------------------------------
STAGE_LABELS = ["R1", "R3", "R10", "R20", "CK"]
DEPTH_LABELS = ["0-4", "4-8", "8-12", "12-16", "16-20", "20-24", "24-28"]

# panel (a): restoration stage, MWD (cyan) and GMD (purple)
A_MWD = [(2.5542, 0.0495), (2.4848, 0.0396), (2.8909, 0.0693),
         (2.3858, 0.0594), (2.7622, 0.0792)]
A_GMD = [(1.4023, 0.0634), (1.2755, 0.0634), (1.7474, 0.0704),
         (1.2121, 0.0564), (1.6065, 0.0564)]

# panel (b): restoration stage, MWSSA (apricot) and D (pink)
B_MWSSA = [(79.4986, 3.1051), (83.5352, 3.4156), (69.5622, 4.3472),
           (92.8505, 3.4156), (69.5622, 3.1051)]
B_D = [(2.3959, 0.0071), (2.4161, 0.0071), (2.3485, 0.0081),
       (2.4424, 0.0071), (2.3626, 0.0081)]

# panel (c): soil depth, MWD and GMD
C_MWD = [(2.4512, 0.0058), (2.5088, 0.0070), (2.4813, 0.0051),
         (2.4672, 0.0051), (2.4685, 0.0064), (2.4781, 0.0058),
         (2.4416, 0.0064)]
C_GMD = [(1.2812, 0.0063), (1.2907, 0.0079), (1.2544, 0.0087),
         (1.2579, 0.0075), (1.2528, 0.0103), (1.2473, 0.0071),
         (1.1853, 0.0067)]

# panel (d): soil depth, MWSSA and D
D_MWSSA = [(90.1848, 0.8716), (96.2857, 1.0459), (100.8178, 1.3945),
           (98.7261, 1.0459), (100.4692, 1.7431), (98.0288, 1.0459),
           (100.8178, 1.0459)]
D_D = [(2.4186, 0.0032), (2.4340, 0.0036), (2.4419, 0.0043),
       (2.4352, 0.0039), (2.4379, 0.0036), (2.4344, 0.0039),
       (2.4553, 0.0036)]


def build_table(labels, left, right) -> pd.DataFrame:
    """Wide plotting table: category + four numeric columns (mean/err per series)."""
    return pd.DataFrame({
        "Category": labels,
        "LeftMean": [v[0] for v in left],
        "LeftErr": [v[1] for v in left],
        "RightMean": [v[0] for v in right],
        "RightErr": [v[1] for v in right],
    })


def validate(df: pd.DataFrame, suffix: str) -> pd.DataFrame:
    contract = InputContract(
        name=CASE_NAME + suffix,
        n_numeric=4,
        n_categorical=1,
        allow_negative=False,
        require_finite=True,
        allow_missing=False,
        min_rows=len(df),
        table_shape="wide",
        notes="Digitized means and symmetric errors; validate before rendering",
    )
    register_contract(contract)
    result = validate_input(df, contract)
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    return df


def draw_panel(ax, df, left_name, right_name, left_cfg, right_cfg,
               xlabel, panel_tag):
    """Render one dual-axis grouped bar panel; return the twin axes."""
    n = len(df)
    x = np.arange(n)
    width = 0.38
    lc, rc = left_cfg["color"], right_cfg["color"]

    ax.bar(x - width / 2, df["LeftMean"], width=width, color=lc,
           yerr=df["LeftErr"], capsize=3.5,
           error_kw={"elinewidth": 1.0, "ecolor": "#333333"}, label=left_name)
    ax.set_ylabel(left_cfg["ylabel"])
    ax.set_ylim(*left_cfg["ylim"])
    ax.set_yticks(left_cfg["yticks"])
    ax.set_xticks(x)
    ax.set_xticklabels(df["Category"])
    ax.set_xlabel(xlabel)

    ax2 = ax.twinx()
    ax2.bar(x + width / 2, df["RightMean"], width=width, color=rc,
            yerr=df["RightErr"], capsize=3.5,
            error_kw={"elinewidth": 1.0, "ecolor": "#333333"}, label=right_name)
    ax2.set_ylabel(right_cfg["ylabel"])
    ax2.set_ylim(*right_cfg["ylim"])
    ax2.set_yticks(right_cfg["yticks"])

    # combined legend inside the upper-right, no frame (matches the reference)
    handles = ax.patches[:1] + ax2.patches[:1]
    labels = [left_name, right_name]
    ax.legend(handles, labels, loc="upper right", frameon=False)
    ax.text(0.5, -0.34, panel_tag, transform=ax.transAxes, ha="center",
            va="top", fontweight="bold")
    return ax2


def make_figure():
    register_palette(Palette(
        CASE_NAME + "_colors",
        ("#CAF0F6", "#D8CCE7", "#FEE2CA", "#FECCCD"),
        "土壤团聚体案例配色", colorblind_safe=False))
    colors = get_colors(CASE_NAME + "_colors")
    cyan, purple, apricot, pink = colors

    apply_rc_params("default", extra={"font.size": 10, "axes.labelsize": 11,
                                     "xtick.labelsize": 10, "ytick.labelsize": 10,
                                     "legend.fontsize": 10})

    df_a = validate(build_table(STAGE_LABELS, A_MWD, A_GMD), "_a")
    df_b = validate(build_table(STAGE_LABELS, B_MWSSA, B_D), "_b")
    df_c = validate(build_table(DEPTH_LABELS, C_MWD, C_GMD), "_c")
    df_d = validate(build_table(DEPTH_LABELS, D_MWSSA, D_D), "_d")

    fig, axes = plt.subplots(2, 2, figsize=(11, 8.2))

    stage_x = "恢复阶段\nRestoration stage"
    depth_x = "土壤深度\nSoil depth (cm)"

    draw_panel(
        axes[0, 0], df_a, "MWD", "GMD",
        dict(color=cyan, ylabel="平均重量直径\nMean Weight Diameter(mm)",
             ylim=(0, 3.50), yticks=[0, 0.55, 1.10, 1.65, 2.20, 2.75, 3.30]),
        dict(color=purple, ylabel="几何平均直径\nGeometric mean diameter(mm)",
             ylim=(0, 2.50), yticks=[0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4]),
        stage_x, "(a)")

    draw_panel(
        axes[0, 1], df_b, "MWSSA", "D",
        dict(color=apricot,
             ylabel="平均重量比表面积\nMean weight specific surface area(cm$^2$·g$^{-1}$)",
             ylim=(0, 110), yticks=[0, 20, 40, 60, 80, 100]),
        dict(color=pink, ylabel="分形维数\nFractal Dimension",
             ylim=(2.20, 2.56),
             yticks=[2.20, 2.25, 2.30, 2.35, 2.40, 2.45, 2.50, 2.55]),
        stage_x, "(b)")

    draw_panel(
        axes[1, 0], df_c, "MWD", "GMD",
        dict(color=cyan, ylabel="平均重量直径\nMean Weight Diameter(mm)",
             ylim=(2.30, 2.52), yticks=[2.32, 2.36, 2.40, 2.44, 2.48, 2.52]),
        dict(color=purple, ylabel="几何平均直径\nGeometric mean diameter(mm)",
             ylim=(1.16, 1.31),
             yticks=[1.16, 1.18, 1.20, 1.22, 1.24, 1.26, 1.28, 1.30]),
        depth_x, "(c)")

    draw_panel(
        axes[1, 1], df_d, "MWSSA", "D",
        dict(color=apricot,
             ylabel="平均重量比表面积\nMean weight specific surface area(cm$^2$·g$^{-1}$)",
             ylim=(50, 112), yticks=[50, 60, 70, 80, 90, 100, 110]),
        dict(color=pink, ylabel="分形维数\nFractal Dimension",
             ylim=(2.34, 2.49),
             yticks=[2.34, 2.36, 2.38, 2.40, 2.42, 2.44, 2.46, 2.48]),
        depth_x, "(d)")

    fig.subplots_adjust(left=0.09, right=0.91, bottom=0.10, top=0.97,
                        wspace=0.46, hspace=0.48)
    return fig


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",
                        default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without .jpg")
    args = parser.parse_args()
    fig = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    plt.close(fig)
    print("Case:", CASE_NAME)
    print("Exported:", path)


if __name__ == "__main__":
    main()
