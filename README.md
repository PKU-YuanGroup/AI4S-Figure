<div align="center">

# AI4S-Figure

### 论文级科研图件，交给你的 Agent

**数据驱动 · 契约校验 · 期刊级导出**

![Figure](https://img.shields.io/badge/ai4science--figure-Available-2ea44f?style=flat-square)
![Agent](https://img.shields.io/badge/Codex%20%7C%20Claude%20Code-Agent--Ready-7c3aed?style=flat-square)
![Python](https://img.shields.io/badge/Python%203.10%2B%20%7C%20Matplotlib-3776AB?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square)

**北京大学—元空AI联合实验室**

[简体中文](README.md) | [English](README.en.md)

</div>

> **面向科研数据图场景，覆盖柱状与条形、点线与折线、散点、分布、热图、构成与 3D 等数据图；只画基于数据的图表，不画流程图、机制图、示意图等非数据图。**

| 🎯 数据画像与自动选图 | 📐 期刊级格式 | 🎨 统一配色体系 | 🧩 多面板组图 |
| :---: | :---: | :---: | :---: |
| 只读盘点字段角色，按数据契约推荐图型 | 物理尺寸、字体、分辨率与投稿硬指标 | 低饱和色卡，取色数量强校验 | 按期刊同时确定几何与标签 |
| 渲染前过 `validate_input` 硬门 | 多套期刊规则可核对 | 不静默截断、不循环复用 | 支持组图排版与可编辑对象 |

<h3 align="center">项目演示</h3>
<p align="center">说出需求，自动生成论文级科研图（46 秒）</p>
<p align="center">
  <video src="https://github.com/user-attachments/assets/05e9f6e7-18c6-4331-a8f9-6063fb3ce611" poster="assets/demo/overview-poster.jpg" controls playsinline>
    <a href="https://github.com/user-attachments/assets/05e9f6e7-18c6-4331-a8f9-6063fb3ce611">▶ 演示视频：说出需求，自动生成论文级科研图（46 秒）</a>
  </video>
</p>

## 一句话交给 Agent

> [!TIP]
> 把这句话发给 Codex、Claude Code 或其他支持 Skill 的 Agent：
>
> 「请从 https://github.com/PKU-YuanGroup/AI4S-Figure/ 安装 ai4science-figure Skill，按照 SKILL.md 盘点我的数据并选择合适图型，生成可复现的 Python 脚本和论文级图件。」

也可以从命令行添加 Skill：

```sh
npx skills add PKU-YuanGroup/AI4S-Figure --skill ai4science-figure
```

| 🔌 一句话接入 | 📦 开箱即用 | 📊 真实数据图 | ✅ 契约守门 |
| :---: | :---: | :---: | :---: |
| 把链接交给 Agent，自动安装与验证 | uv 自动准备 Python 与绘图依赖 | 59 个自包含模板，覆盖主流数据图家族 | 不满足输入契约即报错，不按列位置猜测 |

<!-- TODO: 待补首屏品牌大图 assets/hero-figure.png，参考 AI4S-Infra 的 hero-workflow.png -->

## 你可以让 Agent 做什么

- **盘点数据**：按 dtype 区分 数值 / 分类 / 时间 字段，报告缺失、非有限值、重复与疑似异常，不自动删改、不修改源数据。
- **选择图型**：基于数据契约推荐合适图型，也支持显式指定；不因已有模板迁就数据。
- **期刊适配**：按目标期刊设置物理尺寸、字体、分辨率与投稿硬指标。
- **多面板组图**：统一几何与标签，返回可编辑的 `Figure`、`Axes` 与相关 artist。
- **高质量导出**：交付可运行的英文命名脚本、可编辑对象与成品图，默认导出 300 dpi、RGB 的 JPG。

<p align="center">
  <img src="assets/chart-atlas/multifactor_bar.jpg" alt="多因子分组柱状图" width="48%">
  <img src="assets/chart-atlas/stacked_bar.jpg" alt="堆叠柱状图" width="48%">
</p>

## 内置图型家族

59 个自包含模板，一图一文件、可直接运行，文件名用英文、不超过 3 个单词。

| 图型家族 | 典型图型 |
| --- | --- |
| 柱状 / 条形 | 基础柱、分组与堆叠、条形、浮动与范围、双向对称、径向柱等 |
| 点线 / 折线 | 折线、散点、棒棒糖、哑铃、点图等 |
| 分布与统计 | 直方图、密度、箱线、误差棒等 |
| 矩阵与构成 | 热图、饼图等 |
| 3D 与专题 | 3D 数据图等 |

<div align="center">

  <img src="assets/template_gallery.jpg" alt="全部 59 个模板总览" width="100%" />

</div>

## 📐 期刊投稿要求速查 Journal Requirements

内置 12 个主流期刊 / 出版社的投稿硬指标，按目标期刊自动设置物理尺寸、分辨率与字体；下图为各期刊栏宽与版面尺寸速查，也可 [在线打开交互式速查网页](https://zemax64.github.io/ai4s-figure-site/)。

<div align="center">

  <a href="https://zemax64.github.io/ai4s-figure-site/">
    <img src="assets/journal_requirements.png" alt="12 个期刊投稿图片要求速查" width="100%" />
  </a>

</div>

> 数据整理自各出版社官方作者指南（核对日期 2026-11-20），仅作结构化速查；指南会更新，**投稿前请以目标期刊当前作者指南为准**。

## 为什么可靠

- **数据画像客观**：只读盘点字段角色与数据结构，不按列位置猜测、不改源数据。
- **输入契约硬门**：每个模板注册 `InputContract`，`validate_input` 不通过即终止。
- **取色强校验**：颜色数量与类别数不匹配即报错，不静默截断或循环复用。
- **期刊硬指标**：物理尺寸、字体、dpi 可核对；不承诺跨机器像素级完全一致。
- **可复现交付**：英文命名自包含脚本、确定性示例与可编辑对象，数据变换与样式操作分离。
- **质量清单验收**：按质量检查清单逐项核对，截图不能单独作为验收证据。

## 快速开始

### 方式一：让 Agent 安装（推荐）

把前面的一句话发给 Codex、Claude Code 或其他支持 Skill 的 Agent。Agent 会：

1. 添加 `ai4science-figure` Skill；
2. 准备 Python 与绘图依赖（Matplotlib、NumPy、pandas、openpyxl）；
3. 按数据契约盘点数据并选择图型；
4. 生成可复现脚本、可编辑对象与高质量成品。

本 Skill 为**本地绘图**，数据不出本机，无需配置 API Key。

### 方式二：手动安装

在科研项目目录中运行：

```sh
npx skills add PKU-YuanGroup/AI4S-Figure --skill ai4science-figure
```

[Skills CLI](https://github.com/vercel-labs/skills) 需要 Node.js 22.20 或更新版本；这一步只添加 Agent 操作指南，绘图依赖需单独安装。该仓库为私有仓库，安装前需在环境中配置具备访问权限的 GitHub 凭据（如已登录的 Git 凭据或 `GITHUB_TOKEN`）。

使用 uv 管理环境（推荐）：

```bash
uv sync
```

或使用 pip 安装依赖（Python 3.10+）：

```bash
pip install -r requirements.txt
```

### 验证环境

运行任意自包含模板，确认能正常出图：

```bash
uv run python templates/bar_chart.py
```

显式处理中文文本与 Unicode 负号；缺少字体或字形时会如实报告，不承诺不同机器呈现完全一致。

## 源码与开发

核心模块位于 [`scripts/`](scripts/)，本仓库只包含绘图规则与本地脚本，不包含服务端实现。

```bash
uv sync
uv run pytest
uv run python templates/bar_chart.py
```

## 文档导航

本 README 面向科研人员，是快速入门和使用说明。[`SKILL.md`](SKILL.md) 是 Agent 的主要操作入口，包含工作流程、默认值与按需读取指针。

| 资料 | 内容 |
| --- | --- |
| [`references/data-contract.md`](references/data-contract.md) | 字段角色、粒度、重复结构、分布诊断与数据审计。 |
| [`references/figure-contract.md`](references/figure-contract.md) | 绘图目的与图型决策。 |
| [`references/style-rules.md`](references/style-rules.md) | 坐标轴、多面板排版与期刊双重校准。 |
| [`references/template-contract.md`](references/template-contract.md) | 模板复用等级判定。 |
| [`references/quality-checklist.md`](references/quality-checklist.md) | 图形与导出的质量检查清单。 |
| [`templates/`](templates/) | 59 个自包含绘图模板。 |
| [`scripts/`](scripts/) | 选图、期刊格式、配色与多面板等核心模块。 |
| [`assets/`](assets/) | 图件预览素材。 |

## 许可证

[MIT](LICENSE)
