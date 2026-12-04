"""自包含案例：四样本浅蓝渐变柱状图（调用 yuankong-plot skill 模块）。

演示如何不手写 rcParams、像素级坐标和未登记色值，全程调用 skill：
- 字体/回退：journal_formats.apply_rc_params；
- 版面尺寸：journal_formats.get_figsize；
- 颜色：目标图的浅蓝渐变先用 color_palette.register_palette 登记，再 get_colors；
- 导出：journal_formats.export_figure，按 skill 默认 300 dpi RGB JPG。

本图明确的视觉特征（四边 spine、y 轴次刻度、加粗轴标题、右上角图例）作为
指定样式显式保留，不被 skill 默认（只留左/下、Okabe-Ito 色）覆盖。

Input contract（输入契约，不规定具体列名，只规定结构）
------------------------------------------------------
- 字段结构：恰好 1 个分类列 + 1 个数值列，无时间列；
- dtype 要求：数值列非 NaN/Inf，分类列至少 1 个水平；
- 数据假设：允许负值，负值柱以零基线反向绘制并在图注说明；
- 不支持的输入：数值列或分类列数量不符即硬报错，不静默猜测；
- 字段映射：内置数据按角色映射，换数据时由 chart_selector 按 dtype 识别。
运行前用 chart_selector.validate_input 校验，不通过则终止。

数据已内置，无需外部文件；默认导出到系统临时目录，不在 templates 留图。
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
import pandas as pd

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# 内置样例数据（原 xlsx 读值）
LABELS = ["Sample 1", "Sample 2", "Sample 3", "Sample 4"]
VALUES = [18, 24, 21, 16]
X_TITLE = "Sample number"
Y_TITLE = "Absolute number of indicated cells"

# 目标图的填充与边框色：登记为色卡后再取，不在绘图处写未登记色值
FILL = ("#ebf2fb", "#dde9f3", "#cbddf0", "#bcc3dc")
EDGE = ("#e3ebf3", "#d0dcf0", "#aac1db", "#9a9fc9")

register_palette(Palette("recreate-fill", FILL, "目标图浅蓝渐变填充", False))
register_palette(Palette("recreate-edge", EDGE, "目标图柱边框", False))


def make_figure():
    apply_rc_params("default")  # 英文 Times New Roman，含中文回退
    fig, ax = plt.subplots(
        figsize=get_figsize("default", "double"), layout="constrained"
    )

    fills = get_colors("recreate-fill", n=4)
    edges = get_colors("recreate-edge", n=4)
    bars = ax.bar(
        range(4), VALUES, width=0.6,
        color=fills, edgecolor=edges, linewidth=1.5, zorder=2,
    )

    ax.set_xlim(-0.5, 3.5)
    ax.set_ylim(0, 30)
    ax.set_xticks(range(4), LABELS)
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_minor_locator(MultipleLocator(2.5))

    # 目标图保留四边 spine（不关闭上/右），统一线宽
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)

    ax.set_xlabel(X_TITLE, fontweight="bold")
    ax.set_ylabel(Y_TITLE, fontweight="bold")
    ax.legend(bars, LABELS, frameon=False, loc="upper right")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "bar_chart"),
        help="输出路径（不含扩展名），默认系统临时目录",
    )
    args = parser.parse_args()

    # 渲染前契约校验：内置数据构造 DataFrame，按角色而非列位置映射。
    df = pd.DataFrame({X_TITLE: LABELS, Y_TITLE: VALUES})
    result = validate_input(df, get_contract("bar_chart"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)
    print("字段映射:", result.field_mapping)

    fig = make_figure()
    paths = export_figure(fig, "default", args.output)
    print("已导出:", paths[0])


if __name__ == "__main__":
    main()
