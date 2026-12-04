"""自包含案例：15 类别 3D 饼图（调用 yuankong-plot skill 模块）。

复刻带厚度的椭圆透视饼图：
- 字体/回退：journal_formats.apply_rc_params；
- 版面尺寸：journal_formats.get_figsize；
- 颜色：目标图 15 色先 register_palette 登记，再 get_colors；
  侧面为登记色的程序化暗化（3D 阴影），非手写新色值；
- 导出：journal_formats.export_figure，按 skill 默认 300 dpi RGB JPG。

3D 几何（skill 无现成 3D pie，几何自定义，取色/字体/导出仍走 skill）：
- 顶面用 Wedge 经纵向缩放压成椭圆；
- 前半可见扇区绘制顶面弧与底面弧之间的侧面多边形；
- 白色扇区分隔线、左侧紧凑图例、外部百分比标签，标题置于图下方。

数据由原图像素分析提取（百分比读图、颜色取图例色块），已内置。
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
from matplotlib.patches import PathPatch, Wedge
from matplotlib.path import Path as MplPath
from matplotlib.transforms import Affine2D

from chart_selector import get_contract, validate_input
from color_palette import Palette, get_colors, register_palette
from journal_formats import apply_rc_params, export_figure, get_figsize

CATS = ["GSR", "LST", "NDVI", "PRE", "ST", "ELEVATION", "SLOPE", "NDSI",
        "NIR", "NDWI", "WS", "NS", "NSC", "NSD", "ASPECT"]
PCT = [5.5, 7.6, 5.5, 3.8, 3.0, 18.5, 2.3, 11.8, 3.7, 22.8,
       5.3, 1.5, 7.7, 0.8, 0.4]
TITLE = "HHH YSHJXLXXZTHDSMYCSKYA (3D)"

# 取自原图图例色块（逆时针顺序，从 12 点开始）
FILL = (
    "#1B3265", "#2B5CA7", "#4285C5", "#6BADD7", "#9FCBE2",
    "#C6DCF0", "#DFEBF7", "#F7FBFE", "#FDF2E3", "#F3CCB3",
    "#EF8E6F", "#E94E3E", "#DF2D21", "#C71A1A", "#8D0D0D",
)
register_palette(Palette("pie-fill", FILL, "目标图15类别饼图色", False))

RY = 0.42          # 椭圆纵向压扁比
DEPTH = 0.34       # 3D 厚度
START = 90.0       # 起始角：12 点
EDGE_W = 1.6       # 白色分隔线宽

# 手动标签锚点（数据坐标），对齐原图布局，避免顶部小扇区重叠
LABEL_POS = {
    "GSR": (-0.18, 0.78), "LST": (-0.78, 0.62), "NDVI": (-1.18, 0.42),
    "PRE": (-1.38, 0.20), "ST": (-1.38, 0.04), "ELEVATION": (-1.28, -0.42),
    "SLOPE": (-0.62, -0.86), "NDSI": (0.06, -0.94), "NIR": (0.64, -0.86),
    "NDWI": (1.38, -0.12), "WS": (1.22, 0.56), "NS": (0.98, 0.74),
    "NSC": (0.56, 0.80), "NSD": (0.20, 0.88), "ASPECT": (0.78, 0.94),
}
# 需要引线的扇区：标签 -> 扇区内指向点（r≈0.85 椭圆位置）
LEADER_TO = {
    "NS": (0.48, 0.30),
    "NSD": (0.03, 0.36),
    "ASPECT": (0.0, 0.36),
}


def _darken(hexc, factor=0.93):
    """登记色按系数暗化，用于 3D 侧面阴影。"""
    r = int(hexc[1:3], 16) * factor
    g = int(hexc[3:5], 16) * factor
    b = int(hexc[5:7], 16) * factor
    return "#{:02X}{:02X}{:02X}".format(int(r), int(g), int(b))


def _ellipse_point(angle_deg, r):
    rad = np.deg2rad(angle_deg)
    return r * np.cos(rad), RY * r * np.sin(rad)


def _side_patch(theta1, theta2, color):
    """构建前半可见扇区的侧面多边形（顶面弧 -> 底面弧）。"""
    # 只取椭圆前半（sin<0，即角度 180-360）的可见弧段
    lo, hi = theta1, theta2
    vis_lo = max(lo, 180.0)
    vis_hi = min(hi, 360.0)
    if vis_hi <= vis_lo:
        return None
    angles = np.linspace(vis_lo, vis_hi, max(6, int((vis_hi - vis_lo) / 6)))
    verts, codes = [], []
    for a in angles:                      # 顶面弧
        x, y = _ellipse_point(a, 1.0)
        verts.append((x, y))
        codes.append(MplPath.MOVETO if len(codes) == 0 else MplPath.LINETO)
    for a in angles[::-1]:                # 底面弧反向
        x, y = _ellipse_point(a, 1.0)
        verts.append((x, y - DEPTH))
        codes.append(MplPath.LINETO)
    verts.append(verts[0])
    codes.append(MplPath.CLOSEPOLY)
    return PathPatch(MplPath(verts, codes), facecolor=_darken(color),
                     edgecolor="white", linewidth=EDGE_W, zorder=2)


def make_figure():
    apply_rc_params("default")
    fig, ax = plt.subplots(
        figsize=get_figsize("default", "double"), layout=None
    )
    # 左侧留 30% 放图例
    fig.subplots_adjust(left=0.30, right=0.97, top=0.90, bottom=0.06)
    colors = get_colors("pie-fill", n=15)
    ellipse_t = Affine2D().scale(1.0, RY) + ax.transData

    cum = START
    wedges = []
    for k, p in enumerate(PCT):
        width = p / 100.0 * 360.0
        t1, t2 = cum, cum + width
        side = _side_patch(t1, t2, colors[k])
        if side is not None:
            ax.add_patch(side)
        wedge = Wedge((0, 0), 1.0, t1, t2, transform=ellipse_t,
                      facecolor=colors[k], edgecolor="white",
                      linewidth=EDGE_W, zorder=3)
        ax.add_patch(wedge)
        wedges.append(wedge)
        cum = t2

    # 百分比标签：手动锚点；小扇区加引线
    for name, p in zip(CATS, PCT):
        lx, ly = LABEL_POS[name]
        ha = "left" if lx > 0.25 else "right" if lx < -0.25 else "center"
        if name in LEADER_TO:
            ax.annotate(
                f"{p}%", xy=LEADER_TO[name], xytext=(lx, ly),
                ha=ha, va="center", zorder=4,
                arrowprops=dict(arrowstyle="-", color="gray", lw=1.0),
            )
        else:
            ax.text(lx, ly, f"{p}%", ha=ha, va="center", zorder=4)

    ax.set_xlim(-1.6, 1.65)
    ax.set_ylim(-DEPTH - RY - 0.28, RY + 0.62)
    ax.set_aspect("equal")
    ax.axis("off")

    # 图例默认大小，手动定位到左侧（figure 坐标），不与饼图标签重叠
    fig.legend(wedges, CATS, frameon=False, loc="upper left",
               bbox_to_anchor=(0.02, 0.90), bbox_transform=fig.transFigure,
               handlelength=1.5)
    return fig, ax


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "pie_chart"),
        help="输出路径（不含扩展名），默认系统临时目录",
    )
    args = parser.parse_args()

    # 契约门：一个分类 + 非负百分比，类别唯一。
    check_df = pd.DataFrame({
        "Category": CATS,
        "Percent": [float(value) for value in PCT],
    })
    result = validate_input(check_df, get_contract("pie_chart"))
    if not result.ok:
        raise ValueError(f"输入契约校验失败: {result.errors}")
    for warning in result.warnings:
        print("警告:", warning)

    fig, _ = make_figure()
    paths = export_figure(fig, "default", args.output)
    print("已导出:", paths[0])


if __name__ == "__main__":
    main()
