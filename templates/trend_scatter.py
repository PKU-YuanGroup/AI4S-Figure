"""Self-contained scatter with integrated trends case (yuankong-plot).

Data provenance: Origin template issue 032; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python trend_scatter.py [--output output_stem]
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

CASE_NAME = "trend_scatter"
ISSUE = 32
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


def make_figure():
    df = validate_case(frame(), 2, 1, allow_negative=False, require_positive=True)
    preferred = ["Linear", "Quadratic", "Exponential"]
    present = set(df["Series"])
    series_order = [s for s in preferred if s in present]
    series_order += [s for s in dict.fromkeys(df["Series"]) if s not in series_order]
    color_map = {"Linear": "#DD7575", "Quadratic": "#E3C675", "Exponential": "#5693C7"}
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.2, 5.3))
    for i, series in enumerate(series_order):
        sub = df[df["Series"] == series]
        x = sub["X"].to_numpy(dtype=float)
        y = sub["Y"].to_numpy(dtype=float)
        ax.scatter(x, y, s=28, color=color_map[series], alpha=0.85, edgecolors="none", label=f"{series} data")
        grid = np.linspace(0, 10, 260)
        if series == "Linear":
            coef = np.polyfit(x, y, 1)
            trend = np.polyval(coef, grid)
        elif series == "Quadratic":
            coef = np.polyfit(x, y, 2)
            trend = np.polyval(coef, grid)
        else:
            slope, intercept = np.polyfit(x, np.log(y), 1)
            trend = np.exp(intercept + slope * grid)
        ax.plot(grid, trend, color=color_map[series], lw=1.8, ls="--", label=f"{series} fit")
    ax.set(xlabel="X-axis", ylabel="Y-axis")
    ax.grid(False)
    ax.legend(frameon=False, fontsize=9, ncol=3, columnspacing=1.4)
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.97)
    return fig

if __name__ == "__main__":
    main()
