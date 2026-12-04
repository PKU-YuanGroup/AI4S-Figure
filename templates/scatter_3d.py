"""Self-contained 3D bubble scatter case (yuankong-plot).

Data provenance: Origin template issue 023; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python scatter_3d.py [--output output_stem]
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
from matplotlib.colors import LinearSegmentedColormap, Normalize
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, get_semantic_color, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "scatter_3d"
ISSUE = 23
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
    df = validate_case(frame(), 5, 0, allow_negative=False, require_positive=True)
    colors = cmap("scatter_3d_scale", ["#FDE725", "#4AC16D", "#26828E", "#463480", "#440154"])
    apply_rc_params("default", extra={"font.size": 8, "axes.labelsize": 9,
                                      "xtick.labelsize": 7, "ytick.labelsize": 7})
    fig = plt.figure(figsize=(8.0, 6.0))
    ax = fig.add_subplot(111, projection="3d")
    x = df["Gas Mileage"].to_numpy(dtype=float)
    y = df["0-60 mph"].to_numpy(dtype=float)
    z = df["Power"].to_numpy(dtype=float)
    engine = df["Engine Displacement"].to_numpy(dtype=float)
    norm = Normalize(vmin=30, vmax=165)
    sizes = 15 + 120 * (engine - engine.min()) / (engine.max() - engine.min())
    pts = ax.scatter(x, y, z, s=sizes, c=z, cmap=colors, norm=norm, alpha=0.74,
                     edgecolors="white", linewidths=0.55)
    # projections sit on the three visible box faces
    ax.scatter(x, y, np.full_like(z, 30), s=6, c=z, cmap=colors,
               norm=norm, alpha=0.55)
    # visible back walls: black on the minimum-Gas wall, teal on the minimum-0-60 wall
    ax.scatter(np.full_like(x, 10), y, z, s=7, c="#000000", alpha=0.85)
    ax.scatter(x, np.full_like(y, 5), z, s=7, c="#66A29B", alpha=0.85)
    ax.set(xlabel="Gas Mileage (mpg)", ylabel="0-60 mph (s)", zlabel="Power (kW)")
    ax.set_xlim(10, 40)
    ax.set_ylim(5, 25)
    ax.set_zlim(30, 180)
    ax.set_xticks(range(10, 41, 5))
    ax.set_yticks(range(5, 26, 5))
    ax.set_zticks([30, 40, 60, 80, 100, 120, 140, 160, 180])
    # transparent panes + bold black frame, light grid
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False
        pane.set_edgecolor((0, 0, 0, 1))
        pane.set_linewidth(1.6)
        pane.set_alpha(1)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis._axinfo["axisline"]["linewidth"] = 1.6
        axis._axinfo["axisline"]["color"] = "black"
    # internal grid stays light; the box frame is drawn explicitly below
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis._axinfo["grid"]["color"] = "#D2D2D2"
        axis._axinfo["grid"]["linewidth"] = 0.5
    # box frame: bold black outer silhouette only (6 edges); inner edges removed
    x0, x1, y0, y1, z0, z1 = 10, 40, 5, 25, 30, 180
    # each entry: (xs, ys, zs, is_outer)
    edges = [
        ([x0, x1], [y0, y0], [z0, z0], False),
        ([x0, x1], [y1, y1], [z0, z0], False),
        ([x0, x0], [y0, y1], [z0, z0], True),
        ([x1, x1], [y0, y1], [z0, z0], True),
        ([x0, x1], [y0, y0], [z1, z1], True),
        ([x0, x1], [y1, y1], [z1, z1], False),
        ([x0, x0], [y0, y1], [z1, z1], True),
        ([x1, x1], [y0, y1], [z1, z1], False),
        ([x0, x0], [y0, y0], [z0, z1], False),
        ([x1, x1], [y0, y0], [z0, z1], True),
        ([x0, x0], [y1, y1], [z0, z1], True),
        ([x1, x1], [y1, y1], [z0, z1], False),
    ]
    for ex, ey, ez, is_outer in edges:
        if is_outer:
            ax.plot(ex, ey, ez, color="black", linewidth=1.6)
    ax.set_proj_type("persp", focal_length=1.0)
    ax.view_init(elev=20, azim=54)
    cbar = fig.colorbar(pts, ax=ax, pad=0.08, shrink=0.72)
    cbar.set_ticks(range(30, 166, 15))
    cbar.ax.set_title("Power (kW)", fontsize=9, pad=8)
    fig.subplots_adjust(left=0.01, right=0.88, bottom=0.03, top=0.97)
    return fig

if __name__ == "__main__":
    main()
