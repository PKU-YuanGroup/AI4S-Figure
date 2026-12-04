"""Self-contained 3D wall chart case (yuankong-plot).

Data provenance: Origin template issue 037; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python wall_3d.py [--output output_stem]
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

CASE_NAME = "wall_3d"
ISSUE = 37
PAYLOAD = "eNpt0D1OxDAUReGtINfRaOL348BGQKAUEZQBCqBC7B0zkcHPhyLNiW19up/p8XX/eH55SzcP6Xbb9zSlu/rdp3VKT9v7Vvvx42pO03w6/3zr9JfyJVmfpKYcT2lNEpMxeU0aU6nJ4vPLJS19uq6pnKRP87m2pXssk58Pfo5JmEZ+bnzr08jP5Gfyc+OHU+AL+dLW9z6NfCFfGj9cHPlCvpAvjT8H6shX8pXrK/lKvpKv5Cv5Sr5yff2Hb+Qb1zfyjXw7+NotZuQb+Ua+NX6kjnwn37m+k+/kO9d38p18J98PvscEfiG/NL70aeQX8ktbP1wc+YX8Qn5p/HDql79+fQPJkkrB"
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


from mpl_toolkits.mplot3d.art3d import PolyCollection


def make_figure():
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from matplotlib.cm import ScalarMappable

    df = validate_case(frame(), 2, 1, allow_negative=False, require_positive=True)
    walls = list(dict.fromkeys(df["Wall"]))
    # Wall 1..7 colors sampled from the reference colorbar (yellow -> purple)
    wall_colors = ["#FEF392", "#B5E6AC", "#9ADBBC", "#92C1C6",
                   "#98B3C6", "#9EA4C4", "#A280AA"]
    mark_x = [2, 5, 9]

    apply_rc_params("default", extra={"font.size": 8, "axes.labelsize": 10,
                                      "xtick.labelsize": 8, "ytick.labelsize": 8})
    fig = plt.figure(figsize=(8.6, 6.2))
    ax = fig.add_subplot(111, projection="3d")

    for i, wall in enumerate(walls):
        sub = df[df["Wall"] == wall].sort_values("X")
        x = sub["X"].to_numpy(dtype=float)
        h = sub["Z"].to_numpy(dtype=float)  # data height -> physical Z (vertical)
        wc = wall_colors[i]
        # wall in the physical X-Z plane, placed at physical y = i+1
        verts = [[(x[0], 0), *zip(x, h), (x[-1], 0)]]
        poly = PolyCollection(verts, facecolors=[wc], edgecolors=[wc], alpha=0.65)
        ax.add_collection3d(poly, zs=i + 1, zdir="y")
        ax.scatter(x, np.full_like(x, i + 1), h, color=wc, s=38,
                   edgecolors="#333333", linewidth=0.5, depthshade=True)

    # dashed guide lines and value labels at X = 2, 5, 9 across all walls
    for xm in mark_x:
        hs = []
        for i in range(len(walls)):
            sub = df[(df["Wall"] == walls[i]) & (df["X"] == xm)]
            hv = float(sub["Z"].iloc[0])
            hs.append(hv)
            ax.text(xm, i + 1, hv + 0.3, f"{hv:g}", fontsize=8,
                    ha="center", va="bottom")
        ax.plot([xm] * len(walls), np.arange(1, len(walls) + 1), hs,
                ls="--", lw=0.9, color="#444444")

    # physical z carries height but is labeled Y; physical y carries the wall
    # index but is labeled Z, matching the reference naming.
    ax.set(xlabel="X-axis", ylabel="Z-axis", zlabel="Y-axis")
    ax.set_xticks(np.arange(1, 11), [str(i) for i in range(1, 11)])
    ax.set_yticks(list(range(1, len(walls) + 1)),
                  [str(i) for i in range(1, len(walls) + 1)])
    ax.set(xlim=(10.5, 0.5), ylim=(0.5, len(walls) + 0.5), zlim=(0, 9))
    ax.view_init(elev=26, azim=-56)

    cmap7 = ListedColormap(wall_colors)
    norm = BoundaryNorm(np.arange(0.5, len(walls) + 1, 1), len(walls))
    sm = ScalarMappable(cmap=cmap7, norm=norm)
    cbar = fig.colorbar(sm, ax=ax, ticks=np.arange(1, len(walls) + 1),
                        shrink=0.78, pad=0.10)
    cbar.ax.tick_params(labelsize=8)

    fig.subplots_adjust(left=0.02, right=0.90, bottom=0.05, top=0.98)
    return fig

if __name__ == "__main__":
    main()
