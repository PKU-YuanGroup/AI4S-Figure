"""Self-contained radial edge bundling with bubbles case (yuankong-plot).

Data provenance: Origin template issue 007; Book304 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python radial_bundle.py [--output output_stem]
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

CASE_NAME = "radial_bundle"
ISSUE = 7
PAYLOAD = "eNqNlstu00AUhl8FeW1VcS60ZZekaXpLUjkJt6oL07olok2qNJGQqr5BYYuEgB1iwwqxQCzgZUqBt2DO/Oe3J6ZpvPDRfIn/+c9cjy+8k8Hwxbn34MI7GJ1MT4emued1R9PxQez5Xi8aH8cTb9/3DqNJZP7a86ph0/zR6O6aX0mbvSqo3zO01ug7lLxpaT1032zWQofYS62x4/QCog40+2Z7Zw3UDF2dJbqDdsOeQ70+3Gumb+dNS4mfpcTP0tZu2yH2Wd+QXGQ+UqIO1O8qtcRdxpwSswYxFxBzATXDukOJgyVmBkoya7mjrXdm8rRUo4OlxL0zM4aOOwbJN30TxDxB1K21t53xgRKdJe4C0KyOawviGDbCh84MgugAogOIDiA6gNjnZth2epF30l5AHB+IfW5VWw5td9wVA3FVWlV3pUF0AFEHYp4griao10ef7abkIucgpfpGwyH6gegHoh+IfiDOPIizBOIuAD2troOMwvGzlPhZ4iyBEr+OOy+gRGcp0XXcEwBiL7vhE2cng9gLqNV4bCns9J05A9EdRB2I7krqDuIsgThLsjppnyDOtcxd+h+IDiD2KfOa7nIQ1xbEXkDMGkQ/EB1AnDPQrJ8dw/6l7w1Hh3G2MOzE0ZEozF+yJaNxPJyYRnf6bBwfD0ZD0w7ZaLw8G43l381TbfRGk+jklmKCaIrO5Pm96mk8HhxEhn+9evP7x+ubr19Mm42gtFTwy+YJlpcKaeVAfBSfT+Lx8F5jOh6dSX5/Pv68+fzJNEyEPDBS6SIoQ44CgrhYvkJ1oGpbABBvz95NvShKCUWa2yqkdSrKmF9/e5fJvWCk8kgjvda1mByp7d/3HzBjbBQpK1JmaxHiwqRLKi6p1tYAxIXaVdWuQovbFtFqZ4Zr1JnhljlcnS2tI6gKZj9l9FdZPVMPNPf1pK7nWWo7Y0UNaVFDXCyX5EuyXcoql1vD15hj9GJfwZPWJsTq+UCm+/r7Wyw0G5mlQpFCzGEoZiUJZd0mKGuIdrrdpb7KLPWyeuuhlILna5yXrr5OidzNvsaFdnZZ8aQVEXH+QfhvQ6AIIea4Oop69JIdoWXSxjvOX8Dzp9miamnMsY95jAI9R6hliIsvneyg5SvC15hzHzqrhCqnNXLxjbVC8xXIUWC0rM1fqGUur8rwFYU4bztV1EoPjJRCX2POYZYrGnBJNrTY5r4s8KT1HnH+MCs6yvsU8SP97jNjJ5UzI1Xd15hjLxX0QkpuJXxv6FfHolNX0dIr+3D/8vIfzyRDKQ=="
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
    nodes = validate_case(frame("nodes"), 3, 5, allow_negative=False)
    if not set(links["Source"]).union(links["Target"]).issubset(set(nodes["Leaf"])):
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
    colors = get_colors("pastel_06", n=len(regions))
    apply_rc_params("default", extra={"font.size": 7, "legend.fontsize": 7})
    fig, ax = plt.subplots(figsize=(8.0, 8.0))
    for _, edge in links.iterrows():
        a, b = position[edge["Source"]], position[edge["Target"]]
        source_region = nodes.loc[nodes["Leaf"] == edge["Source"], "Region"].iloc[0]
        color = colors[regions.index(source_region)]
        path = MplPath([(np.cos(a), np.sin(a)), (0, 0), (np.cos(b), np.sin(b))],
                    [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3])
        ax.add_patch(PathPatch(path, fill=False, color=color, lw=0.55, alpha=0.28))
    for i, region in enumerate(regions):
        indices = np.flatnonzero(nodes["Region"].to_numpy() == region)
        ax.add_patch(Wedge((0, 0), 1.10, np.rad2deg(angles[indices[0]] - step * 0.45),
                           np.rad2deg(angles[indices[-1]] + step * 0.45), width=0.05,
                           facecolor=colors[i], edgecolor="none"))
    totals = nodes["Total"].to_numpy(dtype=float)
    sizes = 8 + 8 * totals
    ax.scatter(np.cos(angles), np.sin(angles), s=sizes,
               c=[colors[regions.index(r)] for r in nodes["Region"]], alpha=0.72,
               edgecolors="white", linewidths=0.5, zorder=3)
    for leaf, angle in zip(nodes["Leaf"], angles):
        rotation = np.rad2deg(angle)
        ha = "left"
        if 90 < rotation < 270:
            rotation += 180
            ha = "right"
        ax.text(1.17 * np.cos(angle), 1.17 * np.sin(angle), leaf,
                rotation=rotation, rotation_mode="anchor", ha=ha, va="center", fontsize=6)
    ax.legend(handles=[Patch(facecolor=colors[i], label=r) for i, r in enumerate(regions)],
              frameon=False, loc="lower left")
    ax.set(xlim=(-1.35, 1.35), ylim=(-1.35, 1.35), aspect="equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.94)
    return fig

if __name__ == "__main__":
    main()
