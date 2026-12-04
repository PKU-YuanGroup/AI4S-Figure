# 公开示例数据

本目录存放与 `templates/` 案例对应的**公开示例数据**，供快速上手与自动化测试使用。

- 数据来源于各模板内置 demo（多为参考图目视/像素数字化的近似值），仅作结构与样式演示，**科学分析前须替换为实测数据**。
- 列按 dtype 角色映射（数值/分类/时间），不按列位置猜测；渲染前过 `chart_selector.validate_input` 契约门。
- 你的私有实验数据请放在 `data/private/`（已被 `.gitignore` 排除，不会发布）。

## 文件对照
| 文件 | 对应模板 | 结构 |
|---|---|---|
| `bar_chart.csv` | `templates/bar_chart.py` | 1 分类 + 1 数值 |
| `grouped_bar.csv` | `templates/grouped_bar.py` | 2 分类 + 1 数值 |
| `pie_chart.csv` | `templates/pie_chart.py` | 1 分类 + 1 数值（百分比） |
