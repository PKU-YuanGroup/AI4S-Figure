"""Self-contained case: grouped bar chart from an external table or built-in data.

Input contract (structure only; column names are not prescribed)
----------------------------------------------------------------
- Field structure: exactly 2 categorical (text) columns + 1 numeric column,
  no temporal column;
- dtype requirements: the numeric column must be finite (no NaN/Inf);
- data assumptions: negative values are allowed; each X x group combination must
  be unique, otherwise bars overlap;
- unsupported input: any other column shape raises a hard error, never a
  silent guess;
- field mapping: explicit role mapping is preferred; automatic dtype mapping is
  only a backward-compatible fallback.

The shipped data remain available when --input is omitted. For formal tasks,
provide --input and --mapping. Top titles are omitted unless --title is given.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

# The script may live in templates/ or a copied task workspace.
SCRIPT_DIR = Path(__file__).resolve().parent


def _scripts_dir(script_dir: Path) -> Path:
    """Locate shared scripts. Manifest is authoritative inside a task workspace."""

    candidates: list[Path] = []
    manifest_file = script_dir / ".yuankong" / "manifest.json"
    if manifest_file.is_file():
        with manifest_file.open("r", encoding="utf-8") as handle:
            manifest = json.load(handle)
        skill_root = manifest.get("skill_root")
        if skill_root:
            candidates.append(Path(skill_root) / "scripts")

    candidates.extend([
        script_dir / "scripts",
        script_dir.parent / "scripts",
    ])

    for candidate in candidates:
        if (candidate / "chart_selector.py").is_file() and (
            candidate / "pastel_palette.py"
        ).is_file():
            return candidate
    raise ModuleNotFoundError(
        "Cannot locate yuankong-plot scripts directory; check manifest.skill_root"
    )


SCRIPTS_DIR = _scripts_dir(SCRIPT_DIR)
sys.path.insert(0, str(SCRIPTS_DIR))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402
import pandas as pd  # noqa: E402

import pastel_palette  # noqa: E402,F401  Importing registers soft palettes.
from chart_selector import (  # noqa: E402
    get_contract,
    read_table,
    validate_input,
)
from color_palette import get_colors  # noqa: E402
from journal_formats import apply_rc_params, export_figure, get_format  # noqa: E402
from mapping import (  # noqa: E402
    label_for,
    load_mapping,
    resolve_columns,
    validate_mapping,
)
from task_meta import append_run, manifest_path  # noqa: E402


# Built-in sample: 2 categorical columns + 1 numeric, every X x group
# combination unique, so the script runs with no external file.
BUILTIN_DF = pd.DataFrame({
    "Sample number": ["S1", "S2", "S1", "S2", "S1", "S2", "S1", "S2"],
    "Type": ["A", "A", "B", "B", "C", "C", "D", "D"],
    "Absolute number of indicated cells": [12, 18, 22, 17, 9, 14, 20, 25],
})


def make_figure(
    df: pd.DataFrame,
    x_col: str,
    group_col: str,
    value_col: str,
    palette_name: str,
    x_label: str | None = None,
    y_label: str | None = None,
    title: str | None = None,
):
    """Build the grouped bars; one bar per source row. Return editable objects."""

    apply_rc_params("default")
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    # Top room for the outside legend; bottom room for rotated bar labels.
    fig.subplots_adjust(left=0.10, right=0.99, bottom=0.18, top=0.82)

    x_levels = list(dict.fromkeys(df[x_col].tolist()))
    group_levels = list(dict.fromkeys(df[group_col].dropna().tolist()))
    colors = get_colors(palette_name, n=len(group_levels))
    color_map = dict(zip(group_levels, colors))

    bar_width = 0.38
    gap = 0.06
    tick_x, tick_labels = [], []

    for xi, x_level in enumerate(x_levels):
        sub = df[df[x_col] == x_level].reset_index(drop=True)
        m = len(sub)
        offsets = [(i - (m - 1) / 2.0) * (bar_width + gap) for i in range(m)]
        for i, row in sub.iterrows():
            g_level = row[group_col]
            value = row[value_col]
            if not pd.notna(value) or not math.isfinite(float(value)):
                raise ValueError(
                    f"Non-finite value at {x_col}={x_level}, "
                    f"{group_col}={g_level}"
                )
            xpos = xi + offsets[i]
            ax.bar(
                xpos, float(value), width=bar_width,
                color=color_map[g_level], edgecolor="white",
                linewidth=0.8, zorder=2,
            )
            tick_x.append(xpos)
            tick_labels.append(str(g_level))

    ax.set_xticks(tick_x, tick_labels, rotation=30, ha="right",
                  rotation_mode="anchor")

    y_max = float(df[value_col].max())
    ax.set_xlim(-0.6, len(x_levels) - 0.4)
    ax.set_ylim(0, math.ceil(y_max * 1.12 / 5.0) * 5.0)
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.set_xlabel(x_label or x_col, labelpad=10)
    final_y_label = y_label or value_col.replace(" of ", " of\n", 1)
    ax.set_ylabel(final_y_label)

    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.grid(False)

    handles = [Patch(facecolor=color_map[g], label=g) for g in group_levels]
    ax.legend(
        handles=handles, frameon=False, loc="lower left",
        bbox_to_anchor=(0.0, 1.02), ncol=len(group_levels),
        handlelength=1.2, columnspacing=1.4, handletextpad=0.5,
    )
    if title:
        ax.set_title(title, pad=12)
    return fig, ax


def _local_input_path(data_dir: Path, source: Path) -> Path:
    """Return a non-conflicting local path without overwriting task data."""

    target = data_dir / source.name
    if not target.exists() or target.resolve() == source.resolve():
        return target

    i = 1
    while True:
        candidate = data_dir / f"{target.stem}_{i}{target.suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def _load_data(workspace: Path, args) -> tuple[pd.DataFrame, Path | None]:
    """Read built-in data or copy external input into a task workspace."""

    if not args.input:
        return BUILTIN_DF, None

    source = Path(args.input).resolve()
    if manifest_path(workspace).is_file():
        data_dir = workspace / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        local_input = _local_input_path(data_dir, source)
        if local_input.resolve() != source and not local_input.exists():
            shutil.copy2(source, local_input)
        return read_table(local_input, args.sheet), local_input

    return read_table(source, args.sheet), source


def _resolve_runtime(args) -> tuple[
    pd.DataFrame, str, str, str, str, str, str, str | None,
    str, Path | None, list[str], object
]:
    workspace = Path(__file__).resolve().parent
    df, input_source = _load_data(workspace, args)
    contract = get_contract("grouped_bar")
    runtime_warnings: list[str] = []

    if args.mapping:
        role_mapping = load_mapping(args.mapping)
        mapping_errors, mapping_warnings = validate_mapping(
            df, contract, role_mapping
        )
        if mapping_errors:
            raise ValueError(f"角色映射校验失败: {list(mapping_errors)}")
        runtime_warnings.extend(mapping_warnings)

        result = validate_input(
            df, contract, set(role_mapping.categorical_names)
        )
        roles = resolve_columns(role_mapping)
        x_default = str(roles["x"])
        group_default = str(roles["group"])
        value_col = str(roles["y"])
        palette_name = args.palette or role_mapping.palette or "pastel_06"
        title = args.title if args.title is not None else role_mapping.title
        language = args.language or role_mapping.language
        x_label = label_for(role_mapping, "x", x_default)
        y_label = label_for(role_mapping, "y", value_col)
    else:
        result = validate_input(df, contract)
        runtime_warnings.append(
            "未提供 --mapping，使用 dtype 自动角色；正式任务建议显式提供角色映射"
        )
        cat_cols = list(result.profile.categorical)
        x_default = cat_cols[-1]
        group_default = cat_cols[0]
        value_col = result.field_mapping["y"]
        palette_name = args.palette or "pastel_06"
        title = args.title
        language = args.language or "zh"
        x_label = x_default
        y_label = value_col

    if not result.ok:
        raise ValueError(f"输入契约校验失败: {list(result.errors)}")

    x_col = args.x_col or x_default
    group_col = args.group_col or group_default
    for column in (x_col, group_col, value_col):
        if column not in df.columns:
            raise ValueError(f"字段不存在: {column!r}")

    return (
        df, x_col, group_col, value_col, palette_name,
        x_label, y_label, title, language, input_source,
        runtime_warnings, result,
    )


def _relative_to_workspace(path: Path, workspace: Path) -> str:
    try:
        return path.relative_to(workspace).as_posix()
    except ValueError:
        return str(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="CSV / Excel source; omit for built-in data")
    parser.add_argument("--sheet", default=0, help="Excel sheet, default first")
    parser.add_argument("--mapping", help="role_map.json path")
    parser.add_argument("--x-col", help="override main X category column")
    parser.add_argument("--group-col", help="override within-group column")
    parser.add_argument("--palette", help="override palette name")
    parser.add_argument("--language", choices=("zh", "en"), help="override language")
    parser.add_argument("--title", help="optional top title; default no title")
    parser.add_argument(
        "--output",
        default=str(Path(tempfile.gettempdir()) / "grouped_bar"),
        help="output path without extension",
    )
    args = parser.parse_args()

    try:
        (
            df, x_col, group_col, value_col, palette_name,
            x_label, y_label, title, language, input_source,
            runtime_warnings, result,
        ) = _resolve_runtime(args)
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(f"error: {exc}")
        raise SystemExit(1)

    all_warnings = list(runtime_warnings) + list(result.warnings)
    for warning in all_warnings:
        print("Warning:", warning)
    print(f"Mapping: X={x_col} | subdivision={group_col} | Y={value_col}")
    print(f"Language: {language}")

    fig, _ = make_figure(
        df, x_col, group_col, value_col, palette_name,
        x_label=x_label, y_label=y_label, title=title,
    )
    output_path = Path(export_figure(fig, "default", args.output)[0]).resolve()

    workspace = Path(__file__).resolve().parent
    if manifest_path(workspace).is_file():
        input_record = (
            _relative_to_workspace(input_source, workspace)
            if input_source is not None
            else None
        )
        run_record = {
            "input": input_record,
            "output": _relative_to_workspace(output_path, workspace),
            "language": language,
            "rows": len(df),
            "figsize": [7.4, 4.8],
            "dpi": get_format("default").dpi,
            "warnings": all_warnings,
            "finished_at": datetime.now().astimezone().isoformat(),
        }
        append_run(workspace, run_record)

    print("Source rows:", len(df), "| bars drawn:", len(df))
    print("Exported:", output_path)


if __name__ == "__main__":
    main()
