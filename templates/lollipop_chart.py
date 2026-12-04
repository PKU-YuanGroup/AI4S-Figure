"""Self-contained dumbbell lollipop chart case (yuankong-plot).

Data provenance: Origin template issue 031; Book21 / Data (2009 and 2019 for displayed countries).
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python lollipop_chart.py [--output output_stem]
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

CASE_NAME = "lollipop_chart"
ISSUE = 31
PAYLOAD = "eNp9lEtr20AQgP+K0dks89zZ6a2kJLSBUhJ6KCGHJRatwZaDLB9C6X/vSA6x4jRFCB30aZ7f6nfzsNsctt2++XDXXOwO3dA/Lb7Wbdssmx9t7eNx9elbc79sVnWoAd0137v10K4Wt0Md2n28JwBvlmLgnryAGCIL5Xy/vGtu193P+rjr2xeOi5MlglwKmqHSiN0c9vt17RaX7art67DedS980UypIFPAWVFH/DoC1uXipn1MLxw6CqeimEEZSHXK/6U+1lMsgaKa0DSzinqWEfk81M3TqTwD82RasoEEVCakW63rKRMCJs9QBICIHXBkrvq2fTi1SW4IyQ3IFajIlOp5ctcxlNVuOxuJISdkEyrMyjyVftnXbhZQUE2TYDEpbHFNSdt+W7unGSRFU1SUxRXZj2kvfq27OsvGlIg1AM1GkXRialdXdTYpM06QYz/FLToYmY+H/dDXzWwUEluhFLEwZxE3n7c5EwSDzREKUi5Eggwsb/V4ppgTFRJ2ij3Kf/TAaRlaJLkrF8oI8i89Ro7RcmzNLEdYkZz5tR44NU2SUymAsbAYIb7WYwrDWDxpVvNSNKDXeowIRRUJQy8AYA5v9UyPqWzXQkk5A0Lsw9ne8WOqKwYBibIhxVcKfKbHsXZxTk5FjULco/1zPSYoR4BUrIxLhTgqZ3pMlUHMMWXzGEIYKYxnehwDoUsyUoqDhmFRfuvHyKk4WIrz4nFHG/FTuP/zF6CDFcU="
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
    df = validate_case(frame(), 1, 2, allow_negative=False, require_positive=True)
    countries = list(dict.fromkeys(df["Country Name"]))
    pivot = df.pivot(index="Country Name", columns="Year", values="GDP").reindex(countries)
    colors = palette("lollipop_points", ["#104295", "#89B2EF"])
    apply_rc_params("default", extra={"font.family": "serif", "font.serif": ["Times New Roman"],
                                      "font.size": 8, "axes.labelsize": 10,
                                      "xtick.labelsize": 8, "ytick.labelsize": 8})
    fig, ax = plt.subplots(figsize=(8.0, 6.0))
    y = np.arange(len(countries))
    for i, country in enumerate(countries):
        old, new = float(pivot.loc[country, "2009"]), float(pivot.loc[country, "2019"])
        role = "positive" if new >= old else "negative"
        ax.plot([old, new], [i, i], color="#D83636", lw=1.6,
                label="Increase" if role == "positive" else "Decrease")
        ax.scatter(old, i, s=22, color=colors[1], zorder=3)
        ax.scatter(new, i, s=24, color=colors[0], zorder=3)
        for value, is_left in ((old, old <= new), (new, new < old)):
            ax.text(value, i - 0.22, f"{value/1000:.0f}k",
                    ha="right" if is_left else "left", va="bottom", fontsize=7)
    ax.set_yticks(y, countries)
    ax.invert_yaxis()
    ax.set_xlabel("GDP per capita (current US$)")
    ax.grid(axis="x", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    handles, labels = ax.get_legend_handles_labels()
    unique = dict(zip(labels, handles))
    from matplotlib.lines import Line2D
    unique["2019"] = Line2D([0], [0], marker="o", color="none", markerfacecolor=colors[0], markersize=5)
    unique["2009"] = Line2D([0], [0], marker="o", color="none", markerfacecolor=colors[1], markersize=5)
    ax.legend(unique.values(), unique.keys(), frameon=False, loc="lower center",
              bbox_to_anchor=(0.5, 1.02), ncol=4, fontsize=8)
    fig.subplots_adjust(left=0.20, right=0.97, bottom=0.10, top=0.80)
    return fig

if __name__ == "__main__":
    main()
