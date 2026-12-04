"""Self-contained grouped box chart case (yuankong-plot).

Data provenance: Origin template issue 025; Book5 / CC.MI.
Data are embedded from the source Book, not digitized from the image.
The plotting table is validated before rendering; no source file is needed.
Replace DATA / frame() inputs to reuse the structure with new data.

Usage: python grouped_box.py [--output output_stem]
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
from scipy.stats import gaussian_kde
import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import pastel_palette  # noqa: F401
import quint_palette  # noqa: F401
from chart_selector import InputContract, register_contract, validate_input
from color_palette import Palette, get_colors, get_semantic_color, register_palette
from journal_formats import apply_rc_params, export_figure

CASE_NAME = "grouped_box"
ISSUE = 25
PAYLOAD = "eNptWD2PXDcM/CvB1oYgfopMawRBClcB0gRXGPEhKWK7iF0F+e8Z7eFud9+87sCno8jRaDjafy9/fP37++cv/1x+/P3y6/Ofn5+/fLu8u3x4/vbX10/447ePf39/vjy9u3z6+O0j1mDRTz//IPjy/v3lnXvokOlP7x7jqa0jlhzjMmsV/oE/iFqOMqUPZubDpI4fVqSOWbR1ifvwWJSos8cS2qBmI782tYAehgTFfXWNpbSvVc8xNTmPrzGTOu4orHfqS63WkKL6vXUNa+7Xw4bzvii9dKRRoujlozWo0Kk+cG4E9Mx9lpTHNGToMopHyZAWztOGBijPWtPGKgYokb+mMRBLTut3Q53ODJLCwTvjoMiTSQfgifrxkfsFQ6WJELoc9Z8QRQz198nd0DmEiSi6eijfAJs+gQPljwJBiwnUthL9nhBUeqQnx2fgSjIOtdaIB/g//LLLAWwz6hh35B/9CM+Oy5yK/IsSpUviHPMYbzOsd1puE/A77dvhx9Pd4XDDdSkqxyABRzSv5c+0oUnpr7IRXKUtrRN01tygSVB6WSMnVak7y3ROnnNoGWO50O1MzpP4hxVCiQTVizA6ijstDLLitMBByqOFuD9y8+VQPI46/0IGr+FCKGeB+3NxwyDJaIYz5uZIMhCCMTL5VHwaxDAprrMFQyQYH8W+fOjeDU1dJ/AoJJK3bZBKg9qSVEikMwkFM6Gc4cyM4c7lSwfIGZwfMyRPyOkgc934o7dxjfXJ8Z6OUVHHeEMWIA19jKOvBp+X0gdziJJXHD+snlusnHZoHIwHxW3BWBh3UBtp50q9UKndkHvLE5FAjvKkGQid1EDuoRlysn5iqCnlBw8F8kN5IiDmMeMEoMTUaUZu2r7zwhvDzlQyQIGp2dywBtS2g44sJwD14iOuhW2T9l21bc5ioBPTBZ6MGu4C5ZLWY2gagGBAE4AG12mmODCn9QrOQUGZuor1J3ELKGsxUQxMHN4UD30Q1ls5uJHF5fQswHPCK4fwVdGxuACefMxzvdmxzcmUY9wUSlOL4tBnuCLrPn7obQMtaQP3BfxXHuMrtjt8vJAvkoJJFZPW5yoAoYvyz7lwIbmBPd3vXODbegHN7+by2/q169fkPLDDsaiv2Ms5rPt4lxS1m9Af7E3lKK6XlVKe3q+LpnZl2402hq2ug4fh8bl1jNZHIo/wuUfiNdKruC+YQGuuv0B/aA3Vc+XbPKnHYTK53UT6TqZbw/NGCK+/ekyO+5bJTIYHbFPqKjY3mQuKkYlLcXLm0LwQrh5PC5CB8/jWjNsh+utd98A4DQoLuHO7Wa9hvCd7P2g43tD+WpQHnmI72Nt0fPswpba9Oolvi3+zY357cqx7dr7Ga19GnZTIOzCW2zkOdupNDP1t2iEuHF12r2H+9lC7ahXBqQIyqBJAKXDs2twujhbsYRygSXB7Rok8oBlZcQIPvH9TofAIaMs5PhFvLrQsH16It3rAZgZNNzwnMGwwlxGcEfCYZ8WD5KVykqbuvdsbCHgyDqkTcDDwS5jkvQfpdGZnglOT9rUFpYpmNk/dTqP5tmAQxSMML8oJ5yNZxzheCn7c92WiNUzy3Wh8/QB/DAkOpfh0sOexsavEFybOCtp47Um0ZtPG24TfvUX8XoJFqB5IMA5GghoLmGczyoOhCFYtqj/27yaWVI7OUxhggmOkMAx7sLuelJPbIHCe/cSyJhgUbyNMCqpnJWCuJjjxsMbTKylPXH+Po3AmfJguOvaAEcaL7ORU8LJY6dzW9gFF7crLgKWuzODLm9Lo/llgOpWjsK7weYymQ5JsMjkhwCZMfhcfTmH4qf2TT3KVskGQp6f//gdW4Z8X"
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


SEG_COLORS = ("#78B4D8", "#A8D8B4", "#B484A8")
EDGE = "#444444"
DOT_COLORS = ("#54A8CC", "#9CCCA8", "#C090B4")
BAR_H = 0.05  # 顶/底栏高度（figure 坐标）


def make_figure():
    df = validate_case(frame(), 1, 2, allow_negative=False, require_positive=True)
    segments = list(dict.fromkeys(df["Segment"]))
    methods = list(dict.fromkeys(df["Method"]))
    apply_rc_params("default", extra={"font.family": "serif",
                                      "font.serif": ["Times New Roman"],
                                      "mathtext.fontset": "stix",
                                      "font.size": 10, "axes.labelsize": 13,
                                      "xtick.labelsize": 10, "ytick.labelsize": 11})
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.20, top=0.88)
    rng = np.random.default_rng(20260327)
    positions = []

    for i, segment in enumerate(segments):
        face = SEG_COLORS[i]
        for j, method in enumerate(methods):
            values = df.loc[(df["Segment"] == segment) & (df["Method"] == method),
                            "Value"].to_numpy(dtype=float)
            pos = i + (j - 0.5) * 0.34
            positions.append((pos, method))

            # 1) 空心小提琴核密度轮廓：仅画箱线左侧一条曲线
            kde = gaussian_kde(values)
            ygrid = np.linspace(0.0, values.max() * 1.08, 240)
            dens = kde(ygrid)
            offset = 0.26 * dens / dens.max()
            ax.plot(pos - offset, ygrid, color=EDGE, lw=1.1, zorder=2)

            # 2) 窄箱线：填充色 + 白色中位线 + 白色均值方块，不画离群点
            ax.boxplot(
                [values], positions=[pos], widths=0.11, patch_artist=True,
                showmeans=True, zorder=3,
                boxprops={"facecolor": face, "edgecolor": EDGE,
                          "linewidth": 0.9, "zorder": 3},
                medianprops={"color": "white", "linewidth": 1.2, "zorder": 4},
                meanprops={"marker": "s", "markerfacecolor": "white",
                           "markeredgecolor": "white", "markersize": 5, "zorder": 5},
                whiskerprops={"color": EDGE, "linewidth": 0.8, "zorder": 3},
                capprops={"color": EDGE, "linewidth": 0.8, "zorder": 3},
                flierprops={"marker": "", "markeredgewidth": 0},
            )

            # 3) 小的彩色抖动散点（三色）
            jitter = rng.uniform(-0.05, 0.05, len(values))
            dot_pick = [DOT_COLORS[k] for k in rng.integers(0, len(DOT_COLORS), len(values))]
            ax.scatter(np.full(len(values), pos) + jitter, values, s=12,
                       c=dot_pick, edgecolors="none", zorder=5)

    # 分段竖线（三个 Segment 之间）
    for xb in (0.5, 1.5):
        ax.axvline(xb, color=EDGE, lw=0.8, zorder=1)

    ax.set_xlim(-0.55, 2.55)
    ax.set_ylim(0, 20000)
    ax.set_yticks([0, 5000, 10000, 15000, 20000])
    from matplotlib.ticker import FixedFormatter
    ax.yaxis.set_major_formatter(FixedFormatter(
        ["0.0", "5.0\u00d710\u00b3", "1.0\u00d710\u2074",
         "1.5\u00d710\u2074", "2.0\u00d710\u2074"]))
    ax.set_ylabel("Y-axis")
    ax.set_xticks([])
    for spine in ax.spines.values():
        spine.set_color(EDGE)
        spine.set_linewidth(0.9)

    # 需要一次 draw 才能把数据坐标映射到 figure 坐标
    fig.canvas.draw()
    box = ax.get_position()

    def x_to_fig(x):
        disp = ax.transData.transform((x, 0))
        return fig.transFigure.inverted().transform(disp)[0]

    # 顶部连续灰栏 + Segment 名
    fig.add_artist(Rectangle((box.x0, box.y1), box.width, BAR_H,
                             transform=fig.transFigure, facecolor="#DCDCDC",
                             edgecolor=EDGE, linewidth=1.0, zorder=0))
    for i, segment in enumerate(segments):
        fig.text(x_to_fig(i), box.y1 + BAR_H / 2, segment,
                 ha="center", va="center", fontsize=11)

    # 底部 6 个等宽独立灰格（紧密填满绘图宽度）+ Method 名
    cell_w = box.width / len(positions)
    for k, (pos, method) in enumerate(positions):
        xleft = box.x0 + k * cell_w
        fig.add_artist(Rectangle((xleft, box.y0 - BAR_H), cell_w, BAR_H,
                                 transform=fig.transFigure, facecolor="#DCDCDC",
                                 edgecolor=EDGE, linewidth=1.0, zorder=0))
        fig.text(xleft + cell_w / 2, box.y0 - BAR_H / 2, method,
                 ha="center", va="center", fontsize=11)

    # X-axis 标签：最底部居中（格子下方）
    fig.text((box.x0 + box.x1) / 2, box.y0 - BAR_H - 0.045, "X-axis",
             ha="center", va="center", fontsize=13)
    return fig

if __name__ == "__main__":
    main()
