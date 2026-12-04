"""自包含案例：箱线散点图（Box-and-whisker Plot，调用 yuankong-plot 模块）。

复现论文插图模板 053 期的箱线散点图：六个分类变量的五数概括箱体
（最小值、Q1、中位数、Q3、最大值）叠加横向抖动的空心散点，箱内以
深色小方块标记均值，须帽上方标注分组字母。不绘制任何拟合线，也不
显示箱线图自带的离群点（全部观测均以散点呈现）。

Input contract（输入契约）
-------------------------
- 字段结构：宽表，每一列是一个分类分组，首行为分组名，其余行为数值观测；
- dtype 要求：各列均为有限数值，不允许 NaN/Inf；
- 数据假设：不假设正态分布；箱体宽度与间距统一，须线按 1.5×IQR 规则；
- 不支持的输入：存在非有限值或空表即硬报错，不静默猜测或插补；
- 字段映射：按列顺序映射到固定的六个分组与颜色，列数变化时须同步调整色卡。

分组字母（a/b/b/a/c/a）按参考图原样复现，属于图面既定标注；它不是
本脚本基于当前数据重新检验的结果。实测对当前数据做单因素 ANOVA +
Tukey HSD（0.05）会得到不同的紧凑字母分组，科学使用时应以实际检验
为准，勿把参考字母当作本数据的显著性结论。

数据已内置，无外部文件即可运行，默认导出到系统临时目录；--data 可换真实表。

运行：python box_scatter.py [--data 数据.xlsx] [--output 输出路径不含扩展名]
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
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

# 参考图目视数字化的六组配色（按列顺序），先登记再取色，不写未登记色值。
BOX_WHISKER = Palette(
    name="box-whisker",
    colors=(
        "#D47C94",  # Temperature 豆沙红
        "#4CA49C",  # Moisture 青绿
        "#F4B494",  # Nutrient 浅橙
        "#7CB4EC",  # Light 天蓝
        "#BCACEC",  # Soil 淡紫
        "#ECA4DC",  # pH Value 亮粉
    ),
    description="箱线散点教程参考图配色，六分类并列对比",
    colorblind_safe=False,
)
register_palette(BOX_WHISKER)

# 参考图帽上方的分组字母，按列顺序；仅复现图面标注，非本数据检验结果。
GROUP_LETTERS = ("a", "b", "b", "a", "c", "a")
Y_LABEL = "Range of Measurement"

# 内置样例（原 xlsx 读值，26 行 × 6 列），无外部文件即可运行；--data 可换真实表。
BUILTIN_DF = pd.DataFrame({
    "Temperature": [2.37590, 3.74186, 3.45252, 2.44299, 3.06230, 2.95998,
                    2.89040, 2.83639, 3.15251, 3.32727, 3.16096, 2.95179,
                    2.93711, 3.37473, 3.18538, 3.02908, 2.98564, 3.13811,
                    2.81266, 3.32862, 2.56966, 2.83542, 4.22221, 3.73423,
                    2.14602, 3.12616],
    "Moisture": [1.82142, 1.98048, 2.80264, 2.41809, 3.01419, 2.01807,
                 2.46242, 2.65983, 2.03179, 2.91270, 2.70427, 1.85629,
                 2.48490, 2.65438, 2.26398, 1.90805, 2.61138, 3.38450,
                 2.34521, 3.12770, 2.19908, 2.58622, 4.04305, 2.48317,
                 1.90453, 3.95226],
    "Nutrient": [4.55658, 3.92023, 3.59358, 3.72410, 4.80788, 3.85396,
                 3.56223, 3.34197, 3.06964, 3.94543, 5.06186, 3.64132,
                 3.79401, 3.33182, 3.85317, 3.99260, 3.58593, 4.47618,
                 3.46516, 3.91339, 4.13933, 3.76908, 3.42305, 2.94227,
                 4.51468, 3.46021],
    "Light": [2.41495, 2.46909, 1.94868, 2.12099, 2.73379, 1.75312,
              3.05117, 1.90205, 1.72819, 2.25292, 3.08334, 1.43561,
              2.14359, 2.39051, 2.21346, 2.35277, 1.91279, 1.96011,
              2.14063, 1.74804, 2.18213, 2.04450, 1.25991, 2.84101,
              1.44132, 1.74182],
    "Soil": [3.42694, 3.06556, 3.01420, 3.52186, 3.25882, 2.97174,
             3.55587, 3.08136, 3.34432, 3.46762, 3.90415, 3.63635,
             2.87109, 3.53955, 3.10489, 3.48522, 2.40340, 3.65529,
             3.42062, 2.76836, 2.82832, 3.89004, 2.03523, 1.68501,
             3.42872, 2.21159],
    "pH Value": [2.94002, 2.81891, 2.42000, 2.69552, 3.07710, 2.91677,
                 2.86722, 3.67495, 3.19242, 3.24098, 2.83361, 2.98806,
                 2.72756, 3.21102, 2.85584, 2.98895, 2.96424, 2.89273,
                 3.07528, 2.63335, 2.62972, 3.17764, 2.70966, 2.31719,
                 2.72718, 2.88312],
})


def darken(hex_color: str, factor: float = 0.62) -> str:
    """基于已登记颜色派生深色，用于均值小方块，不引入新的独立色值。"""
    value = hex_color.lstrip("#")
    r, g, b = (int(value[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (
        int(r * factor), int(g * factor), int(b * factor)
    )


def load_data(path: str) -> pd.DataFrame:
    """读取宽表并做有限值校验，不修改源数据。"""
    df = pd.read_excel(path)
    if df.empty:
        raise ValueError("输入数据为空，无法绘制箱线散点图")
    if len(df.columns) != len(BOX_WHISKER.colors):
        raise ValueError(
            f"分组数 {len(df.columns)} 与登记色卡颜色数 "
            f"{len(BOX_WHISKER.colors)} 不一致，请同步调整色卡与字母映射"
        )
    for column in df.columns:
        series = pd.to_numeric(df[column], errors="coerce")
        if not np.isfinite(series.to_numpy()).all():
            raise ValueError(f"列 {column!r} 存在 NaN/Inf 或非数值，须先处理")
        df[column] = series
    return df


def make_figure(df: pd.DataFrame):
    """绘制箱线散点图，返回可编辑的 Figure、Axes。"""
    apply_rc_params("default")
    fig, ax = plt.subplots(
        figsize=get_figsize("default", "double", height_mm=150),
        layout="constrained",
    )

    labels = list(df.columns)
    colors = get_colors("box-whisker", n=len(labels))
    grouped = [df[label].to_numpy(dtype=float) for label in labels]

    bp = ax.boxplot(
        grouped, tick_labels=labels, widths=0.48, patch_artist=True,
        showfliers=False, zorder=3,
        boxprops={"edgecolor": "black", "linewidth": 1.4},
        medianprops={"color": "black", "linewidth": 1.6},
        whiskerprops={"color": "black", "linewidth": 1.2},
        capprops={"color": "black", "linewidth": 1.4},
    )
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)

    # 固定种子的横向抖动：空心散点，白填充、同色描边。
    rng = np.random.default_rng(42)
    for index, (values, color) in enumerate(zip(grouped, colors), start=1):
        offsets = rng.uniform(-0.30, 0.30, size=len(values))
        ax.scatter(
            index + offsets, values, marker="o", s=42,
            facecolor="white", edgecolor=color, linewidth=1.2,
            alpha=0.85, zorder=2,
        )
        # 均值小方块：同色派生深色，落在箱体内部。
        ax.scatter(
            index, np.mean(values), marker="s", s=46,
            facecolor=darken(color), edgecolor=darken(color),
            linewidth=0.8, zorder=4,
        )

    # 分组字母标注在各须帽上方，居中；须端取不超过 1.5×IQR 边界的最大观测值。
    for index, (values, letter) in enumerate(zip(grouped, GROUP_LETTERS), start=1):
        q1, q3 = np.percentile(values, [25, 75])
        boundary = q3 + 1.5 * (q3 - q1)
        upper = np.max(values[values <= boundary])
        ax.text(
            index, upper + 0.14, letter, ha="center", va="bottom",
            fontsize=15, zorder=5,
        )

    ax.set_ylabel(Y_LABEL)
    ax.set_ylim(1.0, 5.5)
    ax.set_yticks(np.arange(1, 6, 1))
    ax.set_xlim(0.45, len(labels) + 0.55)

    handles = [
        Patch(facecolor=color, edgecolor="black", linewidth=0.8, label=label)
        for label, color in zip(labels, colors)
    ]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=12)
    return fig, ax


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default=None,
                        help="输入 Excel 路径；省略则使用内置数据")
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "box_scatter"),
        help="输出路径（不含扩展名），默认系统临时目录",
    )
    args = parser.parse_args()

    df = load_data(args.data) if args.data else BUILTIN_DF
    result = validate_input(df, get_contract("box_scatter"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)
    print("观测数:", len(df), "| 分组:", ", ".join(df.columns))
    fig, _ = make_figure(df)
    paths = export_figure(fig, "default", args.output)
    print("已导出:", paths[0])


if __name__ == "__main__":
    main()
