"""12 个主流期刊 / 出版社论文图投稿要求数据库。

数据整理自 SciFig《期刊投稿图片要求汇总》（https://scifig.org/zh/journal-figure-requirements），
该站于 2026-11-20 对照各出版社官方作者指南逐条核对；本文件只做结构化转存，
不替代官方指南——指南会更新，投稿前以目标期刊当前作者指南为准。

设计目标
--------
- 仅依赖 Python 标准库，不安装 matplotlib 也能读取全部要求并做换算；
- 用统一 dataclass 容纳各期刊并不一致的栏宽数量、DPI 分类与面板规则；
- 提供查询、像素换算、格式 / 字号检查等可直接调用的函数。

数值约定
--------
- 物理尺寸一律毫米（mm）；matplotlib figsize 用英寸，可用 mm_to_inch 换算。
- DPI 字段：单个 int 表示“最低要求 ≥ 该值”；(min, max) 元组表示闭区间；
  None 表示该期刊指南未写明。
- 宽度：单个 float 表示固定栏宽；(min, max) 表示区间宽度；MDPI 未写明，宽度表为空。
"""

from __future__ import annotations

from dataclasses import dataclass

try:
    from journal_formats import MM_PER_INCH, mm_to_inch
except ImportError:  # 作为包导入时回退相对导入
    from .journal_formats import MM_PER_INCH, mm_to_inch

# 一个 DPI 字段的取值：最低值 / 区间 / 未写明
DpiValue = int | tuple[int, int] | None
# 一个宽度字段的取值：固定值 / 区间 / 未写明
WidthValue = float | tuple[float, float] | None


# ---------------------------------------------------------------------------
# 一、像素换算（单位换算统一复用 journal_formats，不重复定义）
# ---------------------------------------------------------------------------

def required_pixels(width_mm: float, dpi: int) -> int:
    """给定物理宽度与分辨率，返回横向所需的最少像素（向上取整）。

    公式：像素 = 宽度(mm) ÷ 25.4 × dpi。
    """
    if width_mm <= 0 or dpi <= 0:
        raise ValueError("宽度和 dpi 必须为正数")
    return int(round(mm_to_inch(width_mm) * dpi + 0.5))


# ---------------------------------------------------------------------------
# 二、结构化数据类型
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WidthSpec:
    """一条栏宽规定：label 为该期刊自己的命名，width 为固定值或区间。"""

    label: str
    width_mm: WidthValue


@dataclass(frozen=True)
class ResolutionSpec:
    """按图类型区分的最低分辨率要求；缺失项为 None。"""

    halftone: DpiValue = None        # 照片 / 彩色 / 灰度半色调
    grayscale: DpiValue = None       # 黑白位图（部分期刊单列）
    combination: DpiValue = None     # 图线 + 照片混合图
    line_art: DpiValue = None        # 纯线稿 / 图表
    vector_preferred: bool = False   # 是否优先交矢量、不栅格化
    note: str = ""                   # 无法结构化的补充说明


@dataclass(frozen=True)
class FontSizeSpec:
    """最终印刷尺寸下的图内字号范围（pt）；max 为 None 表示仅设下限。"""

    min_pt: float | None
    max_pt: float | None = None


@dataclass(frozen=True)
class PanelLabelSpec:
    """多面板标签规则。

    case: "lower"=小写 a/b/c，"upper"=大写 A/B/C，"either"=两者皆可；
    bold: 是否要求粗体；parenthesized: 是否带括号，如 (A)。
    """

    case: str
    bold: bool = False
    parenthesized: bool = False
    note: str = ""


@dataclass(frozen=True)
class JournalRequirement:
    """一份完整的期刊图形投稿要求。"""

    key: str                                   # 程序内标识 / 查表键
    name_zh: str                               # 中文名
    name_en: str                               # 英文名
    widths: tuple[WidthSpec, ...]              # 栏宽表（可能为空）
    max_height_mm: float | None                # 最大高度
    resolution: ResolutionSpec                 # 分辨率
    file_formats: tuple[str, ...]              # 接受的文件格式（大写扩展名）
    color_mode: str | None                     # 颜色模式
    fonts: tuple[str, ...]                     # 接受 / 推荐字体
    font_size: FontSizeSpec | None             # 字号范围
    min_line_width_pt: float | None            # 最小线宽
    max_file_size_mb: float | None             # 单文件大小上限
    panel_label: PanelLabelSpec | None         # 面板标签规则
    source_url: str                            # 整理来源详情页
    notes: str = ""                            # 其他关键注意事项


# ---------------------------------------------------------------------------
# 三、12 个期刊要求
# ---------------------------------------------------------------------------

_BASE = "https://scifig.org/zh/journal-figure-requirements"

JOURNALS: dict[str, JournalRequirement] = {
    "nature": JournalRequirement(
        key="nature",
        name_zh="Nature",
        name_en="Nature",
        widths=(
            WidthSpec("单栏", 89.0),
            WidthSpec("1.5 栏", (120.0, 136.0)),
            WidthSpec("双栏", 183.0),
        ),
        max_height_mm=247.0,
        resolution=ResolutionSpec(
            halftone=300,
            vector_preferred=True,
            note="线稿与文字保持矢量、不要栅格化；官方图片指南建议导出图像 ≥450 dpi。",
        ),
        file_formats=("TIFF", "PSD", "AI", "EPS", "PDF", "PS"),
        color_mode="推荐 RGB，也接受 CMYK",
        fonts=("Helvetica", "Arial"),
        font_size=FontSizeSpec(5.0, 7.0),
        min_line_width_pt=0.25,
        max_file_size_mb=None,
        panel_label=PanelLabelSpec("lower", bold=True, note="8 pt 正体小写，不用斜体。"),
        source_url=f"{_BASE}/nature",
        notes="初投稿交一个 PDF 或 Word 即可，建议宽 90/180 mm、高 ≤170 mm；"
              "Extended Data 图限 18×24 cm、仅 RGB、每张 ≤10 MB；线宽 0.25–1 pt。",
    ),

    "science": JournalRequirement(
        key="science",
        name_zh="Science",
        name_en="Science",
        widths=(
            WidthSpec("单栏", 57.0),
            WidthSpec("双栏", 121.0),
            WidthSpec("最大宽度", 184.0),
        ),
        max_height_mm=None,
        resolution=ResolutionSpec(
            halftone=300,
            line_art=300,
            vector_preferred=True,
            note="三栏版式，无 1.5 栏；位图线稿 ≥300 且越高越好，最好矢量；禁止插值放大。",
        ),
        file_formats=("PDF", "EPS", "AI", "TIFF"),
        color_mode=None,
        fonts=("Helvetica",),
        font_size=FontSizeSpec(5.0),
        min_line_width_pt=0.5,
        max_file_size_mb=None,
        panel_label=PanelLabelSpec("upper", bold=True, note="10 pt 粗体，放左上角。"),
        source_url=f"{_BASE}/science",
        notes="修改稿不收 Word / PowerPoint 内的图：矢量交 PDF/EPS/AI，位图交 TIFF，"
              "混合图交 PDF/EPS；符号至少 6 pt。",
    ),

    "cell": JournalRequirement(
        key="cell",
        name_zh="Cell Press（研究论文）",
        name_en="Cell Press",
        widths=(
            WidthSpec("单栏", 85.0),
            WidthSpec("1.5 栏", 114.0),
            WidthSpec("双栏", 174.0),
        ),
        max_height_mm=200.0,
        resolution=ResolutionSpec(
            halftone=300,
            grayscale=500,
            line_art=1000,
            note="彩色 / 灰度图 ≥300，黑白位图 ≥500，线稿 ≥1000。",
        ),
        file_formats=("TIFF", "PDF", "EPS", "JPEG", "PSD", "PNG"),
        color_mode="RGB",
        fonts=("Arial",),
        font_size=FontSizeSpec(6.0, 8.0),
        min_line_width_pt=0.5,
        max_file_size_mb=20,
        panel_label=PanelLabelSpec("upper", note="大写字母 A、B、C。"),
        source_url=f"{_BASE}/cell-press",
        notes="终稿要求，初投稿 / 审稿阶段不适用；最大尺寸 6.5×8 英寸（165×203 mm）；"
              "字体与图像均需嵌入；线宽 0.5–1.5 pt；各面板不要拆成单独文件。",
    ),

    "pnas": JournalRequirement(
        key="pnas",
        name_zh="PNAS",
        name_en="Proceedings of the National Academy of Sciences",
        widths=(
            WidthSpec("单栏", 87.0),
            WidthSpec("1.5 栏", 114.0),
            WidthSpec("双栏", 178.0),
        ),
        max_height_mm=225.0,
        resolution=ResolutionSpec(
            halftone=300,
            combination=(600, 900),
            line_art=(1000, 1200),
            note="照片 300，混合 600–900，线稿 1000–1200 ppi。",
        ),
        file_formats=("TIFF", "EPS", "PDF"),
        color_mode="RGB（保留原始 RGB）",
        fonts=("Arial", "Helvetica", "Times New Roman", "Symbol"),
        font_size=FontSizeSpec(6.0, 12.0),
        min_line_width_pt=0.25,
        max_file_size_mb=None,
        panel_label=None,
        source_url=f"{_BASE}/pnas",
        notes="初投稿不限格式，接收后才需满足；TIFF 用 LZW 压缩、不要 JPEG 压缩；所有字体嵌入。",
    ),

    "ieee": JournalRequirement(
        key="ieee",
        name_zh="IEEE 期刊",
        name_en="IEEE Journals",
        widths=(
            WidthSpec("单栏", 88.9),
            WidthSpec("双栏", 182.0),
        ),
        max_height_mm=220.0,
        resolution=ResolutionSpec(
            halftone=300,
            line_art=600,
            note="彩色 / 灰度图 >300，黑白线稿 >600。",
        ),
        file_formats=("PS", "EPS", "PDF", "PNG", "TIFF"),
        color_mode=None,
        fonts=("Helvetica", "Times New Roman", "Arial", "Cambria", "Symbol"),
        font_size=FontSizeSpec(9.0, 10.0),
        min_line_width_pt=None,
        max_file_size_mb=None,
        panel_label=None,
        source_url=f"{_BASE}/ieee",
        notes="不收 VSD、GIF、BMP；JPEG 仅用于作者照片；嵌入字体或把文字转曲；"
              "最大不超过 182×220 mm。",
    ),

    "elsevier": JournalRequirement(
        key="elsevier",
        name_zh="Elsevier（通用指南）",
        name_en="Elsevier",
        widths=(
            WidthSpec("单栏", 90.0),
            WidthSpec("1.5 栏", 140.0),
            WidthSpec("双栏", 190.0),
        ),
        max_height_mm=None,
        resolution=ResolutionSpec(
            halftone=300,
            combination=500,
            line_art=1000,
            note="照片 300，混合 500，线稿 1000。",
        ),
        file_formats=("EPS", "PDF", "TIFF", "JPEG"),
        color_mode="优先 RGB（期刊另有规定除外）",
        fonts=("Arial", "Helvetica", "Courier New", "Symbol", "Times New Roman"),
        font_size=FontSizeSpec(7.0),
        min_line_width_pt=0.25,
        max_file_size_mb=10,
        panel_label=None,
        source_url=f"{_BASE}/elsevier",
        notes="不接受 PNG；也收 Office 文件；正文约 7 pt、上下标 ≥6 pt；"
              "线宽 0.25 pt（绝对最小 0.1）；图多时每张 ≤7 MB；最小图宽 30 mm。",
    ),

    "springer": JournalRequirement(
        key="springer",
        name_zh="Springer（Springer Nature）",
        name_en="Springer Nature",
        widths=(
            WidthSpec("最小宽度", 39.0),
            WidthSpec("单栏", 84.0),
            WidthSpec("1.5 栏", 129.0),
            WidthSpec("双栏", 174.0),
        ),
        max_height_mm=234.0,
        resolution=ResolutionSpec(
            halftone=300,
            combination=600,
            line_art=1200,
            note="照片 300，混合 600，线稿 1200。",
        ),
        file_formats=("EPS", "TIFF"),
        color_mode="RGB，每通道 8 位",
        fonts=("Helvetica", "Arial"),
        font_size=FontSizeSpec(8.0, 12.0),
        min_line_width_pt=0.3,
        max_file_size_mb=None,
        panel_label=PanelLabelSpec("lower", note="小写 a、b、c。"),
        source_url=f"{_BASE}/springer-nature",
        notes="矢量首选 EPS、照片用 TIFF，也接受 Office；线宽至少 0.1 mm（0.3 pt）；"
              "全图字号统一，图内不放标题与图注；书型期刊用 80/122 mm。",
    ),

    "wiley": JournalRequirement(
        key="wiley",
        name_zh="Wiley",
        name_en="Wiley",
        widths=(
            WidthSpec("最小宽度", 80.0),
            WidthSpec("最大宽度", 180.0),
        ),
        max_height_mm=None,
        resolution=ResolutionSpec(
            halftone=300,
            combination=600,
            line_art=600,
            note="给的是宽度区间而非单 / 双栏；线稿与混合图均按 600。",
        ),
        file_formats=("PDF", "PNG", "TIFF"),
        color_mode=None,
        fonts=(),
        font_size=None,
        min_line_width_pt=None,
        max_file_size_mb=10,
        panel_label=None,
        source_url=f"{_BASE}/wiley",
        notes="线稿首选 PDF，图像用 PNG/TIFF；画布至少 80 mm 或 1800 px；"
              "每张 <10 MB，整包 <500 MB；期刊具体规定优先。",
    ),

    "plos": JournalRequirement(
        key="plos",
        name_zh="PLOS ONE",
        name_en="PLOS ONE",
        widths=(
            WidthSpec("最小宽度", 66.8),
            WidthSpec("正文栏宽", 132.0),
            WidthSpec("最大宽度", 190.5),
        ),
        max_height_mm=222.3,
        resolution=ResolutionSpec(
            halftone=(300, 600),
            note="所有图 300–600 dpi；小字多的多面板建议 600。",
        ),
        file_formats=("TIFF", "EPS"),
        color_mode="RGB（每通道 8 位）或灰度",
        fonts=("Arial", "Times New Roman", "Symbol"),
        font_size=FontSizeSpec(8.0, 12.0),
        min_line_width_pt=None,
        max_file_size_mb=10,
        panel_label=PanelLabelSpec("either", parenthesized=True, note="(A) 或 (a)。"),
        source_url=f"{_BASE}/plos-one",
        notes="只收 TIFF 或 EPS，不收 LaTeX 生成的 EPS；TIFF 拼合图层、LZW 压缩、"
              "去 alpha；高度不含图注；宽度 ≤132 mm 才能放进正文栏。",
    ),

    "frontiers": JournalRequirement(
        key="frontiers",
        name_zh="Frontiers",
        name_en="Frontiers Media",
        widths=(
            WidthSpec("单栏", 85.0),
            WidthSpec("双栏", 180.0),
        ),
        max_height_mm=None,
        resolution=ResolutionSpec(
            halftone=300,
            note="所有图按最终尺寸 300 dpi。",
        ),
        file_formats=("TIFF", "JPEG", "EPS"),
        color_mode="RGB",
        fonts=(),
        font_size=FontSizeSpec(8.0),
        min_line_width_pt=None,
        max_file_size_mb=None,
        panel_label=PanelLabelSpec("upper", parenthesized=True, note="(A)、(B)、(C)，不要压在图像上。"),
        source_url=f"{_BASE}/frontiers",
        notes="EPS 在接收后提交；单张图不超过一页；建议放大到 150% 检查发虚 / 锯齿。",
    ),

    "mdpi": JournalRequirement(
        key="mdpi",
        name_zh="MDPI",
        name_en="MDPI",
        widths=(),
        max_height_mm=None,
        resolution=ResolutionSpec(
            halftone=600,
            note="指南未写栏宽，不区分图类型，建议最低 600 dpi。",
        ),
        file_formats=("TIFF", "JPEG", "PNG"),
        color_mode="RGB，每通道 8 位",
        fonts=(),
        font_size=None,
        min_line_width_pt=None,
        max_file_size_mb=None,
        panel_label=PanelLabelSpec("either", note="a/b/c/d 或 A/B/C，不要写“左图 / 右图”。"),
        source_url=f"{_BASE}/mdpi",
        notes="常见格式均可、最终统一以 TIFF 发表；所有字体必须嵌入；"
              "数字用 3.7×10⁵ 而非 3.7e5，小数点用点；图内无水印或引用编号。",
    ),

    "acs": JournalRequirement(
        key="acs",
        name_zh="ACS（JACS）",
        name_en="American Chemical Society",
        widths=(
            WidthSpec("单栏", 84.7),
            WidthSpec("双栏", (105.8, 177.8)),
        ),
        max_height_mm=232.8,
        resolution=ResolutionSpec(
            halftone=300,
            grayscale=600,
            line_art=1200,
            note="彩图 300，灰度 600，黑白线稿 1200。",
        ),
        file_formats=("TIFF", "JPEG", "PNG", "EPS"),
        color_mode=None,
        fonts=("Helvetica", "Arial"),
        font_size=FontSizeSpec(4.5),
        min_line_width_pt=0.5,
        max_file_size_mb=None,
        panel_label=None,
        source_url=f"{_BASE}/acs",
        notes="数字来自 JACS 须知，多数 ACS 期刊参照；最大高度 660 pt（含图注）；"
              "线宽 ≥0.5 pt；不能只用颜色区分信息；计划黑白印刷的图不交彩色文件。",
    ),
}


# ---------------------------------------------------------------------------
# 四、查询与检查函数
# ---------------------------------------------------------------------------

def list_journals() -> list[str]:
    """返回全部期刊的查表键（按登记顺序）。"""
    return list(JOURNALS)


def get_journal(key: str) -> JournalRequirement:
    """按键取期刊要求，不区分大小写；未登记时给出可选项，不静默返回 None。"""
    k = key.lower().strip()
    if k not in JOURNALS:
        available = ", ".join(sorted(JOURNALS))
        raise KeyError(f"未登记的期刊: {key!r}；当前可用: {available}")
    return JOURNALS[k]


def accepts_format(journal: JournalRequirement | str, ext: str) -> bool:
    """判断某期刊是否接受指定扩展名（不带点，不区分大小写）。"""
    req = get_journal(journal) if isinstance(journal, str) else journal
    return ext.lstrip(".").upper() in req.file_formats


def nominal_widths_mm(req: JournalRequirement) -> list[float]:
    """返回可直接用于换算的代表宽度：固定值取本身，区间取上界，未写明则跳过。"""
    out: list[float] = []
    for w in req.widths:
        if isinstance(w.width_mm, (int, float)):
            out.append(float(w.width_mm))
        elif isinstance(w.width_mm, tuple):
            out.append(float(w.width_mm[1]))
    return out


# ---------------------------------------------------------------------------
# 五、命令行自查：python journal_requirements.py
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print(f"共登记 {len(JOURNALS)} 个期刊 / 出版社；核对日期 2026-11-20")
    print("已登记:", ", ".join(JOURNALS), "\n")

    # 像素换算示例：Nature 单栏 89 mm 在 300 dpi 下的最少像素
    print("换算示例: Nature 单栏 89 mm @300 dpi ->",
          required_pixels(89.0, 300), "px")
    print("换算示例: Springer 双栏 174 mm @1200 dpi ->",
          required_pixels(174.0, 1200), "px")

    # 格式检查与报错路径
    print("Elsevier 接受 PNG? ->", accepts_format("elsevier", "png"))
    print("PLOS 接受 TIFF? ->", accepts_format("plos", "tiff"))
    try:
        get_journal("unknown-journal")
    except KeyError as exc:
        print("报错守卫:", exc)
