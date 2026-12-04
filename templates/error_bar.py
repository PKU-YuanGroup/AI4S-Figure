"""Self-contained grouped bar with error bars case (yuankong-plot).

Data provenance: Origin template issue 015; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python error_bar.py [--output output_stem]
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
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, get_semantic_color, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "error_bar"
ISSUE = 15
PAYLOAD = "eNptkMsOgjAQRX/FzLohTFsKuvMBuDdxY1g0StygGNSFMf67HcQKgytIDvdw7zxhX1f30/kKsx0s7a081s0DBGzs6VKV7mVrqzs906apGygEHOzNuo93MPefTRCECqQIAzMtxI+UE0lAjYCLKCLGEY1EFgOZDmJHpO6TTkYRNCzSyqaOqJYsWTMiBvukk8X/Ir7Z5/8rJouIYJ90Mvkvor6Rz8yUzYx8s3Q8MzYs0spCf82MNUOBXbOsL9OBpmYRiygi6EjSynImM/40+bDZb0zOmklP1mwm+jXroSyhiGYRfzN3zeL1Bv/Opk0="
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
    df = validate_case(frame(), 2, 2, allow_negative=False, unique=True)
    categories = list(dict.fromkeys(df["Category"]))
    samples = list(dict.fromkeys(df["Sample"]))
    colors = palette("error_bar_colors", ["#F9CFE4", "#B6D8E7", "#B0B0DA"])
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 10, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(5.8, 4.9))
    width = 0.24
    cap_half = 0.09
    for i, sample in enumerate(samples):
        sub = df[df["Sample"] == sample].set_index("Category").reindex(categories)
        positions = np.arange(len(categories)) + (i - 1) * width
        vals = sub["Value"].to_numpy(dtype=float)
        err = sub["Error"].to_numpy(dtype=float)
        ax.bar(positions, vals, width=width, color=colors[i],
               edgecolor="none", label=sample)
        # 手动绘制仅向上的误差棒：竖线 + 顶端小帽，柱顶处不画横线
        ax.vlines(positions, vals, vals + err, color="#444444", lw=0.8, zorder=3)
        ax.hlines(vals + err, positions - cap_half, positions + cap_half,
                  color="#444444", lw=0.8, zorder=3)
    # 淡粉背景铺满整个绘图框架（axes 坐标 0~1）
    ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes,
                           color="#FEF0F6", zorder=-1))
    ax.set_xticks(range(len(categories)), categories)
    ax.set(ylabel="Value (mol/L)", ylim=(0, 6))
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=3)
    fig.subplots_adjust(left=0.13, right=0.97, bottom=0.18, top=0.95)
    return fig

if __name__ == "__main__":
    main()
