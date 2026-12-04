"""Self-contained spiral bar chart case (yuankong-plot).

Data provenance: Origin template issue 004; Book674 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python spiral_bar.py [--output output_stem]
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

CASE_NAME = "spiral_bar"
ISSUE = 4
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


from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize


def make_figure():
    df = frame()
    df["Date"] = pd.to_datetime(df["Date"])
    df = validate_case(df, 1, 0, n_temporal=1).sort_values("Date").reset_index(drop=True)
    values = df["Value"].to_numpy(dtype=float)
    colors = cmap("spiral_scale", ["#FDE725", "#F8961E", "#F36B4F", "#C03B83", "#7E03A8", "#310096"])
    norm = Normalize(vmin=0, vmax=220)
    apply_rc_params("default", extra={"font.size": 7})
    fig = plt.figure(figsize=(7.0, 6.4))
    ax = fig.add_subplot(111, projection="polar")
    count = len(df)
    theta = np.linspace(0, 6 * np.pi, count)
    radius = np.linspace(0.25, 0.92, count)
    bar_max = 0.13
    heights = bar_max * values / values.max()
    for i in range(count):
        # full-length grey backing bar, then the coloured data bar on top
        ax.plot([theta[i], theta[i]], [radius[i], radius[i] + bar_max],
                color="#DADADA", lw=1.25, solid_capstyle="butt")
        ax.plot([theta[i], theta[i]], [radius[i], radius[i] + heights[i]],
                color=colors(norm(values[i])), lw=1.25, solid_capstyle="butt")
    month_start = df.groupby(df["Date"].dt.month, sort=True).head(1)
    for _, row in month_start.iterrows():
        i = int(row.name)
        ax.text(theta[i], radius[i] - 0.065, row["Date"].strftime("%b"),
                ha="center", va="center", fontsize=7)
    ax.set_ylim(0, 1.14)
    ax.axis("off")
    sm = ScalarMappable(norm=norm, cmap=colors)
    cbar = fig.colorbar(sm, ax=ax, orientation="horizontal", pad=0.06,
                        shrink=0.65, aspect=35)
    cbar.set_ticks(np.arange(0, 221, 27.5))
    fig.subplots_adjust(left=0.08, right=0.92, bottom=0.10, top=0.97)
    return fig

if __name__ == "__main__":
    main()
