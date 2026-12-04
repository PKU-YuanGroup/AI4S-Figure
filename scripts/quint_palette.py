"""五色系色卡库（27 组、每组 5 个低饱和色）。

与四色系 pastel_palette.py 明确区分：
- 四色系 key 为 `pastel_01` … `pastel_13`，每组 4 色；
- 五色系 key 为 `quint_01` … `quint_27`（quint = 五个一组），每组 5 色。

本模块只承载数据并在导入时自动注册到 color_palette 的统一注册表，取色仍走
color_palette.get_colors，保持“一个入口取色”的约定，不另造取色函数。

命名约定：
- 程序 key 用英文 `quint_01` … `quint_27`，可直接作为 get_colors 的参数；
- 中文序号名（如 “五·01.青蓝湖色”）保存在 Palette.description，便于人读对照。

用法
----
import quint_palette  # 导入即完成注册
from color_palette import get_colors
colors = get_colors("quint_01", n=5)
"""

from __future__ import annotations

from color_palette import Palette, register_palette

# (key, 中文序号名, 5 个 HEX)
_QUINT_DATA: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("quint_01", "五·01.青蓝湖色", ("#1A7878", "#3A9898", "#5AB8B8", "#8AD0D0", "#BAE5E5")),
    ("quint_02", "五·02.森系墨绿", ("#245532", "#447542", "#649552", "#94B582", "#C4D5B2")),
    ("quint_03", "五·03.灰紫丁香", ("#523A78", "#725A98", "#927AB8", "#B29AD8", "#D2C0E8")),
    ("quint_04", "五·04.豆沙玫瑰", ("#984A58", "#B86A78", "#D88A98", "#E8AAB8", "#F8CCD8")),
    ("quint_05", "五·05.橄榄黄绿", ("#787822", "#989832", "#B8B842", "#D0D072", "#E8E8A2")),
    ("quint_06", "五·06.砖红暖棕", ("#A83C32", "#C85C42", "#E87C52", "#F2A082", "#F9C8B2")),
    ("quint_07", "五·07.中性灰蓝", ("#4A5A68", "#6A7A88", "#8A9AA8", "#B0BCC8", "#D8DEE8")),
    ("quint_08", "五·08.暖橙金棕", ("#D47822", "#E49832", "#F4B842", "#FAD072", "#FDE8A2")),
    ("quint_09", "五·09.深海蓝系", ("#1A4778", "#3A6798", "#5A87B8", "#8AB0D8", "#BBD0E8")),
    ("quint_10", "五·10.灰紫鸢尾", ("#F3EEF7", "#DDD2E8", "#C3B2D6", "#A691BF", "#84709C")),
    ("quint_11", "五·11.姜黄暖棕", ("#FBF6E9", "#F2E4C2", "#E6CE8F", "#D4AE5A", "#B0883E")),
    ("quint_12", "五·12.烟粉豆沙", ("#F9F0F0", "#EBD5D5", "#D9B8B8", "#C29595", "#9E7373")),
    ("quint_13", "五·13.雾蓝灰紫", ("#F0F2F7", "#D8DDE8", "#B9C0D3", "#959EBA", "#717A97")),
    ("quint_14", "五·14.橄榄卡其", ("#F3F1E8", "#DCD8C7", "#C2BCA3", "#A39C7E", "#7D7658")),
    ("quint_15", "五·15.青灰冷调", ("#F0F5F4", "#D6E2E0", "#B4C7C4", "#8DA8A4", "#698581")),
    ("quint_16", "五·16.奶雾蓝灰", ("#EEF4F8", "#C8DCE6", "#9EB8C9", "#738FA3", "#4F6475")),
    ("quint_17", "五·17.燕麦奶咖", ("#F8F2E9", "#EBDFCF", "#D9C7AE", "#BFA687", "#9A8265")),
    ("quint_18", "五·18.抹茶雾绿", ("#EEF5EA", "#CEE0C3", "#A9C19D", "#829E77", "#5E7A56")),
    ("quint_19", "五·19.泳池水青", ("#F0FAFC", "#B9E4EC", "#6FC0D1", "#357E91", "#144D5C")),
    ("quint_20", "五·20.古籍苔绿", ("#F4EFD9", "#D8D2A7", "#A9B482", "#6F7F5A", "#3C4733")),
    ("quint_21", "五·21.藏青校服", ("#F0F4F8", "#A9BCCE", "#5C7C99", "#2D4A6B", "#122438")),
    ("quint_22", "五·22.樱粉步道", ("#FCEEF3", "#F8C8D8", "#F092B0", "#E15A81", "#B93A60")),
    ("quint_23", "五·23.橘子汽水", ("#FFF4E0", "#FFD9A8", "#FFB366", "#FF8C2E", "#E66A14")),
    ("quint_24", "五·24.礼堂幕红", ("#F7E9E9", "#E2A9A9", "#BE6363", "#8B2A2A", "#501313")),
    ("quint_25", "五·25.晴空球场", ("#F0F9FF", "#B9E0FF", "#73BFFF", "#3A92E6", "#1A5FB0")),
    ("quint_26", "五·26.旧书纸棕", ("#F8F4EC", "#E8DCC8", "#D2BFA3", "#B89B7A", "#8B6E54")),
    ("quint_27", "五·27.紫藤花廊", ("#F5EEF8", "#E1CFF0", "#C299E0", "#9C5FC9", "#7339A3")),
)

# 保留 Palette 对象，便于直接引用
QUINT_PALETTES: tuple[Palette, ...] = tuple(
    Palette(
        name=key,
        colors=colors,
        description=zh_name,
        colorblind_safe=False,
    )
    for key, zh_name, colors in _QUINT_DATA
)

# 导入即注册
for _palette in QUINT_PALETTES:
    register_palette(_palette)


def list_quint() -> list[str]:
    """返回全部五色系色卡的英文 key。"""
    return [p.name for p in QUINT_PALETTES]


# ---------------------------------------------------------------------------
# 命令行自查：python quint_palette.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    for palette in QUINT_PALETTES:
        print(f"[{palette.name}] {palette.description} | {', '.join(palette.colors)}")
    print("共", len(QUINT_PALETTES), "组五色系色卡，已注册到 color_palette")
