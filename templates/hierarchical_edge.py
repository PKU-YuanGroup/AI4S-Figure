"""Self-contained hierarchical edge bundling case (yuankong-plot).

Data provenance: Origin template issue 003; Book207 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python hierarchical_edge.py [--output output_stem]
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

CASE_NAME = "hierarchical_edge"
ISSUE = 3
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


from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch, Wedge, Patch


def make_figure():
    links = validate_case(frame("links"), 0, 2)
    nodes = validate_case(frame("nodes"), 0, 6)
    leaves = set(nodes["Leaf"])
    if not set(links["Source"]).union(links["Target"]).issubset(leaves):
        raise ValueError("Some edge endpoints have no leaf metadata")
    regions = list(dict.fromkeys(nodes["Region"]))
    subregions = list(dict.fromkeys(nodes["Subregion"]))
    nodes = nodes.assign(_r=nodes["Region"].map({v: i for i, v in enumerate(regions)}),
                         _s=nodes["Subregion"].map({v: i for i, v in enumerate(subregions)}))
    nodes = nodes.sort_values(["_r", "_s"], kind="stable").reset_index(drop=True)
    n = len(nodes)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    step = 2 * np.pi / n
    position = dict(zip(nodes["Leaf"], angles))
    region_colors = get_colors("pastel_01", n=len(regions))
    trade_colors = palette("edge_trade", ["#3F7FBF", "#8E44AD"])
    trade_map = dict(zip(dict.fromkeys(nodes["Trade"]), trade_colors))
    apply_rc_params("default", extra={"font.size": 7, "legend.fontsize": 7})
    fig, ax = plt.subplots(figsize=(8.0, 8.0))
    for _, edge in links.iterrows():
        a, b = position[edge["Source"]], position[edge["Target"]]
        start = (np.cos(a), np.sin(a))
        end = (np.cos(b), np.sin(b))
        trade = nodes.loc[nodes["Leaf"] == edge["Source"], "Trade"].iloc[0]
        path = MplPath([start, (0, 0), end], [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3])
        ax.add_patch(PathPatch(path, fill=False, color=trade_map[trade], lw=0.35, alpha=0.20))
    for i, region in enumerate(regions):
        indices = np.flatnonzero(nodes["Region"].to_numpy() == region)
        theta1 = np.rad2deg(angles[indices[0]] - step * 0.45)
        theta2 = np.rad2deg(angles[indices[-1]] + step * 0.45)
        ax.add_patch(Wedge((0, 0), 1.10, theta1, theta2, width=0.055,
                           facecolor=region_colors[i], edgecolor="none"))
    ax.scatter(np.cos(angles), np.sin(angles), s=18,
               c=[region_colors[regions.index(r)] for r in nodes["Region"]], zorder=3)
    for leaf, region, angle in zip(nodes["Leaf"], nodes["Region"], angles):
        rotation = np.rad2deg(angle)
        ha = "left"
        if 90 < rotation < 270:
            rotation += 180
            ha = "right"
        ax.text(1.17 * np.cos(angle), 1.17 * np.sin(angle), leaf,
                rotation=rotation, rotation_mode="anchor", ha=ha, va="center", fontsize=5.5)
    region_handles = [Patch(facecolor=region_colors[i], label=r) for i, r in enumerate(regions)]
    trade_handles = [Patch(facecolor=trade_map[t], label=t) for t in trade_map]
    ax.legend(handles=region_handles + trade_handles, frameon=False, loc="lower left",
              bbox_to_anchor=(-0.02, -0.01), fontsize=6)
    ax.set(xlim=(-1.35, 1.35), ylim=(-1.35, 1.35), aspect="equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.94)
    return fig

if __name__ == "__main__":
    main()
