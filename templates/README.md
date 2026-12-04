# 案例库

`templates/` 是 yuankong-plot 的**单脚本案例库**：一图一文件，无子文件夹、无附属数据文件。每个案例自包含、可直接运行，演示如何调用 `scripts/` 下的 skill 模块完成论文级绘图。

## 既有通用案例

| 脚本 | 图型 |
| --- | --- |
| `advanced_dumbbell.py` | 高级哑铃图（内置 9 套配色，可选 scheme） |
| `bar_chart.py` | 柱状图 |
| `box_scatter.py` | 箱线散点图 |
| `decay_curve.py` | 点线图 |
| `gradient_bar.py` | 垂直渐变分组柱状图 |
| `grouped_bar.py` | 多因子索引柱状图 |
| `hist.py` | 分布直方图 |
| `multifactor_bar.py` | 多因子分组柱状图 |
| `nested_bar.py` | 嵌套柱状图 |
| `pie_chart.py` | 饼图 |
| `stacked_bar.py` | 堆叠柱状图 |
| `heatmap_01.py` … `heatmap_08.py` | 8 个既有热图案例 |

## Origin 模板案例（003–037）

以下 35 个案例均从对应 OPJU 的 Book 提取数据，再转为 yuankong-plot 的 Python/Matplotlib 单脚本。**Origin 只承担只读数据提取，不参与脚本运行或绘图。** 文件名不重复；图型相近但来源不同的案例分别保留。

| 期数 | 脚本 | 图型 | 使用的 Book 数据 |
| --- | --- | --- | --- |
| 003 | `hierarchical_edge.py` | 分层边捆绑图 | `Book1 / Sheet1`、`Book1 / data_index` |
| 004 | `spiral_bar.py` | 螺旋条形图 | `Book1 / Sheet1` |
| 005 | `chord_diagram.py` | 弦图 | `Book1 / Sheet1` |
| 006 | `unbalanced_box.py` | 不平衡分组箱线图 | `Book1 / Sheet1` |
| 007 | `radial_bundle.py` | 径向分层边捆绑图 | `Book1 / Sheet1`、`Book1 / Sheet2` |
| 008 | `waterfall_3d.py` | 3D 瀑布图 | `Book1 / Sheet1` |
| 009 | `marginal_scatter.py` | 边际分布散点图 | `Book1 / Sheet1` |
| 010 | `bullet_chart.py` | 子弹图 | `Book1 / Sheet1` |
| 011 | `density_scatter.py` | 点密度散点图 | `Book1 / Sheet1` |
| 012 | `ridge_line.py` | 山脊线图 | `Book1 / Sheet1` |
| 013 | `bubble_matrix.py` | 矩阵气泡图 | `MatrixBubble / Sheet1` |
| 014 | `heat_map.py` | 热图 | `Book1 / Sheet1` |
| 015 | `error_bar.py` | 误差棒柱状图 | `Book1 / Sheet1` |
| 016 | `point_line.py` | 点线图 | `Book1 / Sheet1` |
| 017 | `triaxial_bar.py` | 三系列柱状图 | `Book1 / Sheet1` |
| 018 | `bubble_scatter.py` | 气泡散点图 | `Book1 / Sheet1` |
| 019 | `dual_axis.py` | 双轴柱线图 | `Book1 / Sheet1` |
| 020 | `stacked_column.py` | 带正负值的堆叠柱状图 | `Book1 / Sheet1` |
| 021 | `error_line.py` | 误差折线图 | `Book1 / Sheet1` |
| 022 | `scatter_line.py` | 带拟合与置信带的散点折线图 | `Book2 / Raw Data` |
| 023 | `scatter_3d.py` | 3D 散点图 | `Book1 / Sheet1` |
| 024 | `wind_vector.py` | 风速矢量图 | `Book1 / Sheet1` |
| 025 | `grouped_box.py` | 分组箱线图 | `Book5 / CC.MI` |
| 026 | `horizontal_bar.py` | 横向分组柱状图 | `Book1 / Sheet1` |
| 027 | `bar_map.py` | 地图堆叠柱状图 | `Map1A / EU1`、`Book266 / Sheet1` |
| 028 | `offset_line.py` | Y 偏移堆叠折线图 | `Book1 / Sheet1` |
| 029 | `sankey_diagram.py` | 分组桑基图 | `Book1 / Sheet1` |
| 030 | `sunburst_chart.py` | 颜色映射旭日图 | `Book621 / Sheet1` |
| 031 | `lollipop_chart.py` | 双年份棒棒糖图 | `Book1 / Sheet1` |
| 032 | `trend_scatter.py` | 趋势拟合散点图 | `Book1 / Sheet1` |
| 033 | `surface_3d.py` | 带投影的 3D 颜色映射曲面图 | `Book1 / Sheet1` |
| 034 | `donut_chart.py` | 多年份缺口环形图 | `Book1 / Sheet1` |
| 035 | `area_chart.py` | 多系列面积图 | `Book1 / Sheet1` |
| 036 | `population_pyramid.py` | 人口金字塔图 | `Book1 / Sheet1` |
| 037 | `wall_3d.py` | 3D 墙形图 | `Book1 / Sheet1` |

001、002 期源目录为空，因此本批没有对应案例。

### 本批数据口径

- 014 期保留 Book 中 `-1` 至 `1` 的相关系数，不套用示例图中不一致的色条数值。
- 020 期保留 Book 中的负值并进行正负堆叠，不取绝对值。
- 031 期只使用示例明确展示的 14 个国家及 2009、2019 两年。
- 036 期示例中的总人数不在 Book 中，复现案例不补写该总数。
- 拟合报表、重复派生表及与示例无关的 Book 不重复入库；拟合线图所用区间数据仍保留在相应脚本内。

## 统一约定

- **自包含**：数据经压缩后内置，运行时不读取 OPJU、PNG、CSV 或网络资源；用相对路径 `Path(__file__).resolve().parent.parent / "scripts"` 定位 skill 模块，不写死绝对路径。
- **运行**：`python <case>.py [--output 输出路径不含扩展名]`；默认导出到系统临时目录，不在 `templates/` 留运行图。
- **命名**：英文、不超过 3 个单词，单词间用下划线连接。
- **取色**：通过色卡注册体系取色。四色系 13 组 `pastel_01` … `pastel_13` 见 `scripts/pastel_palette.py`；五色系 27 组 `quint_01` … `quint_27` 见 `scripts/quint_palette.py`。
- **导出**：走 `journal_formats.export_figure`，默认 300 dpi、RGB JPG。
- **契约门**：本批 35 个案例均在脚本内定义同名 `InputContract`，渲染前将数据整理为校验表并调用 `validate_input`；不通过即终止，不静默改数或兼容错误结构。
- **复用**：替换内嵌数据时同时检查字段语义、数据粒度和契约；模板只提供结构与样式先验，不替用户决定图型、统计方法或结论。

## 边界

- 早期部分案例数据为参考图目视或像素数字化的近似值，科学分析前须替换为实测数据；上表 Origin 003–037 案例使用真实 Book 数据。
- 案例不绘制流程、机制、示意类非数据图。
