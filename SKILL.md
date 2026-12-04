---
name: yuankong-plot
description: 用 Python 创建和修改科研图表，交付可复现代码、可编辑 Matplotlib 对象及高质量导出。Use when the user explicitly requests Python, Matplotlib, seaborn, Python plotting code, or editable Python figures.
---

# 元空 Python 科研绘图

本 Skill 用于 Python 原生科研绘图，基于 Matplotlib 交付可复现代码、可编辑对象与高质量导出。

## 工作流程

1. 明确分析目的、受众、输入文件、字段含义、单位、图型、修改要求与交付格式。
   常见输入为 CSV、Excel、NumPy 文件；先确认格式与读取依赖，再按
   [数据处理契约](references/data-contract.md)盘点数据。只有歧义会改变图意或
   统计解释时才追问。
2. 默认使用全部用户提供的观测并保留源文件；任何筛选、排除、聚合、归一化、
   拟合或统计计算都显式说明规则、理由与影响，并记录数据量变化。
3. 按分析目的选择图型，不因已有模板迁就数据。优先用户确认的样式或其参考图，
   无参考时使用克制、清晰的科研默认。复用模板、参考图或绘图脚本时，先按
   [模板适配契约](references/template-contract.md)判定复用等级。不得虚构单位、
   重复、误差、显著性或结论。
4. 复用模板创建正式任务时，使用 [init_task.py](scripts/init_task.py) 初始化
   独立工作区，生成工作脚本、`role_map.json` 和初始 manifest。初始化只接受
   已在中央契约表注册的模板；用户通过 `role_map.json` 显式声明字段角色、
   分类顺序、单位、色卡和语言，不按列位置猜测字段；原始模板库保持只读。
5. 项目存在共享绘图 API 时优先复用，否则按需使用 Matplotlib、pandas、NumPy、
   SciPy 或 seaborn。**原生 API 优先**：Matplotlib 已提供且语义清晰的操作直接
   调用，不为改名、统一参数或减少一行代码而包装。只有在多工作流重复出现、需跨
   对象协调、能阻止静默错误或原生无对应能力时才新增封装，并附源码与测试。样式
   设置限制作用域（如 `rc_context`），返回可编辑的 `Figure`、`Axes` 与相关
   artist；数据变换与样式操作分离，修改已有图时保留未指定的设置。
6. 实际创建或修改图表时，交付可运行的英文命名 Python 脚本、实际输出文件及
   依赖与运行命令；只咨询代码或图型原理时不额外生成文件。以 Python 3.10+
   为最低目标并记录实际测试版本，使用可移植路径与确定性示例；可选依赖检测
   缺失并给出安装提示或有说明的回退方案。
7. 按[质量检查清单](references/quality-checklist.md)验证图形与导出；已接入完整
   工作流的模板使用 [figure_audit.py](scripts/figure_audit.py) 自动审计契约、
   输出文件、RGB 通道和像素尺寸，并将结果写入 `.yuankong/audit.json`。截图不能
   单独作为验收证据。

## 默认值与边界

- 未指定格式时默认导出 300 dpi、RGB 的 JPG，不使用矢量格式；不无条件使用
  `bbox_inches="tight"`（可能改变实际尺寸）；导出后保留可编辑 `Figure`，不提前关闭。
- 只绘制基于数据的 Python 图表（柱状、条形、折线、散点、分布、热图、降维等），
  不绘制流程图、机制图、示意图、模型图、图形摘要等非数据图，遇到这类需求明确说明不支持。
- 颜色统一通过 [color_palette.py](scripts/color_palette.py) 取色：取色数量与
  类别数不匹配时报错，不静默截断或循环复用；增加类别时保持已有颜色映射稳定。
  内置两套低饱和色卡，均为导入即注册、取色前先 import 对应模块：
  - 四色系：13 组 `pastel_01` … `pastel_13`，每组 4 色，见
    [pastel_palette.py](scripts/pastel_palette.py)；
  - 五色系：27 组 `quint_01` … `quint_27`，每组 5 色，见
    [quint_palette.py](scripts/quint_palette.py)。
- 显式处理中文文本与 Unicode 负号；缺少字体或字形时如实报告，不承诺不同机器呈现一致。
- 缺失、非有限值、重复与疑似异常值只标记和报告，不自动删改、不修改源数据；
  大数据用栅格化点、hexbin、密度图或规则聚合，不随机抽样（详见
  [数据处理契约](references/data-contract.md)）。
- 模板只提供视觉或结构先验，不决定图型、字段语义、统计方法、数据排除或科学结论；
  未通过真实数据运行与验收的模板不得声称已验证。
- 正式任务默认在独立工作区中进行：`data/` 存放输入，`figures/` 存放输出，
  `.yuankong/` 存放 manifest、运行记录和审计结果；不得直接修改原始模板。
- 图内默认不显示顶部大标题；需要标题时通过 `--title` 显式指定。
- 中央契约表当前注册 10 个模板；完整数据调用工作流已在 `grouped_bar` 模板
  完成试点和回归，其他模板按同一接口逐步接入，未接入前不得声称已支持自动审计。
- 专用图型写明数据假设、可选依赖、限制与不支持的修改项；未在当前环境运行的
  工作流不标记为已测试；共享 API 中未实现的候选函数不得当作可导入接口。

## 按需读取

- 绘图前先填 [绘图目的与图型决策](references/figure-contract.md)，再动手写代码。
- 数据处理与语义盘点（字段角色、粒度、重复结构、分布诊断、可绘制性、审计）见
  [数据处理契约](references/data-contract.md)。
- 模板复用等级判定见 [模板适配契约](references/template-contract.md)。
- 坐标轴、多面板排版与期刊双重校准见 [style-rules.md](references/style-rules.md)。
- 物理尺寸、字体与导出走 [journal_formats.py](scripts/journal_formats.py)；期刊
  投稿硬指标查 [journal_requirements.py](scripts/journal_requirements.py)。
- 多面板版式与组图排版见 [multi_panel_layout.py](scripts/multi_panel_layout.py)，
  按期刊同时确定几何与标签用其中的 `build_axes_for_journal`。
- 判图与输入契约校验走 [chart_selector.py](scripts/chart_selector.py)，不满足即硬
  报错，不按列位置猜测；已注册契约的模板使用 `InputContract`（字段角色数、
  正负值、有限性、缺失、唯一组合、分类水平数、长/宽表、`color_role`），
  渲染前必须先过 `validate_input` 门，不通过即终止；公共数据读取使用
  `read_table`，颜色一律通过 [color_palette.py](scripts/color_palette.py)。
- 任务初始化走 [init_task.py](scripts/init_task.py)，负责创建工作区、复制模板、
  生成空白 `role_map.json` 和带模板哈希的 manifest。
- 角色映射规则走 [mapping.py](scripts/mapping.py)，负责加载并校验字段角色、
  分类顺序、单位、标签、色卡登记和语言；色卡容量由实际取色函数守卫。
- 工作区元数据读写走 [task_meta.py](scripts/task_meta.py)，统一管理 manifest、
  运行记录和 audit。
- 自动审计走 [figure_audit.py](scripts/figure_audit.py)，重新校验契约并检查输出
  文件、RGB 通道和像素尺寸；默认只审计 manifest 中的最近一次运行。
- 验收按 [质量检查清单](references/quality-checklist.md)。
- 案例统一放在 `templates/`，规则见 [templates/README.md](templates/README.md)：
  一图一文件、自包含、可直接运行，文件名用英文、不超过 3 个单词。

## 标准命令示例

```text
python scripts/init_task.py --id grouped_bar --workspace task_001

python task_001/grouped_bar.py --input task_001/data/sample.xlsx `
  --mapping task_001/role_map.json --language zh `
  --output task_001/figures/result

python scripts/figure_audit.py --workspace task_001
```

## 最小代码模式

```python
import matplotlib.pyplot as plt

def make_figure(labels, values):
    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    bars = ax.bar(labels, values)
    ax.set_xlabel("Category")
    ax.set_ylabel("Value")
    return fig, ax, bars
```

将创建图形与创建后的编辑分开，使调用者能在导出前检查和修改坐标轴、artist、
图例、注释与布局。验收前按数据处理契约和质量检查清单记录数据审计、数据变换
及未解决事项。
