"""多面板组图排版脚本。

把组图排版规则集中为可机读数据与可调用函数，供绘图脚本统一调用：
1. 版式库：规则网格（1×2 … 4×3）与不规则/主从版式（主图+小图、T/L 形、
   上宽下三、上三下、宽左、宽右窄），每个版式给出网格、行列权重与各面板占用格；
2. 面板间距：紧凑/标准/宽松三档；
3. 面板比例：1:1、4:3、3:2、16:9、3:4；
4. 有效分辨率：按面板最终物理尺寸核算有效 DPI，阈值 300。

设计目标：仅依赖标准库即可读取全部规则；只有 build_axes 一个动作需要
matplotlib，它用 GridSpec 按版式直接创建子图。

面板字母编号（a/b/c、A/B/C）不在本脚本重复实现，统一调用
journal_formats.panel_labels，字体与字号层级也以 journal_formats 为准。
人读说明见 figure-contract.md（逻辑分工与版式选型）与 style-rules.md
（视觉排版），验收见 quality-checklist.md。
"""

from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# 一、版式库
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LayoutTemplate:
    """一个多面板版式。

    rows/cols：底层逻辑网格的行数与列数；
    width_ratios/height_ratios：列宽、行高的相对权重；
    spans：每个面板占用的网格区间 (row_start, row_stop, col_start, col_stop)，
           按面板编号顺序（a, b, c …）排列，遵循 GridSpec 半开切片；
    regular：是否为等权规则网格。
    """

    key: str
    name_zh: str
    rows: int
    cols: int
    n_panels: int
    regular: bool
    width_ratios: tuple[float, ...]
    height_ratios: tuple[float, ...]
    spans: tuple[tuple[int, int, int, int], ...]
    use_case: str


def _grid_spans(rows: int, cols: int) -> tuple[tuple[int, int, int, int], ...]:
    """规则网格的面板占用格，按行优先顺序生成。"""
    return tuple((r, r + 1, c, c + 1) for r in range(rows) for c in range(cols))


LAYOUTS: dict[str, LayoutTemplate] = {}

# 规则网格：等权行列，spans 自动生成
_GRID_SPECS: dict[str, tuple[str, int, int, str]] = {
    "grid_1x2": ("1×2 网格", 1, 2, "少量面板横向排开"),
    "grid_1x3": ("1×3 网格", 1, 3, "少量面板横向排开"),
    "grid_2x2": ("2×2 网格", 2, 2, "2–4 个面板，双变量比较"),
    "grid_2x3": ("2×3 网格", 2, 3, "2–6 个面板，按阅读方向选择"),
    "grid_3x2": ("3×2 网格", 3, 2, "2–6 个面板，按阅读方向选择"),
    "grid_2x4": ("2×4 网格", 2, 4, "面板较多、信息密度高"),
    "grid_3x3": ("3×3 网格", 3, 3, "面板较多、信息密度高"),
    "grid_4x3": ("4×3 网格", 4, 3, "面板较多、信息密度高"),
}

for _key, (_name, _rows, _cols, _use) in _GRID_SPECS.items():
    LAYOUTS[_key] = LayoutTemplate(
        key=_key,
        name_zh=_name,
        rows=_rows,
        cols=_cols,
        n_panels=_rows * _cols,
        regular=True,
        width_ratios=tuple(1.0 for _ in range(_cols)),
        height_ratios=tuple(1.0 for _ in range(_rows)),
        spans=_grid_spans(_rows, _cols),
        use_case=_use,
    )

# 不规则/主从版式：显式给出权重与占用格
LAYOUTS["main_plus"] = LayoutTemplate(
    key="main_plus",
    name_zh="主图 + 小图",
    rows=2,
    cols=2,
    n_panels=3,
    regular=False,
    width_ratios=(2.0, 1.0),
    height_ratios=(1.0, 1.0),
    spans=((0, 2, 0, 1), (0, 1, 1, 2), (1, 2, 1, 2)),
    use_case="一个大面板承载主结果，右侧两个小面板放支持数据",
)

LAYOUTS["t_shape"] = LayoutTemplate(
    key="t_shape",
    name_zh="T 形",
    rows=2,
    cols=2,
    n_panels=3,
    regular=False,
    width_ratios=(1.0, 1.0),
    height_ratios=(1.0, 1.0),
    spans=((0, 1, 0, 2), (1, 2, 0, 1), (1, 2, 1, 2)),
    use_case="顶部宽面板占通栏，下方两个支持面板",
)

LAYOUTS["l_shape"] = LayoutTemplate(
    key="l_shape",
    name_zh="L 形",
    rows=2,
    cols=2,
    n_panels=3,
    regular=False,
    width_ratios=(1.0, 1.0),
    height_ratios=(1.0, 1.0),
    spans=((0, 1, 0, 1), (0, 1, 1, 2), (1, 2, 0, 1)),
    use_case="顶部两个面板、左下一个面板，右下角留空",
)

LAYOUTS["top_wide_three"] = LayoutTemplate(
    key="top_wide_three",
    name_zh="上宽下三",
    rows=2,
    cols=3,
    n_panels=4,
    regular=False,
    width_ratios=(1.0, 1.0, 1.0),
    height_ratios=(1.2, 1.0),
    spans=((0, 1, 0, 3), (1, 2, 0, 1), (1, 2, 1, 2), (1, 2, 2, 3)),
    use_case="顶部一个宽面板，下方三个等宽面板",
)

LAYOUTS["bottom_wide_three"] = LayoutTemplate(
    key="bottom_wide_three",
    name_zh="上三下（底部宽）",
    rows=2,
    cols=3,
    n_panels=4,
    regular=False,
    width_ratios=(1.0, 1.0, 1.0),
    height_ratios=(1.0, 1.2),
    spans=((0, 1, 0, 1), (0, 1, 1, 2), (0, 1, 2, 3), (1, 2, 0, 3)),
    use_case="上方三个面板，底部一个宽面板",
)

LAYOUTS["wide_left"] = LayoutTemplate(
    key="wide_left",
    name_zh="宽左",
    rows=1,
    cols=2,
    n_panels=2,
    regular=False,
    width_ratios=(2.0, 1.0),
    height_ratios=(1.0,),
    spans=((0, 1, 0, 1), (0, 1, 1, 2)),
    use_case="主面板居左更宽，右侧窄面板放对照或细分",
)

LAYOUTS["wide_right"] = LayoutTemplate(
    key="wide_right",
    name_zh="宽右窄",
    rows=1,
    cols=2,
    n_panels=2,
    regular=False,
    width_ratios=(1.0, 2.0),
    height_ratios=(1.0,),
    spans=((0, 1, 0, 1), (0, 1, 1, 2)),
    use_case="左侧窄面板，主面板居右更宽",
)


def get_layout(key: str) -> LayoutTemplate:
    """按键取版式；未登记时给出明确报错和可用列表。"""
    k = key.lower()
    if k not in LAYOUTS:
        raise KeyError(f"未登记的版式: {key!r}；可用: {', '.join(sorted(LAYOUTS))}")
    return LAYOUTS[k]


def list_layouts(regular: bool | None = None) -> list[str]:
    """列出版式键；regular 为 True/False 时只列规则或不规则版式。"""
    if regular is None:
        return sorted(LAYOUTS)
    return sorted(k for k, tpl in LAYOUTS.items() if tpl.regular == regular)


# ---------------------------------------------------------------------------
# 二、面板间距
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Gutter:
    """面板间距，对应 GridSpec 的 wspace/hspace（相对子图宽/高的比例）。"""

    name_zh: str
    wspace: float
    hspace: float
    use_case: str


GUTTERS: dict[str, Gutter] = {
    "compact": Gutter(
        "紧凑", 0.12, 0.12,
        "信息密度高、需跨面板直接对比，或面板数较多时",
    ),
    "standard": Gutter(
        "标准", 0.25, 0.25,
        "默认档，适用大多数多面板图",
    ),
    "loose": Gutter(
        "宽松", 0.40, 0.40,
        "面板类型差异大（如深浅相邻）、需明显视觉分组，或标签/图例靠近边界需要呼吸空间时",
    ),
}

DEFAULT_GUTTER = "standard"


# ---------------------------------------------------------------------------
# 三、面板比例
# ---------------------------------------------------------------------------

ASPECT_RATIOS: dict[str, float] = {
    "1:1": 1.0,
    "4:3": 4.0 / 3.0,
    "3:2": 1.5,
    "16:9": 16.0 / 9.0,
    "3:4": 3.0 / 4.0,
}
# 取值直接查 ASPECT_RATIOS 字典，不再包一层 get_aspect_ratio（原生优先）。


# ---------------------------------------------------------------------------
# 四、有效分辨率
# ---------------------------------------------------------------------------

MIN_EFFECTIVE_DPI = 300   # 面板在最终物理尺寸下的有效 DPI 下限
MIN_GLYPH_PT = 5          # 面板内文字最小字号


def effective_dpi(pixel_width_px: float, physical_width_inch: float) -> float:
    """面板在最终物理尺寸下的有效 DPI。"""
    if physical_width_inch <= 0:
        raise ValueError("物理宽度必须为正数")
    if pixel_width_px <= 0:
        raise ValueError("像素宽度必须为正数")
    return pixel_width_px / physical_width_inch


def check_panel_dpi(
    pixel_width_px: float,
    physical_width_inch: float,
    min_dpi: int = MIN_EFFECTIVE_DPI,
) -> tuple[bool, float]:
    """返回 (是否合格, 有效 DPI)；低于阈值即不合格，应换更高分辨率原图，不放大凑数。"""
    dpi = effective_dpi(pixel_width_px, physical_width_inch)
    return dpi >= min_dpi, dpi


# ---------------------------------------------------------------------------
# 五、按版式构建子图
# ---------------------------------------------------------------------------


def build_axes(
    fig,
    layout_key: str,
    gutter: str = "standard",
    width_ratios: tuple[float, ...] | None = None,
    height_ratios: tuple[float, ...] | None = None,
) -> list:
    """按版式在给定 Figure 上用 GridSpec 创建子图，返回按编号顺序的 Axes 列表。

    gutter 显式选择面板间距，取值 compact/standard/loose，含义与适用场景见
    GUTTERS；缺省为 DEFAULT_GUTTER（standard）。建议调用时显式写出，让排版
    意图清晰可追溯。width_ratios/height_ratios 可覆盖版式默认权重。

    示例：
        axes = build_axes(fig, "grid_2x2", gutter="compact")

    此处不放置字母或文字：编号用 journal_formats.panel_labels 生成后，由绘图
    脚本按其字体配置放置，保证字体与字号统一。
    """
    tpl = get_layout(layout_key)
    if gutter not in GUTTERS:
        raise KeyError(f"未登记的间距档: {gutter!r}；可用: {', '.join(GUTTERS)}")
    g = GUTTERS[gutter]

    gs = fig.add_gridspec(
        nrows=tpl.rows,
        ncols=tpl.cols,
        width_ratios=tuple(width_ratios) if width_ratios else tpl.width_ratios,
        height_ratios=tuple(height_ratios) if height_ratios else tpl.height_ratios,
        wspace=g.wspace,
        hspace=g.hspace,
    )
    return [fig.add_subplot(gs[r0:r1, c0:c1]) for (r0, r1, c0, c1) in tpl.spans]


# ---------------------------------------------------------------------------
# 六、按目标期刊协调几何与标签规则
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ResolvedLabelSpec:
    """归一化后的面板标签规则，可直接驱动 journal_formats.panel_labels。"""

    case: str            # "lower" / "upper"，已把 either/None 解析为默认
    bold: bool           # 本 skill 面板标签固定加粗
    parenthesized: bool  # 是否带括号，如 (A)


def _resolve_label_case(panel_spec) -> str:
    """把期刊 PanelLabelSpec 的 case 归一化为 panel_labels 可用的 lower/upper。"""
    if panel_spec is not None and panel_spec.case == "upper":
        return "upper"
    # lower、either（两者皆可）、None（未写明）统一回退默认小写
    return "lower"


def build_axes_for_journal(
    fig,
    journal_key: str,
    layout_key: str,
    gutter: str = DEFAULT_GUTTER,
    width_ratios: tuple[float, ...] | None = None,
    height_ratios: tuple[float, ...] | None = None,
) -> tuple[list, ResolvedLabelSpec]:
    """按目标期刊要求构建多面板，返回 (axes, ResolvedLabelSpec)。

    几何（网格/间距/比例）完全复用 build_axes；标签规则取 journal_requirements
    中该期刊的 PanelLabelSpec 并归一化：期刊要求大写则大写、要求括号则带括号，
    未写明或两者皆可时回退本 skill 默认（小写、加粗）。字母本身仍由
    journal_formats.panel_labels 生成，本函数不直接写文字。

    依赖为延迟导入，不影响本模块在纯标准库下读取版式数据；也不让
    journal_requirements 反向依赖本模块，保持“上层协调、下层数据”的方向。
    """
    try:
        from journal_requirements import get_journal
    except ImportError:  # 作为包导入时回退相对导入
        from .journal_requirements import get_journal

    req = get_journal(journal_key)
    axes = build_axes(
        fig,
        layout_key,
        gutter=gutter,
        width_ratios=width_ratios,
        height_ratios=height_ratios,
    )
    panel_spec = req.panel_label
    label_spec = ResolvedLabelSpec(
        case=_resolve_label_case(panel_spec),
        bold=True,  # 面板标签固定加粗，即使期刊未写明
        parenthesized=bool(panel_spec is not None and panel_spec.parenthesized),
    )
    return axes, label_spec


# ---------------------------------------------------------------------------
# 命令行自查：python multi_panel_layout.py
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print(
        f"版式总数: {len(LAYOUTS)}（规则 {len(list_layouts(True))} / "
        f"不规则 {len(list_layouts(False))}）"
    )
    for key, tpl in LAYOUTS.items():
        print(
            f"[{key}] {tpl.name_zh} | 面板 {tpl.n_panels} | "
            f"网格 {tpl.rows}×{tpl.cols} | {tpl.use_case}"
        )
    print("间距档：")
    for _gk, _g in GUTTERS.items():
        print(f"  {_gk}（{_g.name_zh}） w/hspace={_g.wspace}/{_g.hspace}；{_g.use_case}")
    print("面板比例:", ", ".join(ASPECT_RATIOS))
    _w_in = 57.0 / 25.4
    _ok, _dpi = check_panel_dpi(600, _w_in)
    print(f"600 px @ 57 mm -> 有效 {_dpi:.0f} DPI，合格={_ok}")
