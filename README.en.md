<div align="center">

# AI4S-Figure

### Publication-grade research figures, handed to your Agent

**Data-driven · Contract-validated · Journal-ready export**

![Figure](https://img.shields.io/badge/ai4science--figure-Available-2ea44f?style=flat-square)
![Agent](https://img.shields.io/badge/Codex%20%7C%20Claude%20Code-Agent--Ready-7c3aed?style=flat-square)
![Python](https://img.shields.io/badge/Python%203.10%2B%20%7C%20Matplotlib-3776AB?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square)

**Peking University — Yuan Lab AI Joint Laboratory**

[English](README.en.md) | [简体中文](README.md)

</div>

> **Built for research-data charts: bar and bar-strip, point-line and line, scatter, distribution, heatmap, composition and 3D charts. It draws only data-based charts — no flowcharts, mechanism diagrams, or schematic illustrations.**

| 🎯 Data profiling & auto chart selection | 📐 Journal-level formatting | 🎨 Unified color system | 🧩 Multi-panel composition |
| :---: | :---: | :---: | :---: |
| Reads field roles from the data role contract to recommend a chart type | Physical size, font, resolution and submission hard requirements | Low-saturation palettes with strict color-count validation | Geometry and labels set jointly for the journal |
| Passes the `validate_input` gate before rendering | Multiple journal rules can be checked against | Never silently reuse or cycle through colors | Grouped layouts and editable objects supported |

<h3 align="center">Demo</h3>
<p align="center">State your request and get a publication-grade figure automatically (46 s)</p>
<p align="center">
  <video src="https://github.com/user-attachments/assets/05e9f6e7-18c6-4331-a8f9-6063fb3ce611" poster="assets/demo/overview-poster.jpg" controls playsinline>
    <a href="https://github.com/user-attachments/assets/05e9f6e7-18c6-4331-a8f9-6063fb3ce611">▶ Demo: state your request and get a publication-grade figure automatically (46 s)</a>
  </video>
</p>

## One-liner for your Agent

> [!TIP]
> Send this line to Codex, Claude Code, or another Skill-capable Agent:
>
> 「Install the ai4science-figure Skill from https://github.com/PKU-YuanGroup/AI4S-Figure/, follow SKILL.md to profile my data and pick a suitable chart type, and produce reproducible Python scripts and publication-grade figures.」

Or add the Skill from the command line:

```sh
npx skills add PKU-YuanGroup/AI4S-Figure --skill ai4science-figure
```

| 🔌 One-line onboarding | 📦 Ready out of the box | 📊 Real data charts | ✅ Contract guardrail |
| :---: | :---: | :---: | :---: |
| Hand the link to the Agent; it installs and verifies automatically | uv prepares Python and plotting dependencies | 59 self-contained templates covering major data-chart families | Fails hard when the input contract is not met; no guessing from column positions |

<!-- TODO: add a hero brand image assets/hero-figure.png, referencing AI4S-Infra's hero-workflow.png -->

## What the Agent can do for you

- **Profile data**: split fields by dtype into numeric / categorical / time; report missing, non-finite, duplicate and suspected-anomaly values without altering source data.
- **Select chart type**: recommend based on the data contract, with explicit overrides allowed; never force a template to fit the data.
- **Journal adaptation**: set physical size, font, resolution and submission hard requirements for the target journal.
- **Multi-panel composition**: unified geometry and labels, returning editable `Figure`, `Axes` and related artists.
- **High-quality export**: deliver runnable English-named scripts, editable objects and finished figures; 300 dpi RGB JPG by default.

<p align="center">
  <img src="assets/chart-atlas/multifactor_bar.jpg" alt="Multifactor grouped bar chart" width="48%">
  <img src="assets/chart-atlas/stacked_bar.jpg" alt="Stacked bar chart" width="48%">
</p>

## Built-in chart families

59 self-contained templates, one figure per file, runnable directly; English filenames of no more than 3 words.

| Chart family | Typical charts |
| --- | --- |
| Bar / bar-strip | Basic bar, grouped and stacked, bar-strip, floating and range, paired symmetric, radial bar, etc. |
| Point-line / line | Line, scatter, lollipop, dumbbell, dot plot, etc. |
| Distribution & statistics | Histogram, density, boxplot, error bar, etc. |
| Matrix & composition | Heatmap, pie, etc. |
| 3D & special topics | 3D data charts, etc. |

<div align="center">

  <img src="assets/template_gallery.jpg" alt="Overview of all 59 templates" width="100%" />

</div>

## 📐 Journal submission figure requirements

Built-in hard requirements for 12 major journals / publishers: set physical size, resolution and font for the target journal automatically; the figure below is a quick reference of column widths and layout sizes. You can also [open the interactive reference webpage online](https://zemax64.github.io/ai4s-figure-site/).

<div align="center">

  <a href="https://zemax64.github.io/ai4s-figure-site/">
    <img src="assets/journal_requirements.png" alt="Quick reference of figure requirements for 12 journals" width="100%" />
  </a>

</div>

> Data compiled from each publisher's official author guidelines (checked 2026-11-20); a structured quick reference only. Guidelines change — **always follow the current author guidelines of your target journal before submission**.

## Why it is reliable

- **Objective data profiling**: reads field roles and data structure only; does not guess from column positions or modify source data.
- **Hard input-contract gate**: every template registers an `InputContract`; `validate_input` terminates on failure.
- **Strict color validation**: errors when the number of colors does not match the category count; no silent color reuse.
- **Checkable journal hard requirements**: physical size, font and dpi can be checked; pixel-level cross-machine consistency is not promised.
- **Reproducible delivery**: English-named self-contained scripts, deterministic examples and editable objects; data transforms are separated from style operations.
- **Quality checklist acceptance**: verify item by item against the quality checklist; a screenshot alone cannot serve as acceptance evidence.

## Quick start

### Option 1: Install via the Agent (recommended)

Send the one-liner above to Codex, Claude Code, or another Skill-capable Agent. The Agent will:

1. Add the `ai4science-figure` Skill;
2. Prepare Python and plotting dependencies (Matplotlib, NumPy, pandas, openpyxl);
3. Profile your data and select a chart type against the data contract;
4. Generate reproducible scripts, editable objects and high-quality finished figures.

This Skill performs **local plotting**; data never leaves your machine, and no API key is required.

### Option 2: Manual install

Run in your research project directory:

```sh
npx skills add PKU-YuanGroup/AI4S-Figure --skill ai4science-figure
```

[Skills CLI](https://github.com/vercel-labs/skills) requires Node.js 22.20 or newer; this step adds only the Agent operation guide, and plotting dependencies are installed separately. This repository is private; before installing, configure GitHub credentials with access (such as an already logged-in Git credential or `GITHUB_TOKEN`).

Use uv to manage the environment (recommended):

```bash
uv sync
```

Or install dependencies with pip (Python 3.10+):

```bash
pip install -r requirements.txt
```

### Verify the environment

Run any self-contained template to confirm it produces a figure:

```bash
uv run python templates/bar_chart.py
```

Chinese text and Unicode minus signs are handled explicitly; missing fonts or glyphs are reported honestly, and identical rendering across machines is not promised.

## Source & development

Core modules live in [`scripts/`](scripts/); this repository contains plotting rules and local scripts only, with no server-side implementation.

```bash
uv sync
uv run pytest
uv run python templates/bar_chart.py
```

## Documentation map

This README is a quick start for researchers. [`SKILL.md`](SKILL.md) is the Agent's main operation entry, covering workflow, defaults and on-demand read pointers.

| Resource | Content |
| --- | --- |
| [`references/data-contract.md`](references/data-contract.md) | Field roles, granularity, duplicate structure, distribution diagnostics and data audit. |
| [`references/figure-contract.md`](references/figure-contract.md) | Plotting purpose and chart-type decisions. |
| [`references/style-rules.md`](references/style-rules.md) | Axes, multi-panel layout and dual journal calibration. |
| [`references/template-contract.md`](references/template-contract.md) | Template reuse-level judgment. |
| [`references/quality-checklist.md`](references/quality-checklist.md) | Figure and export quality checklist. |
| [`templates/`](templates/) | 59 self-contained plotting templates. |
| [`scripts/`](scripts/) | Core modules for chart selection, journal formatting, palettes and multi-panel layouts. |
| [`assets/`](assets/) | Preview figure assets. |

## License

[MIT](LICENSE)
