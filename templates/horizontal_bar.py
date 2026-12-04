"""Self-contained horizontal grouped bar chart case (yuankong-plot).

Data provenance: Origin template issue 026; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python horizontal_bar.py [--output output_stem]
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

CASE_NAME = "horizontal_bar"
ISSUE = 26
PAYLOAD = "eNpd0EELgjAUwPHv8s4j5psz61gdugQiEQzxMEoiMIXKU/Tde0M35zsN/jz9ve0L174dnt0bthWUzf3RdyDANPZFx8W2QwO1gJv9WBqoYHc+UkeZpCDWm5WsRQWmPISGOLYiaiof28mUoWk1tr0JKZ1+F4gMRKYYQS1VjKCmEka4OVwSLmlG5LSJZAQ1lTHCNckI1/SSiD71BMp5E0+45jcuouYfzxPx3ETEKRA4s4GghpoR1JINI9xctiRwumz9+wP/IndY"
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
    regions = list(dict.fromkeys(df["Region"]))
    years = list(dict.fromkeys(df["Year"]))
    fill_colors = ["#6072FF", "#BEC5FC", "#E9F6C2", "#BCF170", "#48710F"]
    edge_colors = ["#3E4587", "#6A6E8C", "#828672", "#5E7840", "#2F421A"]
    colors = palette("horizontal_year_colors", fill_colors)
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    height = 0.14
    for i, year in enumerate(years):
        sub = df[df["Year"] == year].set_index("Region").reindex(regions)
        positions = np.arange(len(regions)) + (i - 2) * height
        ax.barh(positions, sub["Value"], height=height, color=colors[i],
                edgecolor=edge_colors[i], linewidth=0.7, label=year)
    ax.set_yticks(range(len(regions)), regions)
    ax.set(xlabel="PM2.5 concentration (ug/m3)", ylabel="Region")
    ax.grid(axis="x", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="center right")
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.12, top=0.91)
    return fig

if __name__ == "__main__":
    main()
