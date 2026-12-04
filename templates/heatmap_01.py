"""Self-contained heatmap case 01 (yuankong-plot).

Data provenance: values marked as printed numbers were transcribed from the
reference image; all other values were approximately digitized from cell colours
against the panel colour bar. Stars reproduce visible marks only and do not assert
p-values, test methods, sample sizes, or scientific conclusions.

Input: a long table with row, column and value fields; optional significance.
No filtering, aggregation, clustering, normalization, or resampling is applied.
The input contract is checked before rendering. Built-in data make the case fully
self-contained. Replace the demonstration values before scientific use.

Usage:
    python heatmap_01.py [--input data.csv] [--output output_stem]
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgba
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure

PANEL = 1
ROWS = ['Gene X', 'Gene Y', 'Gene C', 'Gene A', 'Gene B', 'Gene D', 'Gene E', 'Gene F', 'Gene G', 'Gene H']
COLUMNS = ['Group 1 S1',
 'Group 1 S2',
 'Group 1 S3',
 'Group 2 S1',
 'Group 2 S2',
 'Group 2 S3',
 'Group 3 S1',
 'Group 3 S2',
 'Group 3 S3',
 'Group 4 S1',
 'Group 4 S2',
 'Group 4 S3']
VALUES = np.array([[1.21, 1.25, 1.16, 0.39, 0.41, -0.25, -0.68, -1.1, -0.46, -0.9, -0.9, 0.73],
 [-0.92, -0.84, -0.77, -0.46, -0.61, 0.43, 0.43, 0.74, 1.24, 0.7, 0.7, 1.09],
 [0.5, 0.41, 0.23, 1.28, 1.06, 1.02, -1.06, -1.22, -0.33, -0.47, -0.47, -0.25],
 [1.18, 1.21, 1.13, 0.3, 0.49, -0.33, -0.62, -0.84, -0.84, -0.25, -0.25, -0.62],
 [-0.9, -1.14, -0.62, 0.49, 1.16, 0.84, 0.62, 0.77, 0.77, -0.46, -0.46, -0.84],
 [0.37, 0.89, 0.77, -1.1, -1.17, -1.1, -0.5, -0.25, -0.46, 1.02, 1.02, 1.09],
 [-0.86, -0.86, -1.06, 0.49, -0.25, 0.3, 1.13, 1.21, 1.09, -0.25, -0.25, -0.25],
 [0.77, 1.1, 1.16, -0.62, -0.25, -0.47, 0.3, 0.39, 0.49, -1.06, -1.05, -1.06],
 [-0.62, -0.23, -0.47, -0.92, -0.92, -1.0, 0.37, 0.39, 0.77, 1.06, 1.09, 1.18],
 [0.18, -0.62, -0.09, 0.84, 0.84, 0.73, -0.9, -1.02, -1.36, 0.43, 0.41, 0.37]], dtype=object)
MARKS = np.array([['**', '', '*', '', '*', '', '*', '', '', '', '**', '***'],
 ['', '**', '', '', '', '', '', '', '*', '', '**', '**'],
 ['*', '', '', '*', '***', '***', '**', '', '', '', '', ''],
 ['**', '**', '**', '', '', '', '', '**', '', '', '', ''],
 ['**', '**', '', '**', '*', '*', '**', '**', '', '', '', '**'],
 ['', '', '*', '**', '***', '', '', '', '', '', '**', '**'],
 ['*', '**', '', '', '', '', '***', '*', '**', '', '', ''],
 ['', '**', '**', '', '', '', '', '', '', '', '***', '**'],
 ['', '', '', '', '*', '**', '**', '', '', '', '***', '***'],
 ['', '', '', '**', '*', '*', '', '*', '**', '', '**', '*']], dtype=object)


def register_case_palettes() -> None:
    """Register all colours before use; no ad-hoc plotting colours."""
    palettes = [
        Palette("heatmap_z", (
            "#0354AD", "#2777C3", "#61ABE0", "#A9D5F0", "#ECF6F1",
            "#FCD3B4", "#FC977B", "#EC5452", "#C52939",
        ), "Reference-matched blue-white-red Z-score scale"),
        Palette("heatmap_corr", (
            "#0550A2", "#2F7EC5", "#6EB0E1", "#AFD8EC", "#F7F8F2",
            "#FDC1AF", "#FB856D", "#E04A46", "#B91F32",
        ), "Reference-matched correlation scale"),
        Palette("heatmap_groups", (
            "#DD323E", "#F3811A", "#21A266", "#1272C3",
        ), "Four group header colours"),
        Palette("heatmap_neutral", (
            "#FFFFFF", "#D9D9D9", "#222222", "#777777",
        ), "White, grid, text and legend neutrals"),
    ]
    for palette in palettes:
        register_palette(palette)


def colour_map(correlation: bool = False):
    name = "heatmap_corr" if correlation else "heatmap_z"
    return LinearSegmentedColormap.from_list(name, get_colors(name, n=9))


def builtin_data() -> pd.DataFrame:
    records = []
    for r, row_name in enumerate(ROWS):
        for c, column_name in enumerate(COLUMNS):
            records.append({
                "row": row_name,
                "column": column_name,
                "value": VALUES[r][c],
                "significance": MARKS[r][c],
            })
    return pd.DataFrame(records)


def validate_case(df: pd.DataFrame) -> None:
    """Apply a two-category/one-value long-table gate before drawing."""
    name = f"heatmap_{PANEL:02d}"
    register_contract(InputContract(
        name=name,
        n_numeric=1,
        n_categorical=2,
        allow_missing=True,
        require_finite=True,
        require_unique_combinations=True,
        min_category_levels=2,
        table_shape="long",
        notes="One row category, one column category and one numeric value per cell",
    ))
    required = {"row", "column", "value"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")
    check = df[["row", "column", "value"]].copy()
    result = validate_input(check, __import__("chart_selector").get_contract(name))
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    if check.duplicated(["row", "column"]).any():
        raise ValueError("Every row x column combination must be unique")


def matrix_data(df: pd.DataFrame):
    rows = list(dict.fromkeys(df["row"].astype(str)))
    columns = list(dict.fromkeys(df["column"].astype(str)))
    values = df.pivot(index="row", columns="column", values="value").reindex(
        index=rows, columns=columns).to_numpy(dtype=float)
    if "significance" in df:
        marks = df.assign(significance=df["significance"].fillna("")).pivot(
            index="row", columns="column", values="significance").reindex(
            index=rows, columns=columns).to_numpy(dtype=object)
    else:
        marks = np.full(values.shape, "", dtype=object)
    return values, marks, rows, columns


def setup_axes(figsize=(7.4, 5.6)):
    apply_rc_params("default", extra={
        "font.size": 10, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "axes.labelsize": 10, "legend.fontsize": 9,
    })
    fig, ax = plt.subplots(figsize=figsize)
    return fig, ax


def group_headers(ax, columns, top=-0.88):
    """Draw four coloured headers over twelve equally sized sample columns."""
    labels = [f"Group {i}" for i in range(1, 5)]
    colors = get_colors("heatmap_groups", n=4)
    white, _, text, _ = get_colors("heatmap_neutral", n=4)
    for group, (label, color) in enumerate(zip(labels, colors)):
        start = group * 3 - 0.5
        ax.add_patch(Rectangle(
            (start + 0.03, top), 2.94, 0.16,
            facecolor=color, edgecolor=white, linewidth=0.4, clip_on=False,
        ))
        ax.text(start + 1.5, top - 0.16, label, ha="center", va="bottom",
                fontsize=10, fontweight="bold", color=text, clip_on=False)


def finish_colorbar(fig, ax, image, correlation=False):
    white, _, text, _ = get_colors("heatmap_neutral", n=4)
    bar = fig.colorbar(image, ax=ax, fraction=0.035, pad=0.06)
    bar.set_ticks([-1, -.5, 0, .5, 1] if correlation else [-2, -1, 0, 1, 2])
    bar.ax.tick_params(colors=text, labelsize=9, length=2)
    bar.outline.set_visible(False)
    return bar


def standard_figure(df, rounded=False, separators=False):
    values, marks, rows, columns = matrix_data(df)
    fig, ax = setup_axes()
    cmap, norm = colour_map(), Normalize(-2, 2)
    white, grid, text, _ = get_colors("heatmap_neutral", n=4)
    if rounded:
        for r in range(values.shape[0]):
            for c in range(values.shape[1]):
                ax.add_patch(FancyBboxPatch(
                    (c - .43, r - .43), .86, .86,
                    boxstyle="round,pad=0.01,rounding_size=0.16",
                    facecolor=cmap(norm(values[r, c])), edgecolor=white,
                    linewidth=.6,
                ))
        ax.set_xlim(-.5, len(columns) - .5)
        ax.set_ylim(len(rows) - .5, -.5)
    else:
        image = ax.imshow(values, cmap=cmap, norm=norm, aspect="auto",
                          interpolation="nearest")
        ax.set_xticks(np.arange(-.5, len(columns), 1), minor=True)
        ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
        ax.grid(which="minor", color=white, linewidth=.8)
        ax.tick_params(which="minor", bottom=False, left=False)
    for r in range(values.shape[0]):
        for c in range(values.shape[1]):
            if marks[r, c]:
                ax.text(c, r, str(marks[r, c]), ha="center", va="center",
                        fontsize=6.2, fontweight="bold", color=text)
    if separators:
        for x in (2.5, 5.5, 8.5):
            ax.axvline(x, color=text, linewidth=.9, linestyle=(0, (3, 3)))
    group_headers(ax, columns)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=8, colors=text)
    for spine in ax.spines.values():
        spine.set_visible(False)
    image = ax.images[0] if ax.images else plt.Rectangle((0, 0), 1, 1, color=cmap(.5))
    if not ax.images:
        # ScalarMappable supplies the colourbar without adding a hidden data layer.
        image = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    finish_colorbar(fig, ax, image)
    fig.subplots_adjust(left=.16, right=.86, bottom=.07, top=.83)
    return fig, ax


def bubble_figure(df):
    values, marks, rows, columns = matrix_data(df)
    fig, ax = setup_axes((7.6, 6.4))
    cmap, norm = colour_map(), Normalize(-2, 2)
    white, grid, text, gray = get_colors("heatmap_neutral", n=4)
    rr, cc = np.indices(values.shape)
    sizes = 18 + 245 * np.abs(values) ** 1.25
    points = ax.scatter(cc.ravel(), rr.ravel(), s=sizes.ravel(),
                        c=values.ravel(), cmap=cmap, norm=norm,
                        edgecolors=white, linewidths=.5)
    for r in range(values.shape[0]):
        for c in range(values.shape[1]):
            if marks[r, c]:
                ax.text(c, r, str(marks[r, c]), ha="center", va="center",
                        fontsize=5.7, fontweight="bold", color=text)
    ax.set_xticks(np.arange(-.5, len(columns), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
    ax.grid(which="minor", color=grid, linewidth=.45, alpha=.55)
    ax.tick_params(which="minor", bottom=False, left=False)
    group_headers(ax, columns)
    ax.set_xlim(-.5, len(columns) - .5)
    ax.set_ylim(len(rows) - .5, -.5)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=8, colors=text)
    for spine in ax.spines.values():
        spine.set_visible(False)
    finish_colorbar(fig, ax, points)
    handles = [ax.scatter([], [], s=22 + 32 * z, color=gray,
                          label=f"{z:.1f}") for z in (.5, 1., 1.5, 2.)]
    legend = ax.legend(handles=handles, title="|Z|", frameon=False,
                       loc="upper center", bbox_to_anchor=(1.15, -.01), ncol=1,
                       handletextpad=.4, labelspacing=.8, borderpad=0)
    legend.get_title().set_color(text)
    fig.subplots_adjust(left=.15, right=.83, bottom=.28, top=.85)
    return fig, ax


def lower_figure(df):
    values, marks, rows, columns = matrix_data(df)
    fig, ax = setup_axes((7.2, 6.4))
    cmap, norm = colour_map(True), Normalize(-1, 1)
    white, _, text, _ = get_colors("heatmap_neutral", n=4)
    cmap = cmap.copy()
    cmap.set_bad(to_rgba(white, 0))
    image = ax.imshow(np.ma.masked_invalid(values), cmap=cmap, norm=norm,
                      aspect="equal", interpolation="nearest")
    ax.set_xticks(np.arange(-.5, len(columns), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
    ax.grid(which="minor", color=white, linewidth=.7)
    ax.tick_params(which="minor", bottom=False, left=False)
    for r in range(values.shape[0]):
        for c in range(values.shape[1]):
            if np.isfinite(values[r, c]) and marks[r, c]:
                ax.text(c, r, str(marks[r, c]), ha="center", va="center",
                        fontsize=6.2, fontweight="bold", color=text)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks(range(len(columns)), columns, rotation=45, ha="right",
                  rotation_mode="anchor")
    ax.tick_params(length=0, colors=text)
    for spine in ax.spines.values():
        spine.set_visible(False)
    finish_colorbar(fig, ax, image, correlation=True)
    fig.subplots_adjust(left=.19, right=.85, bottom=.22, top=.97)
    return fig, ax


def mixed_figure(df):
    values, marks, rows, columns = matrix_data(df)
    fig, ax = setup_axes((7.3, 6.0))
    cmap, norm = colour_map(True), Normalize(-1, 1)
    white, grid, text, _ = get_colors("heatmap_neutral", n=4)
    rr, cc = np.indices(values.shape)
    upper = np.where(cc >= rr, values, np.nan)
    cmap = cmap.copy()
    cmap.set_bad(to_rgba(white, 0))
    image = ax.imshow(np.ma.masked_invalid(upper), cmap=cmap, norm=norm,
                      aspect="auto", interpolation="nearest")
    lower = rr > cc
    sizes = 35 + 360 * np.abs(values[lower])
    ax.scatter(cc[lower], rr[lower], s=sizes, c=values[lower], cmap=cmap,
               norm=norm, edgecolors=white, linewidths=.4)
    for r in range(len(rows)):
        for c in range(len(columns)):
            if c >= r:
                ax.text(c, r, f"{values[r, c]:.2f}", ha="center", va="center",
                        fontsize=7.3, color=white if c == r else text,
                        fontweight="bold" if c == r else "normal")
    ax.set_xticks(np.arange(-.5, len(columns), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
    ax.grid(which="minor", color=grid, linewidth=.6)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks(range(len(columns)), columns, rotation=45, ha="right",
                  rotation_mode="anchor")
    ax.tick_params(length=0, colors=text)
    for spine in ax.spines.values():
        spine.set_visible(False)
    finish_colorbar(fig, ax, image, correlation=True)
    fig.subplots_adjust(left=.17, right=.85, bottom=.23, top=.97)
    return fig, ax


def group_bubble_figure(df):
    values, marks, rows, columns = matrix_data(df)
    fig, ax = setup_axes((8.0, 4.4))
    cmap, norm = colour_map(), Normalize(-2, 2)
    white, grid, text, _ = get_colors("heatmap_neutral", n=4)
    rr, cc = np.indices(values.shape)
    sizes = 35 + 245 * np.abs(values)
    points = ax.scatter(cc.ravel(), rr.ravel() - .12, s=sizes.ravel(),
                        c=values.ravel(), cmap=cmap, norm=norm,
                        edgecolors=white, linewidths=.5)
    for r in range(values.shape[0]):
        for c in range(values.shape[1]):
            ax.text(c, r + .29, f"{values[r, c]:.1f}", ha="center", va="center",
                    fontsize=7.5, color=text)
    for r, color in enumerate(get_colors("heatmap_groups", n=len(rows))):
        ax.add_patch(Rectangle(
            (-.055, r - .48), .026, .96, transform=ax.get_yaxis_transform(),
            facecolor=color, edgecolor="none", clip_on=False,
        ))
    ax.set_xticks(np.arange(-.5, len(columns), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
    ax.grid(which="minor", color=grid, linewidth=.55)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set_xlim(-.5, len(columns) - .5)
    ax.set_ylim(len(rows) - .5, -.5)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_xticks(range(len(columns)), columns, rotation=45, ha="right",
                  rotation_mode="anchor")
    ax.tick_params(length=0, colors=text)
    for spine in ax.spines.values():
        spine.set_visible(False)
    finish_colorbar(fig, ax, points)
    fig.subplots_adjust(left=.12, right=.88, bottom=.26, top=.97)
    return fig, ax


def make_figure(df: pd.DataFrame | None = None):
    """Return an editable Figure and Axes for the selected heatmap case."""
    register_case_palettes()
    data = builtin_data() if df is None else df.copy()
    validate_case(data)
    if PANEL in (1, 8):
        return standard_figure(data)
    if PANEL == 2:
        return standard_figure(data, rounded=True)
    if PANEL == 3:
        return bubble_figure(data)
    if PANEL == 4:
        return standard_figure(data, separators=True)
    if PANEL == 5:
        return lower_figure(data)
    if PANEL == 6:
        return mixed_figure(data)
    if PANEL == 7:
        return group_bubble_figure(data)
    raise ValueError(f"Unsupported panel: {PANEL}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="optional long-format CSV")
    parser.add_argument("--output", default=str(Path(tempfile.gettempdir()) / f"heatmap_{PANEL:02d}"),
                        help="output path without extension")
    args = parser.parse_args()
    data = pd.read_csv(args.input) if args.input else None
    fig, _ = make_figure(data)
    path = export_figure(fig, "default", args.output)[0]
    print(f"Exported: {path}")


if __name__ == "__main__":
    main()
