"""科研绘图格式配置脚本。

集中管理两类设置，供绘图脚本统一调用：
1. 物理尺寸与版面：栏宽（毫米）、毫米/英寸换算、成图尺寸；
2. 字体排印：英文 Times New Roman（新罗马）、中文宋体优先雅黑其次、
   字体层级与标签体系。

输出合同：仅导出 300 dpi 的 JPG 栅格图，不使用任何矢量格式
（SVG/PDF/EPS 等及其字体嵌入参数均不设置）。

相关文件：绘图目的与证据链见 figure-contract.md；
坐标轴与布局默认样式见 style-rules.md；
颜色取色见 color_palette.py；
交付验收项见 quality-checklist.md。

设计目标：仅依赖 Python 标准库；未安装 matplotlib 时仍可读取全部配置，
只有 apply_rc_params / export_figure 两个动作需要 matplotlib。

关于中文字体的说明
--------------------
Times New Roman 与 Arial 均不含中文字形，无法直接渲染中文，因此中文
字符按列表回退：首选宋体（SimSun），其次微软雅黑（Microsoft YaHei）；
英文与数字字符则优先使用 Times New Roman。

用法示例
--------
from journal_formats import get_format, get_figsize, apply_rc_params, export_figure

apply_rc_params("default")
fig, ax = plt.subplots(figsize=get_figsize("default", columns="double"))
export_figure(fig, "default", "output/fig1")

# 后续新增期刊：构造 JournalFormat 后注册
register_journal("my-journal", JournalFormat(...))
"""

from __future__ import annotations

import logging
import string
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# 一、物理尺寸与单位换算
# ---------------------------------------------------------------------------

MM_PER_INCH = 25.4  # 1 inch = 25.4 mm


def mm_to_inch(mm: float) -> float:
    """毫米换算为英寸（matplotlib figsize 使用英寸）。"""
    return mm / MM_PER_INCH


def inch_to_mm(inch: float) -> float:
    """英寸换算为毫米。"""
    return inch * MM_PER_INCH


@dataclass(frozen=True)
class PageLayout:
    """版面尺寸，单位均为毫米。"""

    single_column_mm: float  # 单栏宽
    double_column_mm: float  # 双栏宽
    max_height_mm: float     # 成图最大高度


# ---------------------------------------------------------------------------
# 二、字体排印（字体体系 + 标签体系）
# ---------------------------------------------------------------------------

# 注意：apply_rc_params 中 font.family 直接使用下面的“具体字体名列表”，
# 而不是族名 "sans-serif"。实测 matplotlib 3.11 只有具体字体列表才能稳定
# 触发逐字符回退（族名方式下中文会变豆腐块）。
FONT_FAMILY = "sans-serif"

# 单个回退栈按字符匹配：
# - 英文/数字：Times New Roman 优先，即“英文新罗马”；
# - Arial：西文备用字体；
# - 中文：Times New Roman 与 Arial 均不含中文字形，首选宋体（SimSun），
#   其次微软雅黑（Microsoft YaHei）。
# SimHei（黑体）不纳入：它只有 normal、没有 bold 字面，会触发 findfont
# 警告。确需黑体的环境用 register 机制单独登记。
FONT_SANS_SERIF: list[str] = [
    "Times New Roman",   # 英文/数字
    "Times",
    "Arial",             # 西文备用
    "SimSun",            # Windows 中文：宋体（首选）
    "Microsoft YaHei",   # Windows 中文：微软雅黑（其次）
    "PingFang SC",       # macOS 中文：苹方
    "Noto Sans CJK SC",  # Linux 中文：思源黑体
    "DejaVu Sans",       # 兜底
    "sans-serif",
]


@dataclass(frozen=True)
class FontProfile:
    """字体层级与标签体系，字号单位 pt（1 pt = 1/72 inch）。"""

    base: float          # 正文基准字号
    tick_label: float    # 坐标轴刻度标签
    axis_label: float    # 坐标轴标题
    legend: float        # 图例文字
    title: float         # 图标题
    panel_label: float   # 多面板标签 a/b/c
    min_glyph: float     # 渲染字形下限，含上下标
    panel_label_weight: str = "bold"        # 面板标签字重：固定加粗
    panel_label_position: str = "top-left"  # 面板标签位置：左上角
    panel_label_case: str = "lower"         # 大小写：lower=a/b/c，upper=A/B/C


def available_font_names() -> set[str]:
    """返回当前系统实际安装、matplotlib 可识别的字体名集合。"""
    try:
        from matplotlib.font_manager import fontManager
    except ImportError:
        return set()
    return {f.name for f in fontManager.ttflist}


def resolve_font_family() -> list[str]:
    """按 FONT_SANS_SERIF 顺序过滤出当前系统可用字体，去重保序。

    过滤掉跨平台栈中本机不存在的字体（如 macOS 的 PingFang SC），
    避免 findfont 刷屏；一个可用字体都没有时明确报错，不静默兜底。
    """
    available = available_font_names()
    resolved: list[str] = []
    for name in FONT_SANS_SERIF:
        if name in available and name not in resolved:
            resolved.append(name)
    if not resolved:
        raise RuntimeError(
            "当前系统没有字体栈中的任何字体，请先安装字体或登记新字体"
        )
    return resolved


# ---------------------------------------------------------------------------
# 三、输出合同（仅 JPG，300 dpi，无矢量图）
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# 四、期刊格式聚合
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class JournalFormat:
    """一份完整的期刊图形格式。

    导出固定为 300 dpi RGB JPG、不配置矢量格式，故不再单独建 ExportProfile。
    """

    name: str
    layout: PageLayout
    fonts: FontProfile
    raster_format: str = "jpg"
    dpi: int = 300
    color_space: str = "RGB"


# 通用默认预设；后续按目标期刊在此登记或调用 register_journal。
DEFAULT_FORMAT = JournalFormat(
    name="default",
    layout=PageLayout(
        single_column_mm=90.0,
        double_column_mm=180.0,
        max_height_mm=220.0,
    ),
    fonts=FontProfile(
        base=14.0,
        tick_label=14.0,
        axis_label=14.0,
        legend=14.0,
        title=16.0,
        panel_label=14.0,
        min_glyph=5.0,
    ),
)

# 期刊注册表：后续新期刊统一在此登记，或调用 register_journal。
JOURNAL_PRESETS: dict[str, JournalFormat] = {
    "default": DEFAULT_FORMAT,
}


def register_journal(key: str, journal_format: JournalFormat) -> None:
    """注册新的期刊格式（key 不区分大小写）。"""
    JOURNAL_PRESETS[key.lower()] = journal_format


def get_format(journal: str) -> JournalFormat:
    """按期刊名取格式；未登记时给出明确报错和可选项。"""
    key = journal.lower()
    if key not in JOURNAL_PRESETS:
        available = ", ".join(sorted(JOURNAL_PRESETS))
        raise KeyError(f"未登记的期刊格式: {journal!r}；当前可用: {available}")
    return JOURNAL_PRESETS[key]


def panel_labels(n: int, case: str = "lower") -> list[str]:
    """生成 n 个面板标签：lower 返回 a/b/c...，upper 返回 A/B/C...

    标签本身配合加粗使用（见 FontProfile.panel_label_weight）；
    超过 26 个面板时报错，提示改用复合编号，不自行发明双字母规则。
    """
    if n <= 0:
        raise ValueError("面板数量 n 必须为正整数")
    if n > 26:
        raise ValueError("单字母面板标签最多 26 个；更多面板请使用复合编号")
    if case == "lower":
        letters = string.ascii_lowercase
    elif case == "upper":
        letters = string.ascii_uppercase
    else:
        raise ValueError("case 只接受 'lower' 或 'upper'")
    return list(letters[:n])


# ---------------------------------------------------------------------------
# 五、画布尺寸与参数应用
# ---------------------------------------------------------------------------


def get_figsize(
    journal: str,
    columns: str = "double",
    height_mm: float | None = None,
) -> tuple[float, float]:
    """返回 (宽, 高) 英寸元组，直接用于 plt.subplots(figsize=...)。

    columns: "single" 取单栏宽，"double" 取双栏宽；
    height_mm 缺省按宽度 0.75 倍给经验高度，并受最大高度约束。
    """
    fmt = get_format(journal)
    if columns == "single":
        width_mm = fmt.layout.single_column_mm
    elif columns == "double":
        width_mm = fmt.layout.double_column_mm
    else:
        raise ValueError("columns 只接受 'single' 或 'double'")

    if height_mm is None:
        height_mm = width_mm * 0.75
    height_mm = min(height_mm, fmt.layout.max_height_mm)
    return (mm_to_inch(width_mm), mm_to_inch(height_mm))


# SimSun 只有常规字面、没有独立粗体；请求 bold 时 matplotlib 会回退到
# 微软雅黑，这是“宋体优先、雅黑其次”的预期行为。仅静默这一条信息性
# WARNING，精确匹配该文案，不掩盖其他字体缺失或回退问题。
class _BoldFallbackFilter(logging.Filter):
    """放行除 SimSun 已知无粗体回退提示外的全部日志。"""

    def filter(self, record: logging.LogRecord) -> bool:
        return "font weight bold for SimSun" not in record.getMessage()


def _install_font_log_filter() -> None:
    """幂等安装字体日志过滤器，重复调用不叠加。"""
    fm_logger = logging.getLogger("matplotlib.font_manager")
    if not any(isinstance(f, _BoldFallbackFilter) for f in fm_logger.filters):
        fm_logger.addFilter(_BoldFallbackFilter())


def apply_rc_params(journal: str = "default", extra: dict | None = None) -> dict:
    """把期刊字体与标签体系写入 matplotlib rcParams，返回实际写入的字典。

    extra 可追加/覆盖任意 rcParams；axes.unicode_minus 固定关闭，
    避免中文字体下负号显示为方块。
    """
    try:
        import matplotlib as mpl
    except ImportError as exc:
        raise RuntimeError(
            "未安装 matplotlib，无法应用 rcParams；配置本身仍可直接读取。"
        ) from exc

    _install_font_log_filter()
    fmt = get_format(journal)
    resolved_fonts = resolve_font_family()
    rc = {
        "font.family": resolved_fonts,  # 本机可用的具体字体列表，触发逐字符回退
        "font.sans-serif": resolved_fonts,
        "font.size": fmt.fonts.base,
        "xtick.labelsize": fmt.fonts.tick_label,
        "ytick.labelsize": fmt.fonts.tick_label,
        "axes.labelsize": fmt.fonts.axis_label,
        "legend.fontsize": fmt.fonts.legend,
        "axes.titlesize": fmt.fonts.title,
        "axes.unicode_minus": False,
    }
    if extra:
        rc.update(extra)
    mpl.rcParams.update(rc)
    return rc


def export_figure(
    fig,
    journal: str,
    output_stem: str,
    bbox_inches: str | None = None,
) -> list[str]:
    """按期刊合同导出 JPG，返回生成的文件路径列表。

    bbox_inches 缺省为 None，保持指定物理尺寸；确需紧裁切时显式传 "tight"。
    """
    fmt = get_format(journal)
    path = f"{output_stem}.{fmt.raster_format}"
    fig.savefig(
        path,
        dpi=fmt.dpi,
        bbox_inches=bbox_inches,
    )
    return [path]


# ---------------------------------------------------------------------------
# 命令行自查：python journal_formats.py
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    for key, fmt in JOURNAL_PRESETS.items():
        w_in, h_in = get_figsize(key, "double")
        print(f"[{key}] {fmt.name}")
        print(
            "  版面: 单栏 {s} mm / 双栏 {d} mm / 限高 {mh} mm；"
            "双栏画布 {w:.2f} x {h:.2f} in".format(
                s=fmt.layout.single_column_mm,
                d=fmt.layout.double_column_mm,
                mh=fmt.layout.max_height_mm,
                w=w_in,
                h=h_in,
            )
        )
        print(
            "  字体: 基准 {b} pt / 轴标签 {a} pt / 面板标签 {p} pt "
            "({pw}, {pos}, {case}) / 下限 {m} pt".format(
                b=fmt.fonts.base,
                a=fmt.fonts.axis_label,
                p=fmt.fonts.panel_label,
                pw=fmt.fonts.panel_label_weight,
                pos=fmt.fonts.panel_label_position,
                case=fmt.fonts.panel_label_case,
                m=fmt.fonts.min_glyph,
            )
        )
        print(
            "  面板标签示例: 小写 {low} / 大写 {up}".format(
                low=panel_labels(3, "lower"),
                up=panel_labels(3, "upper"),
            )
        )
        print("  字体栈:", ",".join(FONT_SANS_SERIF))
        print(
            "  导出: {fmt} @ {dpi} dpi / {cs}（无矢量格式）".format(
                fmt=fmt.raster_format,
                dpi=fmt.dpi,
                cs=fmt.color_space,
            )
        )
