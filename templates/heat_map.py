"""Self-contained heat map case (yuankong-plot).

Data provenance: Origin template issue 014; Book387 / Corr. Coeff..
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python heat_map.py [--output output_stem]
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

CASE_NAME = "heat_map"
ISSUE = 14
PAYLOAD = "eNp9lLuSUzEMht/l1CFj3SU64A0oaHZS7ADdwhbsDgXDu6PYzpGzk5DiTOxflvzJkv5sX5+fXn/8/LW9f9g+P//eDtunvpF/vjw+vX7fToft2+PLY+oP20fI7Q/5gWM7HXKNc92OFgCGIRLILIpdpim/a0dyZGCERqSAHNwNuAwaakQLVYkgCjbtFrJHgPCUmTgDuIdY17U8hDV2EVNTkBiy7cdV+obvGzwCdCQ8b+A1QgFiAdNcZzhIiHBWkxZmLAXUvTUSMiV2RtJwocIZeoAnjmszwvTChTP8I5CHiWQyiM21ePp5wuIZ1+fiof/kHMvgJgKVHrhQUb81WqNwSx4CJnMsrItPV46ASA0TsrC6A8wso6g2CQZv89K268sr9bUvVNwD6FWdSDHx/bRT6bcBeBpc3lnqQDNTV6O8bvo08iLqBmhnZHFInIxYPOO6yzN1c4kCkvt1jbt+u1Bo6vcyznX+NoBMgwuxLg4xyy7bkcCFhWcz2+6RC2kcWEtPh4vrXsQoqGFgV9UdxaT3q4RLv5FzWaLfBNBpcCG23R0V0HRfPDamUyYfQBEhspXyxZbxMC24ZW2RNFBWSaalm6xXMjrk66YTyZ8VkY26bAbAECMSRzF1HVVAzDxrIZr70lbjeGbTFT37PQcY4/Jk43pQiPa2r3xOC3bQxnl9N6a1DocBSrp2d6TMwNmuAL1n0XLcBOWrtnOacEEcukSymXiT1jhDFOII0FLJ+euSjZ3xoxh9JFCcoonzuYltGfD+ZnL0tcbp9PcfLYZtBw=="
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
    df = validate_case(frame(), 1, 2, unique=True)
    rows = list(dict.fromkeys(df["Row"]))
    columns = list(dict.fromkeys(df["Column"]))
    matrix = df.pivot(index="Row", columns="Column", values="Value").reindex(index=rows, columns=columns)
    colors = cmap("heat_map_scale", ["#440154", "#463480", "#365C8D", "#26828E",
                                      "#4AC16D", "#A0DA39", "#FDE725"])
    apply_rc_params("default", extra={"font.size": 9, "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    image = ax.imshow(matrix.to_numpy(dtype=float), cmap=colors, aspect="auto")
    ax.set_xticks(range(len(columns)), columns)
    ax.set_yticks(range(len(rows)), rows)
    ax.set(xlabel="x-axis", ylabel="y-axis")
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.colorbar(image, ax=ax, pad=0.04)
    fig.subplots_adjust(left=0.12, right=0.88, bottom=0.10, top=0.91)
    return fig

if __name__ == "__main__":
    main()
