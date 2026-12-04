"""Self-contained advanced dumbbell chart case (yuankong-plot).

Data structure (wide table, one row per category; row order = Y-axis order)
---------------------------------------------------------------------------
Required columns:
    category : str   unique category name shown on the Y axis
    before   : float left endpoint, baseline scenario
    after    : float right endpoint, comparison scenario
Optional column:
    label    : str   annotation above the connector; if empty it is generated
                     automatically as (after-before)/before * 100, e.g. "+35.34%"

Color schemes
-------------
Nine built-in schemes in PALETTES, select by name or 1-based index:
    purple_pink  cyan_gold  tan_blue  black_gold  navy_gold
    purple_green  black_red  gray_orange  cyan_orange
    python advanced_dumbbell.py --scheme cyan_gold
    python advanced_dumbbell.py --scheme 2 --input table.csv

Three ways to feed data
-----------------------
1. Edit DATA below (self-contained, runs with no external file).
2. External file:  python advanced_dumbbell.py --input table.csv
3. Import:         from advanced_dumbbell import make_figure, load_table
                    fig, ax = make_figure(load_table("table.csv"), scheme="cyan_gold")

Adding a category = appending one row; figure height, axis limits, mean/std
bands and annotation positions all adapt automatically.

Usage: python advanced_dumbbell.py [--input file] [--scheme name|index] [--output stem]
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgba
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
from chart_selector import InputContract, register_contract, validate_input  # noqa: E402
from color_palette import Palette, get_colors, register_palette  # noqa: E402
from journal_formats import apply_rc_params, export_figure  # noqa: E402

CASE_NAME = "advanced_dumbbell"

# --------------------------------------------------------------------------
# 1. DATA: the single data entry point. One dictionary = one category row.
# --------------------------------------------------------------------------
DATA = [
    {"category": "Mammals",    "before":  9.8, "after": 35.0, "label": "+35.34%"},
    {"category": "Amphibians", "before": 14.2, "after": 58.2, "label": "+61.92%"},
    {"category": "Birds",      "before":  9.6, "after": 37.6, "label": "+37.97%"},
    {"category": "Reptiles",   "before":  9.9, "after": 49.5, "label": "+50.27%"},
    {"category": "Plants",     "before":  8.0, "after": 29.5, "label": "+30.12%"},
    {"category": "Carbon",     "before": 10.0, "after": 39.6, "label": "+39.74%"},
    {"category": "Water",      "before": 11.6, "after": 49.6, "label": "+50.33%"},
]

# --------------------------------------------------------------------------
# 2. Shared visual defaults (identical for every color scheme).
# --------------------------------------------------------------------------
STYLE_BASE = {
    "grid_color": "#E2E2E2",
    "spine_color": "#C8C8C8",
    "marker_alpha": 0.70,
    "band_alpha": 0.18,
    "line_width": 2.3,
    "marker_size": 215,
    "x_axis_label": "Area-based protection contribution (%)",
    "right_label": "First-priority areas",
}

# --------------------------------------------------------------------------
# 3. PALETTES: nine color schemes; only color fields, merged over STYLE_BASE.
# --------------------------------------------------------------------------
PALETTES = {
    "purple_pink": {
        "color_left": "#B89BCB", "color_right": "#F0788E",
        "label_color": "#8E66A5", "edge_left": "#9277A1", "edge_right": "#D96B81",
        "band_left": "#B89BCB", "band_right": "#D3D38A",
        "mean_left": "#8E66A5", "mean_right": "#8CA292",
        "right_label_color": "#BA9DB2", "y_tick_color": "#967EA3",
    },
    "cyan_gold": {
        "color_left": "#61BCBF", "color_right": "#DACF7C",
        "label_color": "#38A2A4", "edge_left": "#38A2A4", "edge_right": "#C2A85C",
        "band_left": "#61BCBF", "band_right": "#DACF7C",
        "mean_left": "#38A2A4", "mean_right": "#99AE8C",
        "right_label_color": "#7FB8BC", "y_tick_color": "#38A2A4",
    },
    "tan_blue": {
        "color_left": "#C9C3B4", "color_right": "#9BC4E5",
        "label_color": "#A89F8C", "edge_left": "#A89F8C", "edge_right": "#76869E",
        "band_left": "#C9C3B4", "band_right": "#9BC4E5",
        "mean_left": "#A89F8C", "mean_right": "#76869E",
        "right_label_color": "#B5B0A0", "y_tick_color": "#A89F8C",
    },
    "black_gold": {
        "color_left": "#ACABAA", "color_right": "#E2C373",
        "label_color": "#3B3A38", "edge_left": "#3B3A38", "edge_right": "#B99849",
        "band_left": "#ACABAA", "band_right": "#E2C373",
        "mean_left": "#3B3A38", "mean_right": "#B99849",
        "right_label_color": "#8A857E", "y_tick_color": "#575151",
    },
    "navy_gold": {
        "color_left": "#76869E", "color_right": "#E6CA70",
        "label_color": "#4F6895", "edge_left": "#4F6895", "edge_right": "#B9A358",
        "band_left": "#76869E", "band_right": "#E6CA70",
        "mean_left": "#4F6895", "mean_right": "#B9A358",
        "right_label_color": "#8294AE", "y_tick_color": "#4F6895",
    },
    "purple_green": {
        "color_left": "#A794B9", "color_right": "#80BA86",
        "label_color": "#87769D", "edge_left": "#87769D", "edge_right": "#6AAF6F",
        "band_left": "#A794B9", "band_right": "#80BA86",
        "mean_left": "#87769D", "mean_right": "#6AAF6F",
        "right_label_color": "#A593B5", "y_tick_color": "#87769D",
    },
    "black_red": {
        "color_left": "#A7A4A4", "color_right": "#DE7979",
        "label_color": "#575151", "edge_left": "#575151", "edge_right": "#BF5C5D",
        "band_left": "#A7A4A4", "band_right": "#DE7979",
        "mean_left": "#575151", "mean_right": "#BF5C5D",
        "right_label_color": "#8E8888", "y_tick_color": "#575151",
    },
    "gray_orange": {
        "color_left": "#A4A7AB", "color_right": "#CB7B63",
        "label_color": "#7D8388", "edge_left": "#7D8388", "edge_right": "#9E746A",
        "band_left": "#A4A7AB", "band_right": "#CB7B63",
        "mean_left": "#7D8388", "mean_right": "#9E746A",
        "right_label_color": "#9AA0A5", "y_tick_color": "#7D8388",
    },
    "cyan_orange": {
        "color_left": "#81C2BE", "color_right": "#E9A869",
        "label_color": "#41AAA5", "edge_left": "#41AAA5", "edge_right": "#B9894F",
        "band_left": "#81C2BE", "band_right": "#E9A869",
        "mean_left": "#41AAA5", "mean_right": "#B9894F",
        "right_label_color": "#7FBAB5", "y_tick_color": "#41AAA5",
    },
}

SCHEME_ORDER = list(PALETTES.keys())
REQUIRED_COLUMNS = ("category", "before", "after")


def resolve_scheme(scheme) -> dict:
    """Resolve a scheme name or 1-based index to its merged style dict."""
    if scheme is None:
        key = SCHEME_ORDER[0]
    elif isinstance(scheme, int):
        if not 1 <= scheme <= len(SCHEME_ORDER):
            raise ValueError(f"Scheme index out of range: {scheme}")
        key = SCHEME_ORDER[scheme - 1]
    else:
        key = str(scheme)
        if key not in PALETTES:
            raise ValueError(f"Unknown scheme '{key}'; choose from {SCHEME_ORDER}")
    return {**STYLE_BASE, **PALETTES[key]}


def list_schemes() -> list[str]:
    return [f"{i+1}. {name}" for i, name in enumerate(SCHEME_ORDER)]


def frame(data=None) -> pd.DataFrame:
    """Build the plotting table from DATA or a list of dict passed by the caller."""
    return pd.DataFrame(DATA if data is None else data)


def load_table(path: str | Path, sheet: str | int = 0) -> pd.DataFrame:
    """Load a CSV or Excel table and normalize it to the data contract."""
    p = Path(path)
    if p.suffix.lower() in (".xlsx", ".xls"):
        raw = pd.read_excel(p, sheet_name=sheet)
    elif p.suffix.lower() == ".csv":
        raw = pd.read_csv(p)
    else:
        raise ValueError(f"Unsupported file type: {p.suffix} (use .csv/.xlsx)")
    return normalize(raw)


def normalize(raw: pd.DataFrame) -> pd.DataFrame:
    """Validate columns/types and fill the optional label column."""
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {missing}; "
                         f"required: {REQUIRED_COLUMNS}")
    df = raw.copy()
    df = df.dropna(how="all")
    df["category"] = df["category"].astype(str)
    df["before"] = pd.to_numeric(df["before"], errors="coerce")
    df["after"] = pd.to_numeric(df["after"], errors="coerce")
    if "label" not in df.columns:
        df["label"] = ""
    df["label"] = df["label"].fillna("").astype(str)
    return df.reset_index(drop=True)


def validate_case(df: pd.DataFrame) -> pd.DataFrame:
    """Contract gate on the required columns; fails loudly instead of silent fix."""
    contract = InputContract(
        name=CASE_NAME,
        n_numeric=2,
        n_categorical=1,
        n_temporal=0,
        allow_negative=False,
        require_positive=True,
        require_finite=True,
        allow_missing=False,
        require_unique_combinations=True,
        min_rows=1,
        table_shape="wide",
        notes="One before/after pair per category; validated before rendering",
    )
    register_contract(contract)
    check = df[list(REQUIRED_COLUMNS)]
    result = validate_input(check, contract)
    if not result.ok:
        raise ValueError(f"Input contract violated: {result.errors}")
    return df


def gradient_connector(ax, x0, x1, y, c0, c1,
                       line_width, n_steps=60) -> LineCollection:
    """Horizontal connector with a smooth c0 -> c1 color gradient."""
    xs = np.linspace(x0, x1, n_steps)
    points = np.column_stack([xs, np.full(n_steps, y)])
    segments = np.stack([points[:-1], points[1:]], axis=1)
    rgba0 = np.array(to_rgba(c0))
    rgba1 = np.array(to_rgba(c1))
    colors = rgba0 + (rgba1 - rgba0) * np.linspace(0, 1, n_steps - 1)[:, None]
    collection = LineCollection(segments, colors=colors, linewidths=line_width)
    collection.set_capstyle("round")
    collection.set_joinstyle("round")
    collection.set_zorder(2)
    ax.add_collection(collection)
    return collection


def annotation_text(row: pd.Series) -> str:
    """Use the provided label, otherwise derive the relative change."""
    text = str(row.get("label", "")).strip()
    if text:
        return text
    pct = (row["after"] - row["before"]) / row["before"] * 100
    return f"{pct:+.2f}%"


def make_figure(data=None, scheme=None, style=None):
    """Render the dumbbell chart.

    data: DataFrame or list of dict; scheme: name or 1-based index;
    style: dict of overrides applied last.
    """
    df = validate_case(normalize(frame(data)))
    st = {**resolve_scheme(scheme), **(style or {})}
    n = len(df)

    register_palette(Palette(CASE_NAME + "_points",
                             (st["color_left"], st["color_right"]),
                             "Dumbbell endpoint colors"))
    get_colors(CASE_NAME + "_points")

    apply_rc_params("default", extra={
        "font.family": ["Arial"],
        "font.sans-serif": ["Arial"],
        "font.size": 10,
        "axes.labelsize": 11,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "figure.dpi": 130,
        "savefig.dpi": 300,
    })

    # figure height grows with the number of categories
    fig, ax = plt.subplots(figsize=(6.8, 1.15 + 0.48 * n))
    y = np.arange(n)
    before = df["before"].to_numpy(dtype=float)
    after = df["after"].to_numpy(dtype=float)

    # summary statistics
    mean_before, mean_after = before.mean(), after.mean()
    std_before = before.std(ddof=1)
    std_after = after.std(ddof=1)

    # std bands (mean +/- std), drawn first
    ax.axvspan(mean_before - std_before, mean_before + std_before,
               color=st["band_left"], alpha=st["band_alpha"], zorder=0)
    ax.axvspan(mean_after - std_after, mean_after + std_after,
               color=st["band_right"], alpha=st["band_alpha"], zorder=0)

    # mean reference lines
    ax.axvline(mean_before, color=st["mean_left"], linewidth=1.4, zorder=1)
    ax.axvline(mean_after, color=st["mean_right"], linewidth=1.4, zorder=1)

    # gradient connectors
    for i in range(n):
        gradient_connector(ax, before[i], after[i], y[i],
                           st["label_color"], st["color_right"],
                           st["line_width"])

    # endpoint markers
    ax.scatter(before, y, s=st["marker_size"], facecolor=st["color_left"],
               edgecolor=st["edge_left"], linewidth=1.2,
               alpha=st["marker_alpha"], zorder=3)
    ax.scatter(after, y, s=st["marker_size"], facecolor=st["color_right"],
               edgecolor=st["edge_right"], linewidth=1.2,
               alpha=st["marker_alpha"], zorder=3)

    # direct change labels: centered on each connector, fixed offset above
    for i, (_, row) in enumerate(df.iterrows()):
        lx = (before[i] + after[i]) / 2
        ax.text(lx, y[i] - 0.21, annotation_text(row),
                color=st["label_color"], ha="center", va="bottom",
                fontsize=10, zorder=4)

    # axes with auto limits
    x_hi = max(62.0, float(after.max()) * 1.06)
    x_tick_max = int(np.floor(x_hi / 20.0)) * 20
    ax.set_yticks(y, df["category"])
    ax.invert_yaxis()
    ax.set_ylim(n - 0.6, -0.6)
    ax.set_xlim(0, x_hi)
    ax.set_xticks(np.arange(0, x_tick_max + 1, 20))
    ax.set_xlabel(st["x_axis_label"])
    ax.tick_params(axis="y", colors=st["y_tick_color"])
    ax.grid(axis="x", color=st["grid_color"], linewidth=0.8)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(st["spine_color"])

    # right-side rotated label, vertically centered
    ax.text(x_hi * 0.96, (n - 1) / 2, st["right_label"],
            color=st["right_label_color"], rotation=90,
            ha="center", va="center", fontsize=10)

    fig.subplots_adjust(left=0.18, right=0.93, bottom=0.13, top=0.97)
    return fig, ax


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="external CSV/XLSX table")
    parser.add_argument("--sheet", default=0, help="Excel sheet name or index")
    parser.add_argument("--scheme", default=None,
                        help="color scheme name or 1-based index")
    parser.add_argument("--list-schemes", action="store_true",
                        help="list available color schemes and exit")
    parser.add_argument("--output",
                        default=str(Path(tempfile.gettempdir()) / CASE_NAME),
                        help="output path without .jpg")
    args = parser.parse_args()
    if args.list_schemes:
        print("\n".join(list_schemes()))
        return
    data = load_table(args.input, args.sheet) if args.input else None
    fig, _ = make_figure(data, scheme=_parse_scheme_arg(args.scheme))
    path = export_figure(fig, "default", args.output)[0]
    plt.close(fig)
    print("Case:", CASE_NAME)
    print("Exported:", path)


def _parse_scheme_arg(raw):
    """CLI scheme argument: accept integer index or name."""
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return raw


if __name__ == "__main__":
    main()
