"""Self-contained marginal distribution scatter case (yuankong-plot).

Data provenance: Origin template issue 009; Book10 / automobile.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python marginal_scatter.py [--output output_stem]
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

CASE_NAME = "marginal_scatter"
ISSUE = 9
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


from scipy.stats import gaussian_kde


def make_figure():
    df = validate_case(frame(), 2, 1, allow_negative=False, require_positive=True)
    periods = list(dict.fromkeys(df["Period"]))
    period_colors = {
        "1992 - 1995": "#F5133F",
        "1996 - 1999": "#2570F7",
        "2000 - 2004": "#0BB74F",
    }
    colors = [period_colors[p] for p in periods]
    apply_rc_params("default", extra={"font.size": 8, "axes.labelsize": 10,
                                      "xtick.labelsize": 8, "ytick.labelsize": 8})
    fig = plt.figure(figsize=(7.4, 6.0))
    grid = fig.add_gridspec(2, 2, width_ratios=(4.6, 1.2), height_ratios=(1.2, 4.6),
                            hspace=0.04, wspace=0.04)
    ax = fig.add_subplot(grid[1, 0])
    top = fig.add_subplot(grid[0, 0], sharex=ax)
    right = fig.add_subplot(grid[1, 1], sharey=ax)
    for i, period in enumerate(periods):
        sub = df[df["Period"] == period]
        x = sub["Power"].to_numpy(dtype=float)
        y = sub["Weight"].to_numpy(dtype=float)
        ax.scatter(x, y, s=18, color=colors[i], alpha=0.72, edgecolors="none", label=period)
        gx = np.linspace(df["Power"].min(), df["Power"].max(), 240)
        gy = np.linspace(df["Weight"].min(), df["Weight"].max(), 240)
        dx = gaussian_kde(x)(gx)
        dy = gaussian_kde(y)(gy)
        top.plot(gx, dx, color=colors[i], lw=1.0)
        top.fill_between(gx, 0, dx, color=colors[i], alpha=0.25)
        right.plot(dy, gy, color=colors[i], lw=1.0)
        right.fill_betweenx(gy, 0, dy, color=colors[i], alpha=0.25)
    ax.set(xlabel="功率 (kW)", ylabel="重量 (kg)")
    ax.grid(True, color="#E7E7E7", lw=0.5)
    ax.legend(frameon=True, edgecolor="#888888", fontsize=7, loc="lower right")
    top.tick_params(labelbottom=False, length=0)
    right.tick_params(labelleft=False, length=0)
    top.set_yticks([])
    right.set_xticks([])
    for a in (top, right):
        for spine in a.spines.values():
            spine.set_visible(False)
    fig.subplots_adjust(left=0.11, right=0.97, bottom=0.10, top=0.97)
    return fig

if __name__ == "__main__":
    main()
