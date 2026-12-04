"""Self-contained unbalanced grouped box chart case (yuankong-plot).

Data provenance: Origin template issue 006; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python unbalanced_box.py [--output output_stem]
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import tempfile
import zlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, get_semantic_color, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "unbalanced_box"
ISSUE = 6
PAYLOAD = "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"
DATA = json.loads(zlib.decompress(base64.b64decode(PAYLOAD)).decode("utf-8"))


def frame(key: str | None = None) -> pd.DataFrame:
    obj = DATA if key is None else DATA[key]
    return pd.DataFrame(obj["data"], columns=obj["columns"])


def validate_case(df: pd.DataFrame, n_numeric: int, n_categorical: int,
                  n_temporal: int = 0, suffix: str = "",
                  allow_negative: bool = True, require_positive: bool = False,
                  allow_missing: bool = False, unique: bool = False,
                  min_rows: int = 1) -> pd.DataFrame:
    contract = InputContract(
        name=CASE_NAME + suffix,
        n_numeric=n_numeric,
        n_categorical=n_categorical,
        n_temporal=n_temporal,
        allow_negative=allow_negative,
        require_positive=require_positive,
        require_finite=True,
        allow_missing=allow_missing,
        require_unique_combinations=unique,
        min_rows=min_rows,
        table_shape="long",
        notes="Built-in Origin Book data; validate the plotting table before rendering",
    )
    register_contract(contract)
    result = validate_input(df, contract)
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    return df


def palette(name: str, colors, description="Case palette"):
    register_palette(Palette(name, tuple(colors), description))
    return get_colors(name)


def cmap(name: str, colors, description="Case continuous palette"):
    palette(name, colors, description)
    return LinearSegmentedColormap.from_list(name, get_colors(name))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without .jpg")
    args = parser.parse_args()
    fig = make_figure()
    path = export_figure(fig, "default", args.output)[0]
    plt.close(fig)
    print("Case:", CASE_NAME, "| Origin issue:", ISSUE)
    print("Exported:", path)


def _fmt(x):
    s = f"{x:.2f}"
    if s.endswith("00"):
        s = s[:-3]
    elif s.endswith("0"):
        s = s[:-1]
    return s


def _box_stats(values):
    # Weibull (R-6 / Excel QUARTILE.EXC) quartiles, matching the Origin reference
    q1, med, q3 = np.percentile(values, [25, 50, 75], method="weibull")
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    inside = values[(values >= lo) & (values <= hi)]
    fliers = values[(values < lo) | (values > hi)]
    return {"med": float(med), "q1": float(q1), "q3": float(q3),
            "whislo": float(inside.min()), "whishi": float(inside.max()),
            "fliers": [float(x) for x in fliers]}


def make_figure():
    df = validate_case(frame(), 2, 2, allow_negative=False)
    countries = list(dict.fromkeys(df["Country"]))
    n = len(countries)
    group_sizes = [3, 4, 4]
    gap = 0.42
    positions, cursor = [], 0.0
    for size in group_sizes:
        for k in range(size):
            positions.append(cursor + k)
        cursor += size + gap
    positions = np.array(positions)

    developed = {"美国", "加拿大", "英国", "德国", "日本", "韩国"}
    bg_developed, bg_emerging = "#E4E4FC", "#FCE4E4"
    box_fill = {"美洲": "#C0C0C0", "欧洲": "#F8B8B8", "亚洲": "#80FFFF"}
    line_col = {"美洲": "#000000", "欧洲": "#FF0000", "亚洲": "#166BDE"}

    apply_rc_params("default", extra={"font.size": 7, "axes.labelsize": 10,
                                      "xtick.labelsize": 7, "ytick.labelsize": 8})
    fig, ax = plt.subplots(figsize=(9.0, 6.0))

    # per-country background cell boundaries (midpoints between positions)
    cell_bounds = [positions[0] - 0.5]
    for i in range(n - 1):
        cell_bounds.append((positions[i] + positions[i + 1]) / 2)
    cell_bounds.append(positions[-1] + 0.5)

    # consecutive developed/emerging blocks
    blocks, start = [], 0
    for i in range(1, n + 1):
        if i == n or (countries[i] in developed) != (countries[start] in developed):
            blocks.append((start, i - 1, countries[start] in developed))
            start = i

    # continuous background spans covering the inter-group gaps (no white space)
    for lo, hi, is_developed in blocks:
        ax.axvspan(cell_bounds[lo], cell_bounds[hi + 1],
                   color=bg_developed if is_developed else bg_emerging, zorder=-1)

    # bold group-boundary vertical rules
    for bx in (cell_bounds[3], cell_bounds[7]):
        ax.axvline(bx, color="black", linewidth=1.6, zorder=2)

    # ---- top label band: one continuous framed strip with 6 cells ----
    band_lo, band_hi = 1.0, 1.07
    trans = ax.get_xaxis_transform()
    ax.plot([cell_bounds[0], cell_bounds[0]], [band_lo, band_hi],
            transform=trans, color="black", linewidth=1.4, clip_on=False)
    ax.plot([cell_bounds[n], cell_bounds[n]], [band_lo, band_hi],
            transform=trans, color="black", linewidth=1.4, clip_on=False)
    ax.plot([cell_bounds[0], cell_bounds[n]], [band_hi, band_hi],
            transform=trans, color="black", linewidth=1.4, clip_on=False)
    # internal vertical rules at block boundaries
    for lo, hi, _ in blocks[:-1]:
        bx = cell_bounds[hi + 1]
        ax.plot([bx, bx], [band_lo, band_hi], transform=trans,
                color="black", linewidth=1.2, clip_on=False)
    for lo, hi, is_developed in blocks:
        cx = (cell_bounds[lo] + cell_bounds[hi + 1]) / 2
        ax.text(cx, (band_lo + band_hi) / 2,
                "发达国家" if is_developed else "发展中国家",
                transform=trans, ha="center", va="center", fontsize=9)

    stats = []
    continents = []
    for country in countries:
        values = df.loc[df["Country"] == country, "Value"].to_numpy(dtype=float)
        continents.append(df.loc[df["Country"] == country, "Continent"].iloc[0])
        st = _box_stats(values)
        st["label"] = country
        stats.append(st)

    result = ax.bxp(stats, positions=positions, widths=0.55, patch_artist=True,
                    showmeans=False,
                    medianprops={"color": "#555555", "linewidth": 1.0},
                    flierprops={"marker": "D", "markersize": 4,
                                "markerfacecolor": "#333333", "markeredgecolor": "#333333"})
    for i in range(n):
        lc = line_col[continents[i]]
        result["boxes"][i].set_facecolor(box_fill[continents[i]])
        result["boxes"][i].set_edgecolor(lc)
        result["medians"][i].set_color(lc)
        for j in (2 * i, 2 * i + 1):
            result["whiskers"][j].set_color(lc)
            result["caps"][j].set_color(lc)
        ax.scatter(positions[i],
                   float(np.mean(df.loc[df["Country"] == countries[i], "Value"])),
                   marker="o", color="white", edgecolor="none", s=28, zorder=3)

    ax.set_xticks(positions)
    ax.set_xticklabels([])
    ax.tick_params(axis="x", length=0)
    ax.set_yticks(np.arange(20, 61, 5))
    ax.set_yticklabels([f"{t}%" for t in np.arange(20, 61, 5)])
    ax.set(ylabel="", ylim=(20, 60), xlim=(-0.5, positions[-1] + 0.5))
    ax.grid(False)

    # ---- manual summary table (no vertical rules) ----
    xlim0, xlim1 = ax.get_xlim()
    col_x = [(p - xlim0) / (xlim1 - xlim0) for p in positions]
    # n+1 column boundaries: midpoints between columns, extrapolated at the ends
    bounds = [col_x[0] - (col_x[1] - col_x[0]) / 2]
    for i in range(n - 1):
        bounds.append((col_x[i] + col_x[i + 1]) / 2)
    bounds.append(col_x[-1] + (col_x[-1] - col_x[-2]) / 2)

    med_vals = [_fmt(df.loc[df["Country"] == c, "Value"].median()) for c in countries]
    mean_vals = [_fmt(df.loc[df["Country"] == c, "Value"].mean()) for c in countries]
    cnt_vals = [f"{df.loc[df['Country'] == c, 'Value'].count():d}" for c in countries]

    y_head = -0.09
    y_toprule = -0.125
    rows = [("中位数", med_vals, -0.17, -0.21),
            ("平均数", mean_vals, -0.255, -0.295),
            ("总数", cnt_vals, -0.335, None)]
    # column headers (country names)
    for i in range(n):
        ax.text(col_x[i], y_head, countries[i], ha="center", va="center",
                transform=ax.transAxes, fontsize=8)
    # full-width bold top rule
    ax.plot([bounds[0], bounds[-1]], [y_toprule, y_toprule],
            transform=ax.transAxes, color="black", linewidth=1.6, clip_on=False)
    for label, vals, y_val, y_rule in rows:
        ax.text(bounds[0] - 0.012, y_val, label, ha="right", va="center",
                transform=ax.transAxes, fontsize=8)
        for i in range(n):
            ax.text(col_x[i], y_val, vals[i], ha="center", va="center",
                    transform=ax.transAxes, fontsize=8)
        if y_rule is not None:
            ax.plot([bounds[0], bounds[-1]], [y_rule, y_rule],
                    transform=ax.transAxes, color="black", linewidth=0.8,
                    clip_on=False)
    # bold group underlines + group names (inset to leave a gap between groups)
    y_groupline = -0.375
    inset = 0.018
    for name, lo, hi in [("美洲", 0, 2), ("欧洲", 3, 6), ("亚洲", 7, 10)]:
        gl, gr = bounds[lo] + inset, bounds[hi + 1] - inset
        ax.plot([gl, gr], [y_groupline, y_groupline],
                transform=ax.transAxes, color="black", linewidth=1.6, clip_on=False)
        ax.text((gl + gr) / 2, -0.425, name,
                ha="center", va="center", transform=ax.transAxes, fontsize=9)

    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.33, top=0.94)
    return fig


if __name__ == "__main__":
    main()
