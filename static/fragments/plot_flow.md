# 提示片段：绘图主流程

按以下顺序执行，任何一步不满足即停止并报告，不静默降级。

1. **明确目的**：分析目的、受众、输入文件、字段含义、单位、图型、交付格式。仅当歧义会改变图意或统计解释时才追问。
2. **数据盘点**：读取 `static/core/data_contract.md`，按 dtype 盘点字段角色，检查缺失/非有限/重复。
3. **选图型**：按科学问题选图型，不因已有模板迁就数据。判图走 `scripts/chart_selector.py`。
4. **模板判定**：若复用模板，读取 `static/core/template_reuse.md`，写明复用级别与字段映射。
5. **绘图**：Matplotlib 原生 API 优先；颜色经 `color_palette.register_palette` 登记后 `get_colors` 取色；字体/尺寸走 `journal_formats.apply_rc_params` / `get_figsize`。
6. **契约门**：渲染前 `chart_selector.validate_input`，不通过即终止。
7. **导出**：走 `journal_formats.export_figure`，遵守 `static/core/export_contract.md`。
8. **验收**：按 `references/quality-checklist.md` 逐项核对，报告未完成的检查。

## 禁止
- 不用 R/其他后端冒充 Python 出图。
- 不绘制流程图、机制图、示意图、模型图、图形摘要等非数据图（明确说明不支持）。
- 不写机器专属绝对路径；不隐式改全局 rcParams；不使用非确定性示例数据。
