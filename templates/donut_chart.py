"""Self-contained chipped multi-ring doughnut case (yuankong-plot).

Data provenance: Origin template issue 034; Book10 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python donut_chart.py [--output output_stem]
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

CASE_NAME = "donut_chart"
ISSUE = 34
PAYLOAD = "eNpd0EkKwkAQheG71Lp59Dx4CkFwQLIIGlDQCFFX4t0tQwZSq4a/i6+HD50et/e9fdLqSNume14fLSk6NHXHy+ZSdw1Vis71q+aJI+2u7X7NO1abQMoY5Er1NU0xavg41AwzD0cUO3Sjp+xQxulRjqQSYlnKHING8lKO/TVcETJn65GDoBnzSGlJ/2OATZLmXuC8kLm6BC3lzAcii0tzdGWeneS8eOEoc/Vp/rxRLvxCZLOUOToH66TMPUJLmWuIMLmqvj+7y3Wo"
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


from matplotlib.patches import Wedge


def make_figure():
    df = validate_case(frame(), 1, 2, allow_negative=False, require_positive=True)
    years = list(dict.fromkeys(df["Year"]))
    versions = list(dict.fromkeys(df["Version"]))
    colors = get_colors("pastel_06", n=len(versions))
    apply_rc_params("default", extra={"font.size": 8, "legend.fontsize": 8})
    fig, ax = plt.subplots(figsize=(6.6, 6.0))
    for i, year in enumerate(reversed(years)):
        radius = 1.0 - i * 0.115
        width = 0.105
        start = 92.0
        cumulative = 0.0
        sub = df[df["Year"] == year].set_index("Version")
        for j, version in enumerate(versions):
            value = float(sub.loc[version, "Share"])
            angle = value * 3.60
            wedge = Wedge((0, 0), radius, start - cumulative - angle, start - cumulative,
                          width=width, facecolor=colors[j], edgecolor="white", lw=0.6)
            ax.add_patch(wedge)
            if value >= 4.0:
                theta = np.deg2rad(start - cumulative - angle / 2)
                ax.text((radius - width / 2) * np.cos(theta), (radius - width / 2) * np.sin(theta),
                        f"{value:.1f}%", ha="center", va="center", fontsize=6, rotation=0)
            cumulative += angle
        theta = np.deg2rad(start - cumulative - 5)
        ax.text((radius - width / 2) * np.cos(theta), (radius - width / 2) * np.sin(theta), year,
                ha="center", va="center", fontsize=7)
    ax.legend(versions, loc="center", frameon=False)
    ax.set(xlim=(-1.08, 1.08), ylim=(-1.08, 1.08), aspect="equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.91)
    return fig

if __name__ == "__main__":
    main()
