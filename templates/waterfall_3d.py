"""Self-contained 3D waterfall chart case (yuankong-plot).

Data provenance: Origin template issue 008; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python waterfall_3d.py [--output output_stem]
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

CASE_NAME = "waterfall_3d"
ISSUE = 8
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


from mpl_toolkits.mplot3d.art3d import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def make_figure():
    df = validate_case(frame(), 2, 1)
    samples = list(dict.fromkeys(df["Sample"]))
    # sample fill colors sampled from the reference (red -> teal -> green -> yellow -> purple)
    sample_colors = ["#E4846C", "#84CCB4", "#CCD89C", "#F0D890", "#C0A8CC"]
    # background planes
    wall_cyan, wall_yellow, floor_gray = "#E4F6F6", "#FCFCD8", "#EAEAEA"

    # physical x = Time, physical y = Sample (Frequency), physical z = Intensity
    x_lo, x_hi = 0.0, 12.5
    y_lo, y_hi = 0.0, float(len(samples))
    z_lo, z_hi = -20.0, 140.0

    apply_rc_params("default", extra={"font.size": 8, "axes.labelsize": 10,
                                      "xtick.labelsize": 8, "ytick.labelsize": 8})
    fig = plt.figure(figsize=(8.6, 6.4))
    ax = fig.add_subplot(111, projection="3d")

    # background planes: x=min vertical (cyan), z=max top (yellow), z=min floor (gray)
    bg = [
        [(x_lo, y_lo, z_lo), (x_lo, y_hi, z_lo), (x_lo, y_hi, z_hi), (x_lo, y_lo, z_hi)],
        [(x_lo, y_lo, z_hi), (x_hi, y_lo, z_hi), (x_hi, y_hi, z_hi), (x_lo, y_hi, z_hi)],
        [(x_lo, y_lo, z_lo), (x_hi, y_lo, z_lo), (x_hi, y_hi, z_lo), (x_lo, y_hi, z_lo)],
    ]
    bg_colors = [wall_cyan, wall_yellow, floor_gray]
    bg_alpha = [0.9, 0.9, 0.9]
    for faces, fc, al in zip(bg, bg_colors, bg_alpha):
        ax.add_collection3d(Poly3DCollection([faces], facecolors=[fc],
                                             edgecolors=["#CCCCCC"],
                                             linewidths=0.5, alpha=al))

    for i, sample in enumerate(samples):
        sy = i + 1  # sample y position 1..5
        sub = df[df["Sample"] == sample].sort_values("Time")
        x = sub["Time"].to_numpy(dtype=float)
        z = sub["Intensity"].to_numpy(dtype=float)
        sc = sample_colors[i]
        verts3d = [(x[0], sy, 0.0), *[(xi, sy, zi) for xi, zi in zip(x, z)],
                   (x[-1], sy, 0.0)]
        ax.add_collection3d(Poly3DCollection(
            [verts3d], facecolors=[sc], edgecolors=[sc],
            linewidths=0.7, alpha=1.0))

    ax.set(xlabel="Time (sec)", ylabel="Frequency (Hz)", zlabel="Intensity")
    ax.set_yticks(list(range(1, len(samples) + 1)), samples)
    ax.set_xticks(list(range(1, 13)))
    ax.set(xlim=(x_lo, x_hi), ylim=(y_lo, y_hi), zlim=(z_lo, z_hi))
    # no y inversion: Sample 1 (y=1) is naturally nearest; move Intensity (z) to left edge
    ax.zaxis.set_ticks_position("lower")
    ax.zaxis.set_label_position("lower")
    # camera calibrated to the reference frame (perspective), box aspect matches its on-screen shape
    ax.set_box_aspect((1, 3, 0.45))
    ax.set_proj_type("persp", focal_length=0.5)
    ax.view_init(elev=10, azim=-81.2)
    # hide the default panes since background planes are drawn explicitly
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor((1, 1, 1, 0))
        pane.set_edgecolor((0.5, 0.5, 0.5, 0.4))
    fig.subplots_adjust(left=0.02, right=0.96, bottom=0.04, top=0.98)
    return fig

if __name__ == "__main__":
    main()
