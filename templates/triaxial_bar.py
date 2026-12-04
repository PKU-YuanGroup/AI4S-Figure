"""Self-contained three-series column chart case (yuankong-plot).

Data provenance: Origin template issue 017; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python triaxial_bar.py [--output output_stem]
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

CASE_NAME = "triaxial_bar"
ISSUE = 17
PAYLOAD = "eNqNkD1LxEAQhv/L1mHZ+Z6x8yxsThBObCRF8AIWOU/wrhL/u5tIyEVQ3G0W9uGdZ96P9HwczofX93T1lHbd4W3oU5Pu+tPLcV8fj91w7lPbpH136ioyM1D/7m+uUyOZVbkQG5IVLNY2M4MzoxlQSIwjSAQWgv6RwjPDWUGdSIJAMWhB5AKRYGWiMA+HWJhReLt7SI3nKIzq6sghBmvfCZHshbkwBRZhR1wbT4zmogXc3cBBQWhtPDGWGRwdVQxBJHytPDG/bzUab263m3GWhmqRAlYHhv/o+Bv6o0K6SKrKxaGeGunga+sZYicWQGcTrnetPY8j8LoeqZpxrbH9/AJHJJI6"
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
    df = validate_case(frame(), 1, 2, allow_negative=False, unique=True)
    samples = list(dict.fromkeys(df["Sample"]))
    methods = list(dict.fromkeys(df["Method"]))
    colors = palette("triaxial_colors", ["#37347B", "#7568A6", "#BBA9C7"])
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    width = 0.22
    for i, method in enumerate(methods):
        sub = df[df["Method"] == method].set_index("Sample").reindex(samples)
        positions = np.arange(len(samples)) + (i - 1) * width
        ax.bar(positions, sub["Value"], width=width, color=colors[i],
               edgecolor="#4A4A4A", linewidth=0.6, label=method)
    ax.set_xticks(range(len(samples)), samples)
    ax.set(xlabel="x-axis", ylabel="y-axis", ylim=(0, 10))
    ax.grid(axis="y", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=True, edgecolor="#777777")
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.97)
    return fig

if __name__ == "__main__":
    main()
