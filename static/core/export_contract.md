# 核心规则：导出契约（机器可读片段）

本片段对应 `references/quality-checklist.md` 的导出部分与 `scripts/journal_formats.py`。
如与正式清单不一致，以 `references/quality-checklist.md` 为准。

## 默认输出
- 格式：JPG，300 dpi，RGB。
- 不使用矢量格式（SVG/PDF/EPS），除非显式扩展并保留同一校验逻辑。
- 不无条件 `bbox_inches="tight"`（会改变物理尺寸）；确需紧裁切时显式指定。
- 导出后保留可编辑 `Figure`，不提前 `plt.close()`。
- 嵌入外部位图的面板有效 DPI ≥ 300；面板内文字 ≥ 5 pt。

## 验收
- 文件存在、非空、可重新读取。
- 物理尺寸与像素尺寸符合预期，DPI 元数据正确。
- 保留运行命令、环境与依赖版本、输出路径、验证结果与警告。
- 截图只能记录视觉检查，不能代替执行或导出测试。
