"""Self-contained error-band line chart case (yuankong-plot).

Data provenance: Origin template issue 021; Book1 / Sheet1 and FitLinearCurve1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python error_line.py [--output output_stem]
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

CASE_NAME = "error_line"
ISSUE = 21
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
    df = validate_case(frame("main"), 5, 0)
    fit = validate_case(frame("fit"), 2, 0, suffix="_fit")
    colors = palette("error_line_colors", ["#8B2E5D", "#C48BA8", "#B24B67"])
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    x = df["X"].to_numpy(dtype=float)
    mean = df["Mean"].to_numpy(dtype=float)
    sd = df["SD"].to_numpy(dtype=float)
    ax.fill_between(x, mean - sd, mean + sd, color=colors[1], alpha=0.28,
                    edgecolor="none", label="± SD")
    ax.plot(x, mean, color=colors[0], marker="o", ms=3.5, lw=1.0, label="Date")
    ax.plot(fit["X"], fit["Trend"], color=colors[2], ls="--", lw=1.3, label="Trend")
    ax.set(xlabel="x-axis", ylabel="y-axis", ylim=(2, 10))
    ax.grid(axis="y", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=True, edgecolor="#888888", fontsize=8)
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.91)
    return fig

if __name__ == "__main__":
    main()
