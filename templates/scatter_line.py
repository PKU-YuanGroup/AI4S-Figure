"""Self-contained scatter with fitted line and bands case (yuankong-plot).

Data provenance: Origin template issue 022; Book1 / Sheet1 and FitLinearCurve1.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python scatter_line.py [--output output_stem]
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

CASE_NAME = "scatter_line"
ISSUE = 22
PAYLOAD = "eNptVMtqVEEQ/Ze7nlzq/XAnjhowghpBJbiI74AmohEX4r97uu+EEPDCQE9Vd1WdU6fqz/L96uLy+udy78/y/urrr2+XOJ4tr5fd8ga/k/N3H78ub3fLh/PrczjOaCX14t2RrK4hu+X4+R5+2FXYa3dkqyhl4PnLxzcOGQ9s5QzdLU/2Tza7ZSEA7OYj4nKyPzk4KkWHI00LKR68eLg5nFN8OKqd4djvbxzpjdy+tgkinb66v9mDiXizpw7HzYOwQoCjWJmRann86HSzJ7FudtKR4fT0EClzXIQDGADu6THAvf27Wz5dXP+Hukewou6ry08nV78Pp+OLz19wfPbj44fNOE7T+H96gd3JgkFOpWcNW2tXJmoPtTJQwTAlK6e1m0QSatRVwklVLV0knce1YO5EJA23DIsJihk39PazmYMi0qMzETplxINHLQINw9tZWzaRpWVqt9m4E3hXrVEioTQjMY4hJKnBYlvGbtG4/XKGByIL5Gugm5rQNaEa0xYH5J4WAkhrACfPcMmpKEjLWkKcJHpSFBJlJg1GoCOTmVaK2keQMkUc5BDSIppiYo3BM0jR6oFPVzeU0u74i7s+xegh1iStlVoQE65BEm6OkK6a0b7JHRXEXVJtVWauAlVGhe7NeE4eruBRlZpnKZQMXY42obs2hEtMLhWeVFHek2mEAmg0HYOWktvMmKGE229mHS0MAjXBGKQepgYDbWiTQWg8bznGTByWEmObWUc3iB3dSwaLs7RmQt4CzOCkDatLUI8HAq0B4wBXyDBjDHWQFNBIblMIyahyo3IQXDEHU1F5Nrew0rYmPCgYHSwTi0OioCy6w6mvyWBFGHUJRuVm/C1Gjx1Cy5nAQLs69gUkk8ZjhA11YkQwC9Cs5qxMoCrQVYqY2VvOsWXuSBVroUb7ZagTUzkXgnlH4s8AihmbZVBRoBs52LIat6oxk2AYIOPAhmGlGDYatMNkdnfNQOGwqUNdWjVzQ5FQgSdKxC0fJmVsCaysFCAxdCJXRXJhkDXuxexEY6cFsGJRyNATFtfff5YASIk="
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
    df = validate_case(frame("points"), 2, 1)
    fit = validate_case(frame("fit"), 6, 0, suffix="_fit")
    apply_rc_params("default", extra={"font.size": 9, "axes.labelsize": 11,
                                      "xtick.labelsize": 9, "ytick.labelsize": 9})
    fig, ax = plt.subplots(figsize=(7.0, 5.4))
    x = fit["X"].to_numpy(dtype=float)
    ax.fill_between(x, fit["PredLow"], fit["PredHigh"], color="#FADBD8", alpha=0.50, label="95% forecast band")
    ax.fill_between(x, fit["ConfLow"], fit["ConfHigh"], color="#F1948A", alpha=0.55, label="95% confidence band")
    ax.plot(x, fit["Fit"], color="#D96A6A", lw=1.2, label="Linear fitting")
    point_colors = palette("scatter_line_points", ["#708A36", "#7FA644"])
    ax.scatter(df["X"], df["Y"], s=48, c=df["Y"], cmap=cmap("scatter_point_scale", point_colors),
               edgecolors="#555555", linewidths=0.5, zorder=3)
    # KDK and YTG sit on nearly the same point, so offset their labels apart
    label_offsets = {"KDK": (9, 6), "YTG": (9, -13)}
    for _, row in df.iterrows():
        dx, dy = label_offsets.get(row["Label"], (7, 5))
        ax.annotate(row["Label"], (row["X"], row["Y"]), xytext=(dx, dy),
                    textcoords="offset points", fontsize=9)
    slope, intercept = np.polyfit(df["X"], df["Y"], 1)
    ax.text(0.756, 0.735, f"y = {slope:.3f}x {intercept:+.3f}", transform=ax.transAxes,
            ha="center", va="center", fontsize=18, fontstyle="italic")
    ax.set(xlabel="X-axis", ylabel="Y-axis")
    ax.legend(frameon=False, loc="lower left", fontsize=11)
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.11, top=0.97)
    return fig

if __name__ == "__main__":
    main()
