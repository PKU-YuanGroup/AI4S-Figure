"""Self-contained ridgeline chart case (yuankong-plot).

Data provenance: Origin template issue 012; Book153 / US Mean Temperature.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python ridge_line.py [--output output_stem]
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

CASE_NAME = "ridge_line"
ISSUE = 12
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
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize


def make_figure():
    df = validate_case(frame()[["Month", "Temperature"]], 1, 1)
    months = list(dict.fromkeys(df["Month"]))
    cmap = plt.get_cmap("viridis")
    norm = Normalize(vmin=-5, vmax=95)
    apply_rc_params("default", extra={"font.size": 8, "xtick.labelsize": 8, "ytick.labelsize": 8})
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    baselines = []
    x = np.linspace(-20, 110, 420)
    for i, month in enumerate(months):
        values = df.loc[df["Month"] == month, "Temperature"].to_numpy(dtype=float)
        density = gaussian_kde(values)(x)
        density = density / density.max() * 0.92
        baseline = (len(months) - 1 - i) * 0.62
        baselines.append(baseline)
        # density shape used as a clip path
        poly = ax.fill_between(x, baseline, baseline + density, facecolor="none", lw=0)
        clip_path = poly.get_paths()[0]
        # horizontal gradient coloured by the x temperature value
        grad = np.tile(np.linspace(x.min(), x.max(), 500), (2, 1))
        im = ax.imshow(grad, extent=[x.min(), x.max(), baseline, baseline + 0.95],
                       aspect="auto", cmap=cmap, norm=norm, zorder=1)
        im.set_clip_path(clip_path, transform=ax.transData)
        # top outline limited to the density support; light baseline underneath
        msk = density > density.max() * 0.005
        # same zorder as the fill: later ridges cover this outline where they overlap
        ax.plot(x[msk], baseline + density[msk], color="#333333", lw=0.7, zorder=1)
        support = x[msk]
        ax.plot([support.min(), support.max()], [baseline, baseline],
                color="#F2F2F2", lw=0.7, zorder=-1)
    ax.set_yticks(baselines, months)
    ax.set(xlim=(-20, 110), ylim=(-0.2, max(baselines) + 1.1))
    ax.grid(color="#F2F2F2", lw=0.6, zorder=-1)
    ax.set_axisbelow(True)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    sm = ScalarMappable(norm=norm, cmap=cmap)
    cbar = fig.colorbar(sm, ax=ax, pad=0.03)
    cbar.set_ticks(range(-5, 96, 10))
    fig.subplots_adjust(left=0.14, right=0.89, bottom=0.08, top=0.93)
    return fig

if __name__ == "__main__":
    main()
