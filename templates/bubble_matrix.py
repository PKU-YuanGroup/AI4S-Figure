"""Self-contained bubble matrix case (yuankong-plot).

Data provenance: Origin template issue 013; Book547A / MatrixBubble.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python bubble_matrix.py [--output output_stem]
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

CASE_NAME = "bubble_matrix"
ISSUE = 13
PAYLOAD = "eNpllLtuwzAMRf9Fc1BYEvXq2qF/0CXIYKRBlrQp0ngoiv57KUcULuXFCA6oyyOG9q85Xi/Lx+e3ed6b19t1+TI78zLfT+fr7Yd/vs2X5WQOO/M+32eu2ZuzZXzkh3XuaTrsmDghgRrxvSY3QkK8nApCKDQShUyxkdST5VTe5JTeS7rbSZCdBFXiMNoJ6TV+Q0hIDCjt8GKxJzuUriRklFbJpedYJa2ardJslTM6MygJlfnRx0NyZEJhj9OJQrpMGlOylExqyEySV7rVRdnSaEubCROkkACLugxCQluCC6We6tGWNrZMSlG22Hm1DZuFCODiBSS0DRASGuhyUSoK2mJGHjOKiAybEEZZzo7KtQL1wkWcATWS1OpW4FA2jqPFNlmAGiweebhGmNrqmqDECVCuDKLaggoKqqZRtVZYVE3jXBN4lLHLQzXBmq+qedzYDO6+gT4RakAvLIOgPmJ5nGqGfzOPFWUMfajWvvV6h79/tztCzA=="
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
    groups = list(dict.fromkeys(df["Group"]))
    categories = list(dict.fromkeys(df["Category"]))
    x = df["Group"].map({v: i for i, v in enumerate(groups)})
    y = df["Category"].map({v: i for i, v in enumerate(categories)})
    values = df["Value"].to_numpy(dtype=float)
    colors = cmap("bubble_matrix_scale", ["#3B0F4F", "#8E1B5A", "#D9485F",
                                           "#F4A582", "#F7F7B5", "#80B1D3", "#5E4FA2"])
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.6, 5.6))
    vmin, vmax = float(values.min()), float(values.max())

    def bubble_scale(v):
        # Reduced, aesthetically balanced bubble areas (20-450 points^2).
        return 20 + 430 * (np.asarray(v, dtype=float) - vmin) / (vmax - vmin)

    pts = ax.scatter(x, y, s=bubble_scale(values), c=values, cmap=colors,
                     vmin=vmin, vmax=vmax, alpha=0.88,
                     edgecolors="white", linewidths=0.5)
    ax.set_xticks(range(len(groups)), groups)
    ax.set_yticks(range(len(categories)), categories)
    ax.invert_yaxis()
    ax.set(xlabel="X-axis", ylabel="Y-axis")
    ax.grid(True, color="#E3E3E3", lw=0.6)
    ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.10, right=0.62, bottom=0.11, top=0.91)

    # Right column, top: color map; its top edge stays at 0.91 as before.
    cbar_ax = fig.add_axes([0.70, 0.55, 0.04, 0.36])
    fig.colorbar(pts, cax=cbar_ax)
    # Right column, bottom: size legend; its bottom edge aligns at 0.11.
    handles = [plt.scatter([], [], s=bubble_scale(v),
                           color=get_colors("pastel_06", n=1)[0],
                           alpha=0.7, label=str(v))
               for v in (50, 75, 100, 125, 150)]
    fig.legend(handles=handles, title="Size", frameon=False,
               loc="center", bbox_to_anchor=(0.72, 0.31),
               bbox_transform=fig.transFigure, labelspacing=1.1)
    return fig

if __name__ == "__main__":
    main()
