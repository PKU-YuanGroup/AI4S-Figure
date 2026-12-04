"""Self-contained signed stacked column chart case (yuankong-plot).

Data provenance: Origin template issue 020; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python stacked_column.py [--output output_stem]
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
from matplotlib.ticker import MultipleLocator
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, get_semantic_color, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "stacked_column"
ISSUE = 20
PAYLOAD = "eNp90LEKwyAQgOFXKTeb0piTQsd2ylzoUhyOVLpEDY2ZSt+956KImO3gU+/HL0x+3qxb4fKEe/AfehsQcPN28c64wPOD5s2AFvCiQHwsnTv0rFda+cL5eNIig0yAJQwJhhIwQV+CakFcPtqFphDHTtYFWWVdkVHVJU1UBWKziNd32CySe0Wyehf3UBUYf1X//s4mhp4="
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
    df = validate_case(frame(), 1, 2, unique=True)
    storages = list(dict.fromkeys(df["Storage"]))
    components = list(dict.fromkeys(df["Component"]))
    # component fills in component order (Base, Impact 1, Impact 2)
    fill_colors = ["#FDB2B0", "#FFFECF", "#CAFEF4"]
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.0, 5.0))
    # Origin-style cumulative bands: each segment spans [cum, cum+value] (abs height);
    # later components overlay earlier ones, so a negative step recolours instead of going down
    cum = np.zeros(len(storages))
    handles = []
    for i, component in enumerate(components):
        sub = df[df["Component"] == component].set_index("Storage").reindex(storages)
        values = sub["Value"].to_numpy(dtype=float)
        lo = np.minimum(cum, cum + values)
        heights = np.abs(values)
        bars = ax.bar(np.arange(len(storages)), heights, bottom=lo, width=0.48,
                      color=fill_colors[i], edgecolor="#777777", linewidth=0.5,
                      label=component)
        handles.append(bars)
        cum += values
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(range(len(storages)), storages)
    ax.set(xlabel="X-axis", ylabel="Y-axis", ylim=(0, 15))
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.grid(axis="y", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    # legend order: Impact 2 on top, Base at bottom
    ax.legend(handles[::-1], components[::-1], frameon=True, edgecolor="#777777")
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.97)
    return fig

if __name__ == "__main__":
    main()
