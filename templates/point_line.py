"""Self-contained point-line chart case (yuankong-plot).

Data provenance: Origin template issue 016; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python point_line.py [--output output_stem]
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

CASE_NAME = "point_line"
ISSUE = 16
PAYLOAD = "eNpl08FKxDAQxvFXkZxLyUwyaeJrCMtC6aHo3roq6J7EdzeZaFa+uZVfw07/SfbLPb8dt+vrh3tc3dlN7mm/vh+X+nDaj9vFbZN72T/3+nbl2f+9fiA30RzjNq0RVULVZLRUzahLqkoeObcfJjOvcGMYWFfp6oRMyhmZqTJ7w+37/k/kNpEzFKqGBIU8diOjCgZ2JQzsHDGQx96RGZgCBnZeMFB5EQgMIyWiakpCFYZAVXOC4X6wZlw2geF+sGZgMSfY2QQGvQYEgbEt9nhHuxYIVKUEgaqMgXHcDDLjgglUjgEDlSVhoHJiDFReoE/c5OeCByjaB3kdBfJUCfNkbAUxMpt/oLKp65qxTjkK1snv7dq+fwAgvigr"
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
    df = validate_case(frame(), 2, 1, allow_negative=False)
    samples = list(dict.fromkeys(df["Sample"]))
    sample_colors = ["#446A8A", "#60A167", "#9F3146", "#805E7C", "#257D89"]
    colors = sample_colors[:len(samples)]
    markers = ["p", "o", "^", "v", "D"]
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    for i, sample in enumerate(samples):
        sub = df[df["Sample"] == sample]
        ax.plot(sub["X"], sub["Value"], ls="--", lw=1.2, marker=markers[i], ms=5,
                mfc="none", mew=1.0, color=colors[i], label=sample)
    ax.set(xlabel="x-axis", ylabel="y-axis", xlim=(0, 22), ylim=(0.8, 2.8))
    ax.set_xticks(range(0, 23, 2))
    ax.set_yticks(np.arange(0.8, 2.81, 0.4))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=True, edgecolor="#888888", fontsize=8, loc="upper left")
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.91)
    return fig

if __name__ == "__main__":
    main()
