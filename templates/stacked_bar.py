"""自包含案例：12 样本 8 类别的 100% 堆叠柱状图（调用 yuankong-plot 模块）。

复刻 GraphPad Prism 风格的相对丰度堆叠柱：
- 字体/回退：journal_formats.apply_rc_params；
- 版面尺寸：journal_formats.get_figsize；
- 颜色：目标图的蓝-白-红柔和渐变先 register_palette 登记，再 get_colors；
- 导出：journal_formats.export_figure，按 skill 默认 300 dpi RGB JPG。

数据由原图像素分析提取（柱内逐行中位数颜色 + 参考色有序分段），
每柱归一化至 1.0，已内置无需外部文件；默认导出系统临时目录。

目标图明确的视觉特征（四边 spine、y 轴 0-1、0.2 间隔、右侧外部图例、
加粗轴标题、图例 c-8 在上）作为指定样式显式保留。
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

LABELS = ["A0", "B0", "C0", "D0", "A1", "B1", "C1", "D1",
          "A2", "B2", "C2", "D2"]
CATS = ["c-1", "c-2", "c-3", "c-4", "c-5", "c-6", "c-7", "c-8"]

# 像素提取的相对丰度（行=样本，列=c-1..c-8），每柱和为 1.0
DATA = [
    [0.3814, 0.2222, 0.1592, 0.0962, 0.0630, 0.0398, 0.0249, 0.0133],
    [0.4113, 0.2488, 0.1609, 0.0929, 0.0481, 0.0216, 0.0133, 0.0033],
    [0.3781, 0.3615, 0.1045, 0.0713, 0.0398, 0.0249, 0.0149, 0.0050],
    [0.1824, 0.0879, 0.5771, 0.0365, 0.0531, 0.0282, 0.0199, 0.0149],
    [0.0365, 0.0614, 0.3217, 0.0995, 0.0232, 0.3814, 0.0464, 0.0299],
    [0.4229, 0.2355, 0.1575, 0.0846, 0.0431, 0.0299, 0.0166, 0.0100],
    [0.3234, 0.3134, 0.1542, 0.1294, 0.0365, 0.0232, 0.0166, 0.0033],
    [0.3516, 0.0630, 0.1857, 0.0415, 0.2786, 0.0315, 0.0348, 0.0133],
    [0.6534, 0.1725, 0.0829, 0.0415, 0.0249, 0.0149, 0.0083, 0.0017],
    [0.2836, 0.2206, 0.1758, 0.1343, 0.0862, 0.0547, 0.0299, 0.0149],
    [0.3997, 0.0962, 0.0431, 0.0398, 0.0896, 0.2985, 0.0216, 0.0116],
    [0.2703, 0.1990, 0.1526, 0.1343, 0.0862, 0.0647, 0.0498, 0.0431],
]

# 目标图填充色（自下而上 c-1..c-8）：登记为色卡后再取，不写未登记色值
FILL = (
    "#A7D2E3",  # c-1 蓝
    "#C3E4EB",
    "#ECF3F3",
    "#FEF2F2",
    "#FBEBEA",
    "#F3D6D4",
    "#F2B6B8",
    "#EA9692",  # c-8 红
)
register_palette(Palette("stacked-fill", FILL, "目标图蓝白红柔和堆叠色", False))


def make_figure():
    apply_rc_params("default")
    fig, ax = plt.subplots(
        figsize=get_figsize("default", "double"), layout="constrained"
    )

    colors = get_colors("stacked-fill", n=8)
    x = range(len(LABELS))
    bottoms = [0.0] * len(LABELS)
    handles = []
    for k in range(8):
        heights = [DATA[i][k] for i in range(len(LABELS))]
        bars = ax.bar(x, heights, width=0.67, bottom=bottoms,
                      color=colors[k], edgecolor="none", zorder=2)
        handles.append(bars)
        for i in range(len(LABELS)):
            bottoms[i] += heights[i]

    ax.set_xlim(-0.6, len(LABELS) - 0.4)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(list(x), LABELS)
    ax.yaxis.set_major_locator(MultipleLocator(0.2))

    # 目标图保留四边 spine（不关闭上/右）
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)

    ax.set_ylabel("Relative abundance (%)", fontweight="bold")

    # 图例放右侧外部，顺序反转为 c-8 在上、c-1 在下
    ax.legend(handles[::-1], CATS[::-1], frameon=False,
              loc="upper left", bbox_to_anchor=(1.02, 1.0))
    return fig, ax


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "stacked_bar"),
        help="输出路径（不含扩展名），默认系统临时目录",
    )
    args = parser.parse_args()

    # 契约门：样本×类别两个分类 + 非负丰度，组合唯一。
    rows = []
    for i, sample in enumerate(LABELS):
        for k, category in enumerate(CATS):
            rows.append({
                "Sample": sample,
                "Category": category,
                "Value": float(DATA[i][k]),
            })
    result = validate_input(pd.DataFrame(rows), get_contract("stacked_bar"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig, _ = make_figure()
    paths = export_figure(fig, "default", args.output)
    print("已导出:", paths[0])


if __name__ == "__main__":
    main()
