"""Self-contained clustered Sankey diagram case (yuankong-plot).

Data provenance: Origin template issue 029; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python sankey_diagram.py [--output output_stem]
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

CASE_NAME = "sankey_diagram"
ISSUE = 29
PAYLOAD = "eNp1zTEKg0AQheGryNSLxJmpvEAOkJBGthh0sFk1GLcK3t3FUnndg//B96d+SXmaf9R29Fry2jsFets6+lbGx1J2ioEG26xcysemb/KqKfHp8zma+hHDvTAsAoteC0OHocPQYegIdAQ6Ah2BjkJHoaPQ0YsT9wOOo32J"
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


from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch, Rectangle


def make_figure():
    df = validate_case(frame(), 1, 2, allow_negative=False, require_positive=True, unique=True)
    left_order = ["Sample 4", "Sample 1", "Sample 2", "Sample 3"]
    right_order = ["Gene 4", "Gene 1", "Gene 2", "Gene 3"]
    if set(df["Source"]) != set(left_order) or set(df["Target"]) != set(right_order):
        raise ValueError("Built-in layout expects four samples and four genes")
    colors = get_colors("pastel_02", n=len(left_order))
    source_colors = dict(zip(left_order, colors))
    grand_total = float(df["Value"].sum())
    usable = 0.86
    gap = (1.0 - usable) / 3

    def layout(order, side):
        result = {}
        top = 1.0
        for node in order:
            value = float(df.loc[df[side] == node, "Value"].sum())
            height = usable * value / grand_total
            result[node] = [top, top - height, 0.0]
            top = top - height - gap
        return result

    left = layout(left_order, "Source")
    right = layout(right_order, "Target")
    apply_rc_params("default", extra={"font.size": 8})
    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    for _, row in df.iterrows():
        source, target, value = row["Source"], row["Target"], float(row["Value"])
        width = usable * value / grand_total
        ls = left[source]
        rs = right[target]
        sy1 = ls[0] - ls[2]
        sy0 = sy1 - width
        ty1 = rs[0] - rs[2]
        ty0 = ty1 - width
        ls[2] += width
        rs[2] += width
        x0, x1, xm = 0.18, 0.82, 0.50
        vertices = [(x0, sy1), (xm, sy1), (xm, ty1), (x1, ty1),
                    (x1, ty0), (xm, ty0), (xm, sy0), (x0, sy0), (x0, sy1)]
        codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
                 MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4, MplPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MplPath(vertices, codes), facecolor=source_colors[source],
                               edgecolor="none", alpha=0.52))
    for node, (top, bottom, _) in left.items():
        ax.add_patch(Rectangle((0.165, bottom), 0.015, top - bottom,
                               facecolor=source_colors[node], edgecolor="#777777", lw=0.4))
        ax.text(0.15, (top + bottom) / 2, node, ha="right", va="center", fontsize=8)
    for i, node in enumerate(right_order):
        top, bottom, _ = right[node]
        ax.add_patch(Rectangle((0.82, bottom), 0.015, top - bottom,
                               facecolor=get_colors("quint_01", n=4)[i], edgecolor="#777777", lw=0.4))
        ax.text(0.85, (top + bottom) / 2, node, ha="left", va="center", fontsize=8)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.97)
    return fig

if __name__ == "__main__":
    main()
