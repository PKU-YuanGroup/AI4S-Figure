"""科研绘图色卡体系。

集中管理离散色卡与语义角色，供绘图脚本统一取色：
1. 离散色卡：本模块只维护注册表与取色守卫，具体色卡由其他模块导入时注册
   （柔和色见 pastel_palette.py，导入即注册 13 组 pastel_01 … pastel_13）；
2. 语义角色：中性 / 信号 / 强调 / 正向 / 负向；
3. 使用规则：取色数量必须与类别数匹配，不足时报错，不静默截断或循环复用；
   后续增加类别时保持已有类别的颜色映射稳定。

使用规则（硬性）：
- 不在绘图脚本里写未登记色值，新增色卡一律先 register_palette 再取；
- 红/绿不得作为唯一编码，正负方向须同时配合文字标签或形状；
- 取色须显式指定色卡名，本模块不提供隐式默认色卡。

设计目标：仅依赖 Python 标准库；未安装 matplotlib 时也可直接取色。

用法
----
import pastel_palette  # 导入即注册柔和色卡
from color_palette import get_colors

colors = get_colors("pastel_01", n=4)
ax.bar(labels, values, color=colors)
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    """一张离散色卡。"""

    name: str
    colors: tuple[str, ...]
    description: str
    colorblind_safe: bool = True


# 色卡注册表：初始为空，具体色卡由专用模块（如 pastel_palette）导入时注册。
PALETTES: dict[str, Palette] = {}

# 语义角色色：跨图复用同一含义，避免同色不同义。
SEMANTIC_COLORS: dict[str, str] = {
    "neutral": "#7F7F7F",   # 参考/基线
    "signal": "#0072B2",    # 主信号/关键系列
    "accent": "#D55E00",    # 强调/标注
    "positive": "#009E73",  # 正向变化
    "negative": "#C44E52",  # 负向变化（须配文字/符号，不单独靠红绿）
}


def register_palette(palette: Palette) -> None:
    """注册新色卡。"""
    PALETTES[palette.name.lower()] = palette


def get_palette(name: str) -> Palette:
    """取整张色卡；未登记时报错并列出可选项。"""
    key = name.lower()
    if key not in PALETTES:
        available = ", ".join(sorted(PALETTES)) or "(空，请先导入注册模块)"
        raise KeyError(f"未登记的色卡: {name!r}；当前可用: {available}")
    return PALETTES[key]


def get_colors(name: str, n: int | None = None) -> list[str]:
    """取色卡前 n 个颜色。

    n 缺省返回整卡；n 超过色卡容量时明确报错，提示换更大色卡或合并类别，
    绝不静默截断、循环复用或自动插值。
    """
    palette = get_palette(name)
    if n is None:
        return list(palette.colors)
    if n <= 0:
        raise ValueError("取色数量 n 必须为正整数")
    if n > len(palette.colors):
        raise ValueError(
            f"色卡 {palette.name!r} 仅有 {len(palette.colors)} 色，"
            f"无法满足 {n} 个类别；请换色卡、合并类别或先登记新色卡"
        )
    return list(palette.colors[:n])


def get_semantic_color(role: str) -> str:
    """按语义角色取色；角色未定义时报错。"""
    key = role.lower()
    if key not in SEMANTIC_COLORS:
        available = ", ".join(sorted(SEMANTIC_COLORS))
        raise KeyError(f"未定义的语义角色: {role!r}；当前可用: {available}")
    return SEMANTIC_COLORS[key]


# ---------------------------------------------------------------------------
# 命令行自查：python color_palette.py
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import pastel_palette

    # 直接以脚本运行时本模块名为 __main__，与 pastel_palette 内部导入的
    # color_palette 是两个模块对象；这里显式把色卡注册到当前实例。
    for _palette in pastel_palette.PASTEL_PALETTES:
        register_palette(_palette)

    for key, palette in PALETTES.items():
        print(f"[{key}] {palette.description}（{len(palette.colors)} 色）")
        print("  ", ", ".join(palette.colors))
    print("[semantic]", SEMANTIC_COLORS)

    # 校验报错路径
    try:
        get_colors("pastel_01", n=99)
    except ValueError as exc:
        print("overflow guard:", exc)
