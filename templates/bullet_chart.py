"""Self-contained bullet chart case (yuankong-plot).

Data provenance: Origin template issue 010; Book354 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python bullet_chart.py [--output output_stem]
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
from matplotlib.ticker import AutoMinorLocator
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

CASE_NAME = "bullet_chart"
ISSUE = 10
PAYLOAD = "eNo1js1qwzAQhF/F7HkRsmTV0FvoIaf8kJRejA/C3hiBY4EsO9CSd89KTg87I7EzH/sHnR+X+zTDZwMHisF1gPBjx4XYv20YKPLj7H1g260U7JA2e+97aBF6Gy1XG7jQSlMqqVoKicokLbMqnVRL1hYbOAd/cwxVShhOp8DWyKEts1sHUZxCT6G4ul+m6pwxmaezmsTDj3/qkR7F1zJHf6cwA5Z1XqsyW1ltPynft71LqSCKq41uvtkuOj8BVqLmMah5KlEhn9W2zxfv6E2H"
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


def make_figure():
    df = validate_case(frame(), 5, 1, allow_negative=False)
    colors = palette("bullet_ranges", ["#E9EAF3", "#C9CBE0", "#A6A9C8"])
    value_color = get_colors("quint_03", n=1)[0]
    apply_rc_params("default", extra={"font.size": 9, "xtick.labelsize": 8,
                                      "ytick.labelsize": 9, "axes.titlesize": 14})
    fig, axes = plt.subplots(len(df), 1, figsize=(8.0, 6.2))
    band_h = 0.62
    half = band_h / 2
    for ax, (_, row) in zip(axes, df.iterrows()):
        good = float(row["Good"])
        ax.barh([0], [row["Good"]], height=band_h, color=colors[0], edgecolor="none")
        ax.barh([0], [row["Average"]], height=band_h, color=colors[1], edgecolor="none")
        ax.barh([0], [row["Poor"]], height=band_h, color=colors[2], edgecolor="none")
        ax.barh([0], [row["Value"]], height=0.30, color=value_color, edgecolor="none")
        # Short target tick, centered vertically and shorter than the band.
        ax.plot([row["Target"], row["Target"]], [-0.20, 0.20],
                color="#222222", lw=1.5, solid_capstyle="butt")
        # Axis ends exactly at the Good value; nothing extends beyond it.
        ax.set_xlim(0, good)
        # Bottom spine sits right at the band's lower edge (tangent).
        ax.set_ylim(-half, half + 0.12)
        ax.xaxis.set_minor_locator(AutoMinorLocator(2))
        ax.set_yticks([0], [row["Metric"]], fontweight="bold")
        ax.tick_params(axis="y", length=0, pad=8)
        ax.tick_params(axis="x", which="major", length=6)
        ax.tick_params(axis="x", which="minor", length=3)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color("black")
        ax.grid(False)
    fig.subplots_adjust(left=0.22, right=0.97, top=0.95, bottom=0.07, hspace=0.55)
    return fig

if __name__ == "__main__":
    main()
