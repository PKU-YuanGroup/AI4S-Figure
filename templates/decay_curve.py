"""自包含案例：四条归一化衰减曲线（调用 yuankong-plot skill 模块）。

演示如何不手写 rc_context 字体、ListedColormap 和 PNG 导出，全程调用 skill：
- 字体/回退/字号：journal_formats.apply_rc_params；
- 版面尺寸：journal_formats.get_figsize；
- 颜色：参考图四色先 color_palette.register_palette 登记，再 get_colors；
- 导出：journal_formats.export_figure，按 skill 默认 300 dpi RGB JPG。

数据点与 PCHIP 控制点为参考图目视估读、已内置，无需外部文件；科学分析前
须替换为实测值。该图明确的视觉特征（虚线、四类标记、主次刻度、加粗、
图内左中图例）作为指定样式显式保留。默认导出到系统临时目录，不在
templates 留图。
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

# 脚本位于 templates/，skill 模块位于同级的 scripts/
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# 目视估读的标记点（非原始观测）
X = np.array([-40, -20, 0, 10, 20, 30, 40, 50, 60], dtype=float)
POINTS = np.array([
    [1.00, .99, .96, .35, .185, .16, .13, .12, .11],
    [1.00, .99, .97, .54, .31, .24, .19, .165, .15],
    [1.00, .99, .98, .63, .45, .38, .29, .19, .11],
    [1.00, .99, .93, .62, .43, .38, .31, .28, .15],
])

# 目视估读的曲线控制点（与标记点分开，非拟合实验数据）
LINE_X = np.array([-40, -20, -10, 0, 5, 10, 15, 20, 30, 40, 50, 60], dtype=float)
LINES = np.array([
    [1.00, .98, .96, .84, .68, .46, .29, .21, .16, .13, .12, .11],
    [1.00, .98, .97, .89, .76, .59, .43, .33, .24, .19, .17, .15],
    [1.00, .99, .98, .91, .79, .64, .53, .45, .38, .29, .19, .11],
    [1.00, .99, .98, .89, .77, .64, .53, .44, .38, .31, .26, .15],
])

MARKERS = ("s", "o", "^", "v")

# 参考图四色：登记为色卡后再取
register_palette(
    Palette(
        "curve-fig",
        ("#000000", "#164c7c", "#79b2ce", "#addbdc"),
        "参考图四曲线颜色",
        False,
    )
)


def make_figure():
    """返回可编辑对象；不拟合任何统计模型。"""
    apply_rc_params("default")  # 英文 Times，含中文回退，基础字号走 skill
    fig, ax = plt.subplots(
        figsize=get_figsize("default", "double"), layout="constrained"
    )
    colors = get_colors("curve-fig", n=4)

    dense_x = np.linspace(X.min(), X.max(), 700)
    artists = []
    for i in range(4):
        smooth = PchipInterpolator(LINE_X, LINES[i])(dense_x)
        line, = ax.plot(
            dense_x, smooth, color=colors[i], linewidth=2.0,
            linestyle=(0, (1.4, 3.0)), dash_capstyle="round", label=str(i + 1),
        )
        markers, = ax.plot(
            X, POINTS[i], linestyle="none", marker=MARKERS[i],
            markersize=8, color=colors[i], markeredgewidth=0,
        )
        artists.append((line, markers))

    ax.set_xlim(-45, 70)
    ax.set_ylim(0, 1.1)
    ax.xaxis.set_major_locator(MultipleLocator(20))
    ax.xaxis.set_minor_locator(MultipleLocator(10))
    ax.yaxis.set_major_locator(MultipleLocator(.2))
    ax.yaxis.set_minor_locator(MultipleLocator(.1))

    ax.tick_params(which="major", direction="out", length=6, width=1.2)
    ax.tick_params(which="minor", direction="out", length=3.5, width=1.0)
    for label in (*ax.get_xticklabels(), *ax.get_yticklabels()):
        label.set_fontweight("bold")
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)

    ax.set_xlabel("Time", fontweight="bold")
    ax.set_ylabel("Normalized value", fontweight="bold")

    handles = [
        plt.Line2D(
            [], [], color=colors[i], linewidth=2.0,
            linestyle=(0, (1.4, 3.0)), dash_capstyle="round",
            marker=MARKERS[i], markersize=8, markeredgewidth=0,
        )
        for i in range(4)
    ]
    ax.legend(
        handles, ["1", "2", "3", "4"], frameon=False,
        loc="center left", bbox_to_anchor=(.05, .38),
        handlelength=2.5, handletextpad=.35, labelspacing=.4,
    )
    return fig, ax, artists


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "decay_curve"),
        help="输出路径（不含扩展名），默认系统临时目录",
    )
    args = parser.parse_args()

    # 渲染前契约门：把内置点数据整理成长表（连续 X + 序列分类 + 值）。
    rows = []
    for series_id in range(POINTS.shape[0]):
        for x_value, y_value in zip(X, POINTS[series_id]):
            rows.append({
                "Time": float(x_value),
                "Series": str(series_id + 1),
                "Value": float(y_value),
            })
    result = validate_input(pd.DataFrame(rows), get_contract("decay_curve"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig, _, _ = make_figure()
    paths = export_figure(fig, "default", args.output)
    print("已导出:", paths[0])


if __name__ == "__main__":
    main()
