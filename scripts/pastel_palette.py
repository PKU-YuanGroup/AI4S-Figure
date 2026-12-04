"""柔和色卡库（13 组低饱和马卡龙配色）。

本模块只承载数据并在导入时自动注册到 color_palette 的统一注册表，取色仍走
color_palette.get_colors，保持“一个入口取色”的约定，不另造取色函数。

命名约定：
- 程序 key 用英文 `pastel_01` … `pastel_13`，可直接作为 get_colors 的参数；
- 中文序号名（如 “01.樱雾芋圆”）保存在 Palette.description，便于人读对照。

每组含 4 个色值，均为低饱和柔和色，适合浅色背景的论文 / 报告配图。

用法
----
import pastel_palette  # 导入即完成注册
from color_palette import get_colors
colors = get_colors("pastel_01", n=4)
"""

from __future__ import annotations

from color_palette import Palette, register_palette

# (key, 中文序号名, 4 个 HEX)
_PASTEL_DATA: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("pastel_01", "01.樱雾芋圆", ("#F5B7B1", "#D7BDE2", "#FDEDEC", "#E8DAEF")),
    ("pastel_02", "02.莓果云絮", ("#F1948A", "#FADBD8", "#FDEDEC", "#D5F5E3")),
    ("pastel_03", "03.芋泥奶芙", ("#E5CFF7", "#FFE2F0", "#E0F7FA", "#F9F0D9")),
    ("pastel_04", "04.冰川奶蓝", ("#B8E0F9", "#D0E9FA", "#FFFDD8", "#E8F5FF")),
    ("pastel_05", "05.杏雨苔痕", ("#F9E79F", "#D4EEDF", "#FAD7A0", "#AED6BF")),
    ("pastel_06", "06.柠风薄荷", ("#ABEBC6", "#AED6F1", "#F9E79F", "#D5F5E3")),
    ("pastel_07", "07.栗雾奶咖", ("#E6D5C4", "#EDE0D4", "#F2E9DF", "#DCC7B7")),
    ("pastel_08", "08.桃雾奶霜", ("#F5B8B8", "#FADBD8", "#D4E6F1", "#C39BD3")),
    ("pastel_09", "09.橘柚清光", ("#F8C471", "#FAD7A0", "#F9E79F", "#F5CBA7")),
    ("pastel_10", "10.紫雾轻岚", ("#DCCDF2", "#E7DDEA", "#F2D6E2", "#F7F3ED")),
    ("pastel_11", "11.青柠微风", ("#D3E8B7", "#ECF7E1", "#CDE7FA", "#FFF4B6")),
    ("pastel_12", "12.茶露青岚", ("#B7C8A8", "#E8E3CC", "#CBBF9E", "#A38E7A")),
    ("pastel_13", "13.莓趣薄荷", ("#F6B6C6", "#D9C6F2", "#BFE9F2", "#B8E7D2")),
)

# 保留 Palette 对象，便于直接引用
PASTEL_PALETTES: tuple[Palette, ...] = tuple(
    Palette(
        name=key,
        colors=colors,
        description=zh_name,
        colorblind_safe=False,
    )
    for key, zh_name, colors in _PASTEL_DATA
)

# 导入即注册
for _palette in PASTEL_PALETTES:
    register_palette(_palette)


def list_pastel() -> list[str]:
    """返回全部柔和色卡的英文 key。"""
    return [p.name for p in PASTEL_PALETTES]


# ---------------------------------------------------------------------------
# 命令行自查：python pastel_palette.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    for palette in PASTEL_PALETTES:
        print(f"[{palette.name}] {palette.description} | {', '.join(palette.colors)}")
    print("共", len(PASTEL_PALETTES), "组柔和色卡，已注册到 color_palette")
