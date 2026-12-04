"""Self-contained dual-axis bar-line chart case (yuankong-plot).

Data provenance: Origin template issue 019; Book1 / Sheet1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python dual_axis.py [--output output_stem]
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

CASE_NAME = "dual_axis"
ISSUE = 19
PAYLOAD = "eNo1kbFuBCEMRP+FeoXWGNYmZb4hRaTVFqdcuuQiXZLqlH+PZ2ALBsTzeCx4pLevj9/P23d62tNrWtLz5S5jK7G93N9vVzkPJR1Lul5+LlG8S16XFmuLZRTJ9Vj2gmOsjt0hmn0LoHGWFYISX4fPgCpu0UNwMlotWxAklPXENEE0EC4KuCDFZaACF/JLP60+86wEQq1ilMJbHVwwOQzKrpjCKS1XuDi3suM2rikNNkFy1TPSWdCnDyGVmYzjw0gWB4OlQZTtfDC8B5+hoVhtdAsUDcj46HrO09fBtg6G7A1SZXQL0SwNzMYfBbPZDsw5Jv+JodMS0mbe/I1gnBBV3bLbcfz9A7fEekQ="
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
    df = validate_case(frame(), 5, 0, allow_negative=False)
    colors = palette("dual_axis_colors", ["#08262D", "#D8911A", "#D5A43A"])
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.2, 5.1))
    x = df["X"].to_numpy(dtype=float)
    ax.bar(x - 0.22, df["Bar1"], width=0.40, color=colors[0], label="Series 1")
    ax.bar(x + 0.22, df["Bar2"], width=0.40, color=colors[1], label="Series 2")
    ax.set(xlabel="X-axis", ylabel="Upward trend", ylim=(0, 100))
    ax.grid(axis="y", color="#E5E5E5", lw=0.6)
    ax.set_axisbelow(True)
    ax2 = ax.twinx()
    ax2.plot(x, df["Trend1"], color="black", lw=1.4, ls="--", label="Trend 1")
    ax2.plot(x, df["Trend2"], color=colors[2], lw=1.5, label="Trend 2")
    ax2.set(ylabel="Percent trend (%)", ylim=(50, 100))
    fig.subplots_adjust(left=0.11, right=0.89, bottom=0.11, top=0.91)
    return fig

if __name__ == "__main__":
    main()
