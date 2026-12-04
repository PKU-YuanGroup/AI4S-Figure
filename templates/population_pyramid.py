"""Self-contained population pyramid case (yuankong-plot).

Data provenance: Origin template issue 036; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python population_pyramid.py [--output output_stem]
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

CASE_NAME = "population_pyramid"
ISSUE = 36
PAYLOAD = "eNotkr1uFEEQhF/F2pSdUf//kJFAxBNYF5zAIrExAhwh3p2aHYLT3raqq7/u2j/Hl9fnt5fvv473j8eHb08Pn36+vv04zuPz/fkJj49PL+vP7Ty+3n/fIXo8HmjYcTLNLFOOVs6wWAUr8iaqCjO/nZD66EvKxpntKqqRZ8+mbll9FdR6SZkGw7dnhAiZaBE7NQraRkrCbkzZW+yD4ZzTU629K9TVCwUN8fRq6y6pSyw0BM4xw+FD7q2p5ChoZiTQ8Oa6McSH9BJ7ZbWGqrOYoYD5LszpmBmXVmmoLQosHgzuYo1KaDssg7OwnLltsQ+9kC3F4ZJV6MK7aBKG4BQA2xCGE1/EpkG4sRNm14IwkJqmpYJjU5gPu4g1u1NhRC251hOk09Fma43cgdBwODsoCuMEu3lRosDJ2JgqhUr3ld2Hw9mmhVA7dxPy81VgiMJYBVg76qARcNbpOAEOjJYoK4gJ0RAhxI747xw+As4yq7CM4FjaUY7uoPAIw8/bN3PSSFtiYQvPhYwmXt2C5HD2wiTiLfaR65ubkoVPiHrtRIYCwuFe8eEYLUtc9O44aeJAmBgGXgcFpIhuaZEM48O73f7+A1Y5qgA="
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


from matplotlib.ticker import FuncFormatter, MultipleLocator


def make_figure():
    df = validate_case(frame(), 2, 1, allow_negative=False)
    male_color, female_color = "#55C1D1", "#8A6AAF"
    n_male, n_female = 5191453, 5085024
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    y = np.arange(len(df))
    # horizontal gradient bars: inner (near centre) is dark, outer is light
    bar_height = 0.82
    male_cmap = LinearSegmentedColormap.from_list("male_grad", ["#A4E0EB", "#53C0CE"])
    female_cmap = LinearSegmentedColormap.from_list("female_grad", ["#8868AB", "#B6A3CC"])
    grad = np.linspace(0, 1, 256).reshape(1, -1)
    for yi, male, female in zip(y, df["Male"], df["Female"]):
        ax.imshow(grad, extent=[-male, 0, yi-bar_height/2, yi+bar_height/2],
                  aspect="auto", cmap=male_cmap, vmin=0, vmax=1)
        ax.imshow(grad, extent=[0, female, yi-bar_height/2, yi+bar_height/2],
                  aspect="auto", cmap=female_cmap, vmin=0, vmax=1)
    # age labels at the outer end of each bar
    for yi, age, male, female in zip(y, df["Age Group"], df["Male"], df["Female"]):
        ax.text(-male - 0.25, yi, age, ha="right", va="center",
                fontsize=9, color="#222222")
        ax.text(female + 0.25, yi, age, ha="left", va="center",
                fontsize=9, color="#222222")
    ax.set_yticks([])
    ax.set_xlim(-12, 12)
    ax.set_ylim(-0.6, len(df) - 0.4)
    ax.set_xticks(range(-12, 13, 2))
    ax.xaxis.set_minor_locator(MultipleLocator(0.4))
    ax.tick_params(axis="x", which="minor", length=3)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{abs(value):.0f}%"))
    ax.axvline(0, color="black", lw=1.0)
    # total population counts above each side
    ax.text(0.03, 1.02, f"N = {n_male}", ha="left", va="bottom",
            transform=ax.transAxes, fontsize=12, color=male_color, fontweight="bold")
    ax.text(0.97, 1.02, f"N = {n_female}", ha="right", va="bottom",
            transform=ax.transAxes, fontsize=12, color=female_color, fontweight="bold")
    # bottom row: Male | axis title | Female
    ax.text(0.18, -0.12, "Male", ha="center", va="top",
            transform=ax.transAxes, fontsize=11, fontweight="bold")
    ax.text(0.5, -0.12, "Percentage of Population", ha="center", va="top",
            transform=ax.transAxes, fontsize=11)
    ax.text(0.82, -0.12, "Female", ha="center", va="top",
            transform=ax.transAxes, fontsize=11, fontweight="bold")
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    fig.subplots_adjust(left=0.05, right=0.97, bottom=0.15, top=0.92)
    return fig

if __name__ == "__main__":
    main()
